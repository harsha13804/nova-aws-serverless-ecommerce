
import os
import json
import boto3

from boto3.dynamodb.conditions import Key
from common import response, user_id_from_event

table = boto3.resource("dynamodb").Table(os.environ["CART_TABLE"])


def handler(event, context):
    user_id = user_id_from_event(event)

    if not user_id:
        return response(401, {"message": "Unauthorized"})

    # Support API Gateway HTTP API and REST API event formats
    method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod", "")
    )

    try:
        # GET: Fetch cart
        if method == "GET":
            items = table.query(
                KeyConditionExpression=Key("userId").eq(user_id)
            ).get("Items", [])

            return response(200, {"items": items})

        # DELETE: Remove product from cart
        if method == "DELETE":
            params = event.get("queryStringParameters") or {}
            product_id = params.get("productId")

            if not product_id:
                return response(400, {"message": "productId is required"})

            table.delete_item(
                Key={
                    "userId": user_id,
                    "productId": product_id
                }
            )

            return response(200, {"message": "Product removed from cart"})

        # POST and PUT require a JSON body
        if method in ("POST", "PUT"):
            body = json.loads(event.get("body") or "{}")

            product_id = body.get("productId")
            quantity = body.get("quantity", 1)

            if not product_id:
                return response(400, {"message": "productId is required"})

            if isinstance(quantity, bool):
                return response(400, {"message": "Invalid quantity"})

            try:
                quantity = int(quantity)
            except (TypeError, ValueError):
                return response(400, {"message": "Invalid quantity"})

            if quantity < 1 or quantity > 20:
                return response(
                    400,
                    {"message": "Quantity must be between 1 and 20"}
                )

            if method == "POST":
                # Add quantity to the existing cart quantity
                table.update_item(
                    Key={
                        "userId": user_id,
                        "productId": product_id
                    },
                    UpdateExpression=(
                        "SET quantity = if_not_exists(quantity, :zero) + :qty"
                    ),
                    ExpressionAttributeValues={
                        ":zero": 0,
                        ":qty": quantity
                    }
                )

                return response(200, {"message": "Product added to cart"})

            if method == "PUT":
                # Set the exact cart quantity
                table.update_item(
                    Key={
                        "userId": user_id,
                        "productId": product_id
                    },
                    UpdateExpression="SET quantity = :qty",
                    ExpressionAttributeValues={
                        ":qty": quantity
                    }
                )

                return response(200, {"message": "Cart quantity updated"})

        return response(405, {"message": "Method not allowed"})

    except Exception as exc:
        print("cart_error", str(exc))
        return response(500, {"message": "Unable to process cart request"})
