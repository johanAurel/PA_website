"""Worker CRUD operations."""
import uuid
from datetime import datetime
from boto3.dynamodb.conditions import Attr
from .client import table

def get_by_email(email: str) -> dict | None:
    resp = table("workers").scan(FilterExpression=Attr("email").eq(email.lower()))
    items = resp.get("Items", [])
    return items[0] if items else None

def get_by_id(worker_id: str) -> dict | None:
    resp = table("workers").get_item(Key={"worker_id": worker_id})
    return resp.get("Item")

def create(data: dict) -> dict:
    item = {
        "worker_id":     str(uuid.uuid4()),
        "email":         data["email"].lower(),
        "password_hash": data["password_hash"],
        "full_name":     data.get("full_name", ""),
        "role":          data.get("role", "analyst"),
        "joined_date":   datetime.utcnow().isoformat(),
        "two_fa_code":   "",
        "two_fa_expiry": "",
    }
    table("workers").put_item(Item=item)
    return item

def update(worker_id: str, updates: dict) -> dict:
    t = table("workers")
    expr_parts, expr_values, expr_names = [], {}, {}
    for k, v in updates.items():
        safe = f"#attr_{k}"
        expr_names[safe] = k
        expr_values[f":{k}"] = v
        expr_parts.append(f"{safe} = :{k}")
    resp = t.update_item(
        Key={"worker_id": worker_id},
        UpdateExpression="SET " + ", ".join(expr_parts),
        ExpressionAttributeValues=expr_values,
        ExpressionAttributeNames=expr_names,
        ReturnValues="ALL_NEW",
    )
    return resp.get("Attributes", {})

def set_2fa(worker_id: str, code: str, expiry_iso: str):
    update(worker_id, {"two_fa_code": code, "two_fa_expiry": expiry_iso})

def list_all() -> list:
    return table("workers").scan().get("Items", [])
