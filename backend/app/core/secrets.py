"""Load the studio token once per warm Lambda without storing it in source/config."""
from functools import lru_cache
import os


@lru_cache(maxsize=1)
def get_admin_token():
    if os.getenv("ADMIN_SECRET_ARN"):
        import boto3
        client = boto3.client("secretsmanager", region_name=os.getenv("AWS_REGION", "ap-south-1"))
        return client.get_secret_value(SecretId=os.environ["ADMIN_SECRET_ARN"])["SecretString"]
    return os.getenv("ADMIN_TOKEN", "")
