"""Investor CRUD operations against DynamoDB."""
import uuid
from datetime import datetime
from boto3.dynamodb.conditions import Key, Attr
from .client import table

# ── Schema reference ──────────────────────────────────────────────────────────
# PK: investor_id (UUID string)
# email, password_hash, phone, joined_date, investment_term,
# aum, pnl_cumulative, pnl_net, status, two_fa_code, two_fa_expiry

def get_by_email(email: str) -> dict | None:
    t = table("investors")
    resp = t.scan(FilterExpression=Attr("email").eq(email.lower()))
    items = resp.get("Items", [])
    return items[0] if items else None

def get_by_id(investor_id: str) -> dict | None:
    t = table("investors")
    resp = t.get_item(Key={"investor_id": investor_id})
    return resp.get("Item")

def create(data: dict) -> dict:
    t = table("investors")
    item = {
        "investor_id":     str(uuid.uuid4()),
        "email":           data["email"].lower(),
        "password_hash":   data["password_hash"],
        "phone":           data.get("phone", ""),
        "full_name":       data.get("full_name", ""),
        "joined_date":     datetime.utcnow().isoformat(),
        "investment_term": data.get("investment_term", ""),
        "aum":             str(data.get("aum", 0)),
        "pnl_net":         str(data.get("pnl_net", 0)),
        "pnl_cumulative":  str(data.get("pnl_cumulative", 0)),
        "status":          data.get("status", "active"),
        "two_fa_code":     "",
        "two_fa_expiry":   "",
    }
    t.put_item(Item=item)
    return item

def update(investor_id: str, updates: dict) -> dict:
    t = table("investors")
    expr_parts, expr_values, expr_names = [], {}, {}
    for k, v in updates.items():
        safe = f"#attr_{k}"
        expr_names[safe] = k
        expr_values[f":{k}"] = v
        expr_parts.append(f"{safe} = :{k}")
    resp = t.update_item(
        Key={"investor_id": investor_id},
        UpdateExpression="SET " + ", ".join(expr_parts),
        ExpressionAttributeValues=expr_values,
        ExpressionAttributeNames=expr_names,
        ReturnValues="ALL_NEW",
    )
    return resp.get("Attributes", {})

def delete(investor_id: str):
    table("investors").delete_item(Key={"investor_id": investor_id})

def list_all() -> list:
    resp = table("investors").scan()
    return resp.get("Items", [])

def set_2fa(investor_id: str, code: str, expiry_iso: str):
    update(investor_id, {"two_fa_code": code, "two_fa_expiry": expiry_iso})

def clear_2fa(investor_id: str):
    update(investor_id, {"two_fa_code": "", "two_fa_expiry": ""})
