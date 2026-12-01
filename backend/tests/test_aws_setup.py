"""Deployment isolation checks that do not require an AWS account or credentials."""
import json
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from app.core.secrets import get_admin_token


class AwsSetup(unittest.TestCase):
    def tearDown(self):
        get_admin_token.cache_clear()

    def template(self):
        root = Path(__file__).resolve().parents[2]
        return json.loads((root / "infra/aws/template.json").read_text())

    def test_new_photo_bucket_has_all_public_access_blocks(self):
        bucket = self.template()["Resources"]["AssetsBucket"]
        self.assertTrue(all(bucket["Properties"]["PublicAccessBlockConfiguration"].values()))
        self.assertEqual(bucket["DeletionPolicy"], "Retain")

    def test_lambda_can_access_only_one_table_and_booktimes_object_prefix(self):
        statements = self.template()["Resources"]["BackendFunction"]["Properties"]["Policies"][0]["Statement"]
        for statement in statements:
            self.assertNotEqual(statement["Resource"], "*")
            self.assertNotIn("*", statement["Action"])
        s3 = next(s for s in statements if "s3:PutObject" in s["Action"])
        self.assertTrue(s3["Resource"]["Fn::Sub"][0].endswith("/booktimes/*"))

    def test_cloud_runtime_uses_durable_storage_and_secret_reference(self):
        function = self.template()["Resources"]["BackendFunction"]["Properties"]
        environment = function["Environment"]["Variables"]
        self.assertEqual(environment["REPOSITORY"], "dynamodb")
        self.assertEqual(environment["ASSET_STORAGE"], "s3")
        self.assertEqual(environment["GENERATION_PROVIDER"], "manual")
        self.assertNotIn("ADMIN_TOKEN", environment)
        self.assertIn("ADMIN_SECRET_ARN", environment)
        self.assertEqual(function["Handler"], "app.lambda_entry.handler")

    def test_cloud_secret_is_retrieved_once_per_warm_runtime(self):
        get_admin_token.cache_clear()
        client = Mock()
        client.get_secret_value.return_value = {"SecretString": "synthetic-studio-token"}
        boto = SimpleNamespace(client=Mock(return_value=client))
        with patch.dict(os.environ, {"ADMIN_SECRET_ARN": "synthetic-secret-arn"}), patch.dict(sys.modules, {"boto3": boto}):
            self.assertEqual(get_admin_token(), "synthetic-studio-token")
            self.assertEqual(get_admin_token(), "synthetic-studio-token")
            client.get_secret_value.assert_called_once_with(SecretId="synthetic-secret-arn")


if __name__ == "__main__":
    unittest.main()
