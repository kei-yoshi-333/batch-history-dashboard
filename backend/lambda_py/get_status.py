import json
from decimal import Decimal

import boto3


dynamodb = boto3.resource("dynamodb", region_name="ap-northeast-1")
table = dynamodb.Table("batch_execution_results")


def convert_decimal(obj):
    if isinstance(obj, list):
        return [convert_decimal(item) for item in obj]
    if isinstance(obj, dict):
        return {key: convert_decimal(value) for key, value in obj.items()}
    if isinstance(obj, Decimal):
        return int(obj)
    return obj


def lambda_handler(event, context):
    response = table.scan()
    items = response.get("Items", [])

    items = sorted(items, key=lambda x: x["executed_at"], reverse=True)

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(convert_decimal(items), ensure_ascii=False)
    }


if __name__ == "__main__":
    print(lambda_handler({}, None))