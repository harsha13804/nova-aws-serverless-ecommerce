
import os
import boto3
from common import response

table = boto3.resource("dynamodb").Table(
    os.environ["PRODUCTS_TABLE"]
)

def handler(event, context):
    try:
        items = table.scan().get("Items", [])
        return response(200, {"products": items})

    except Exception as exc:
        print("products_error", str(exc))
        return response(
            500,
            {"message": "Unable to load products"}
        )
