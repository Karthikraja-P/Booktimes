"""Versioned records: local SQLite or an explicitly configured existing DynamoDB table."""
import json
import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager


class Conflict(Exception):
    pass


class SQLiteRepository:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.path = str(path)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY)")
            db.execute("CREATE TABLE IF NOT EXISTS records (id TEXT PRIMARY KEY, kind TEXT NOT NULL, owner TEXT NOT NULL, version INTEGER NOT NULL, document TEXT NOT NULL)")
            db.execute(
                "CREATE INDEX IF NOT EXISTS records_owner_kind ON records(owner,kind)")
            db.execute("INSERT OR IGNORE INTO schema_migrations VALUES (1)")

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.path, timeout=20)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def get(self, key):
        with self.connect() as db:
            row = db.execute(
                "SELECT document FROM records WHERE id=?", (key,)).fetchone()
        return json.loads(row[0]) if row else None

    def list(self, kind, owner=None):
        with self.connect() as db:
            sql, params = "SELECT document FROM records WHERE kind=?", [kind]
            if owner is not None:
                sql += " AND owner=?"
                params.append(owner)
            rows = db.execute(sql, params).fetchall()
        return [json.loads(r[0]) for r in rows]

    def save(self, item, expected=None):
        item = {**item, "version": 1 if expected is None else expected + 1}
        try:
            with self.connect() as db:
                if expected is None:
                    db.execute("INSERT INTO records VALUES (?,?,?,?,?)", (
                        item["id"], item["kind"], item["owner"], item["version"], json.dumps(item)))
                else:
                    cur = db.execute("UPDATE records SET version=?,document=? WHERE id=? AND version=?", (
                        item["version"], json.dumps(item), item["id"], expected))
                    if cur.rowcount != 1:
                        raise Conflict("Record changed; refresh and retry")
        except sqlite3.IntegrityError as exc:
            raise Conflict("Record already exists") from exc
        return item

    def delete(self, key):
        with self.connect() as db:
            db.execute("DELETE FROM records WHERE id=?", (key,))


class DynamoRepository:
    """Requires an existing table with string PK `id`; never creates/modifies AWS resources.

    Scans are paginated for MVP. Add owner/kind GSIs before production scale.
    """

    def __init__(self, table, region):
        import boto3
        self.table = boto3.resource(
            "dynamodb", region_name=region).Table(table)

    def get(self, key):
        response = self.table.get_item(
            Key={"id": "BOOKTIMES#" + key}, ConsistentRead=True)
        return json.loads(response["Item"]["document"]) if "Item" in response else None

    def list(self, kind, owner=None):
        items, args = [], {}
        while True:
            response = self.table.scan(**args)
            for row in response.get("Items", []):
                if row.get("app") == "booktimes" and row.get("kind") == kind and (owner is None or row.get("owner") == owner):
                    items.append(json.loads(row["document"]))
            if "LastEvaluatedKey" not in response:
                return items
            args["ExclusiveStartKey"] = response["LastEvaluatedKey"]

    def save(self, item, expected=None):
        from botocore.exceptions import ClientError
        item = {**item, "version": 1 if expected is None else expected + 1}
        args = {"Item": {"id": "BOOKTIMES#" + item["id"], "app": "booktimes", "kind": item["kind"], "owner": item["owner"],
                         "version": item["version"], "document": json.dumps(item)}, "ConditionExpression": "attribute_not_exists(id)"}
        if expected is not None:
            args.update(ConditionExpression="#v = :expected", ExpressionAttributeNames={
                        "#v": "version"}, ExpressionAttributeValues={":expected": expected})
        try:
            self.table.put_item(**args)
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
                raise Conflict("Record changed; refresh and retry") from exc
            raise
        return item

    def delete(self, key):
        self.table.delete_item(Key={"id": "BOOKTIMES#" + key})


def build_repository():
    if os.getenv("REPOSITORY", "sqlite") == "dynamodb":
        return DynamoRepository(os.environ["DYNAMODB_TABLE"], os.getenv("AWS_REGION", "ap-south-1"))
    return SQLiteRepository(os.getenv("SQLITE_PATH", "data/booktimes.sqlite3"))
