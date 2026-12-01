"""AWS Lambda entrypoint; cloud invocations must use durable AWS adapters."""
import os
from mangum import Mangum
from .main import app

if os.getenv("REPOSITORY") != "dynamodb" or os.getenv("ASSET_STORAGE") != "s3":
    raise RuntimeError("Lambda requires DynamoDB and private S3 storage.")
for required in ("DYNAMODB_TABLE", "S3_BUCKET", "ADMIN_SECRET_ARN", "APP_ORIGIN"):
    if not os.getenv(required):
        raise RuntimeError(f"Missing Lambda configuration: {required}")

handler = Mangum(app, lifespan="auto")
