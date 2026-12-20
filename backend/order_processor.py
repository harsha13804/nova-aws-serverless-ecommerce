import os, json, boto3
from datetime import datetime, timezone

ddb = boto3.resource("dynamodb")
orders = ddb.Table(os.environ["ORDERS_TABLE"])
events = boto3.client("events")

def handler(event, context):
    failures = []
    for record in event.get("Records", []):
        try:
            payload = json.loads(record["body"])
            order_id = payload["orderId"]
            orders.update_item(
                Key={"orderId": order_id},
                UpdateExpression="SET #s = :status, processedAt = :processed",
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={
                    ":status": "PROCESSING",
                    ":processed": datetime.now(timezone.utc).isoformat(),
                },
            )
            events.put_events(Entries=[{
                "Source": "nova.orders",
                "DetailType": "OrderCreated",
                "EventBusName": os.environ["EVENT_BUS"],
                "Detail": json.dumps({"orderId": order_id, "userId": payload["userId"], "status": "PROCESSING"}),
            }])
        except Exception as exc:
            print("processor_error", str(exc))
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}
