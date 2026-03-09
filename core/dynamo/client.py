"""DynamoDB client factory. All DynamoDB access goes through here."""
import boto3
from django.conf import settings

_resource = None

def get_resource():
    global _resource
    if _resource is None:
        _resource = boto3.resource(
            "dynamodb",
            region_name=settings.AWS_DEFAULT_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
    return _resource

def table(name_key: str):
    """Return a DynamoDB Table by config key e.g. 'investors'."""
    table_name = settings.DYNAMO_TABLES[name_key]
    return get_resource().Table(table_name)
