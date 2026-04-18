import time
import random
import uuid
from datetime import datetime, timezone

import boto3


dynamodb = boto3.resource("dynamodb", region_name="ap-northeast-1")
table = dynamodb.Table("batch_execution_results")


def generate_job_id(batch_name: str) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return f"{batch_name}-{timestamp}-{uuid.uuid4().hex[:8]}"


def run_batch(batch_name: str) -> dict:
    start_time = time.time()

    try:
        if batch_name == "user-sync":
            time.sleep(1)
            status = "SUCCESS"
            message = "User sync completed"

        elif batch_name == "daily-report":
            time.sleep(1.5)
            if random.random() < 0.5:
                raise Exception("Report generation failed")
            status = "SUCCESS"
            message = "Report completed"

        elif batch_name == "cleanup-job":
            time.sleep(0.5)
            status = "SUCCESS"
            message = "Cleanup completed"

        else:
            raise Exception("Unknown batch")

    except Exception as e:
        status = "FAILED"
        message = str(e)

    duration_ms = int((time.time() - start_time) * 1000)

    return {
        "job_id": generate_job_id(batch_name),
        "batch_name": batch_name,
        "status": status,
        "duration_ms": duration_ms,
        "message": message,
        "executed_at": datetime.now(timezone.utc).isoformat()
    }


def save_result(result: dict) -> None:
    table.put_item(Item=result)


def lambda_handler(event, context):
    batches = ["user-sync", "daily-report", "cleanup-job"]
    results = []

    for batch_name in batches:
        result = run_batch(batch_name)
        save_result(result)
        results.append(result)

    return {
        "statusCode": 200,
        "body": results
    }


if __name__ == "__main__":
    print(lambda_handler({}, None))