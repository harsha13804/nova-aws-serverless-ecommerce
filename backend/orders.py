
import os
import json
import uuid
import boto3

from boto3.dynamodb.conditions import Key
from common import response, user_id_from_event

ddb = boto3.resource("dynamodb")
orders = ddb.Table(os.environ["ORDERS_TABLE"])
cart = ddb.Table(os.environ["CART_TABLE"])
sqs = boto3.client("sqs")


def handler(event, context):
    user_id = user_id_from_event(event)

    if not user_id:
        return response(401, {"message": "Unauthorized"})

    try:
        # 1. Get cart items
        cart_items = cart.query(
            KeyConditionExpression=Key("userId").eq(user_id)
        ).get("Items", [])

        if not cart_items:
            return response(400, {"message": "Your cart is empty"})

        # 2. Create order
        order_id = str(uuid.uuid4())

        orders.put_item(
            Item={
                "orderId": order_id,
                "userId": user_id,
                "items": cart_items,
                "status": "PENDING",
            }
        )

        # 3. Send order to SQS
        sqs.send_message(
            QueueUrl=os.environ["QUEUE_URL"],
            MessageBody=json.dumps({
                "orderId": order_id,
                "userId": user_id
            })
        )

        # Clear cart after order is accepted
        try:
            for item in cart_items:
                cart.delete_item(
                    Key={
                        "userId": user_id,
                        "productId": item["productId"]
                    }
                )
        except Exception as delete_error:
            print("cart_cleanup_error", str(delete_error))

        # 4. Clear purchased cart items after order is accepted
        try:
            with cart.batch_writer() as batch:
                for item in cart_items:
                    batch.delete_item(
                        Key={
                            "userId": user_id,
                            "productId": item["productId"]
                        }
                    )

        except Exception as delete_error:
            print("cart_cleanup_error", str(delete_error))

        # 5. Return success
        return response(202, {
            "message": "Order accepted for processing",
            "orderId": order_id
        })

    except Exception as exc:
        print("order_error", str(exc))
        return response(500, {"message": "Unable to create order"})
