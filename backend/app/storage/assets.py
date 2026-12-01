import os
from pathlib import Path
from uuid import uuid4


class LocalStorage:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def path(self, key):
        target = (self.root / key).resolve()
        if not target.is_relative_to(self.root) or target == self.root:
            raise ValueError("Invalid asset key")
        return target

    def put(self, content, suffix=".png", content_type="image/png"):
        if suffix not in (".png", ".pdf"):
            raise ValueError("Unsupported asset type")
        key = uuid4().hex + suffix
        self.path(key).write_bytes(content)
        return key

    def get(self, key):
        return self.path(key).read_bytes()

    def delete(self, key):
        self.path(key).unlink(missing_ok=True)


class S3Storage:
    def __init__(self, bucket, prefix, region):
        import boto3
        self.client = boto3.client("s3", region_name=region)
        self.bucket, self.prefix = bucket, prefix

    def put(self, content, suffix=".png", content_type="image/png"):
        if suffix not in (".png", ".pdf"):
            raise ValueError("Unsupported asset type")
        key = self.prefix + uuid4().hex + suffix
        self.client.put_object(Bucket=self.bucket, Key=key, Body=content,
                               ContentType=content_type, ServerSideEncryption="AES256")
        return key

    def get(self, key):
        return self.client.get_object(Bucket=self.bucket, Key=key)["Body"].read()

    def delete(self, key):
        self.client.delete_object(Bucket=self.bucket, Key=key)

    def download_url(self, key):
        return self.client.generate_presigned_url("get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=300)


def build_storage():
    if os.getenv("ASSET_STORAGE", "local") == "s3":
        return S3Storage(os.environ["S3_BUCKET"], os.getenv("S3_PREFIX", "booktimes/"), os.getenv("AWS_REGION", "ap-south-1"))
    return LocalStorage(os.getenv("ASSET_ROOT", "data/assets"))
