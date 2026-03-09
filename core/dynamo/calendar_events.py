"""Team calendar CRUD."""
import uuid
from datetime import datetime
from .client import table

def list_all() -> list:
    return sorted(table("calendar").scan().get("Items", []),
                  key=lambda x: x.get("event_date", ""))

def create(data: dict, creator_name: str) -> dict:
    item = {
        "event_id":    str(uuid.uuid4()),
        "title":       data["title"],
        "description": data.get("description", ""),
        "event_date":  data["event_date"],      # ISO string
        "event_time":  data.get("event_time", ""),
        "attendees":   data.get("attendees", []),
        "created_by":  creator_name,
        "created_at":  datetime.utcnow().isoformat(),
    }
    table("calendar").put_item(Item=item)
    return item

def update(event_id: str, data: dict) -> dict:
    t = table("calendar")
    expr_parts, expr_values, expr_names = [], {}, {}
    for k, v in data.items():
        safe = f"#attr_{k}"
        expr_names[safe] = k
        expr_values[f":{k}"] = v
        expr_parts.append(f"{safe} = :{k}")
    resp = t.update_item(
        Key={"event_id": event_id},
        UpdateExpression="SET " + ", ".join(expr_parts),
        ExpressionAttributeValues=expr_values,
        ExpressionAttributeNames=expr_names,
        ReturnValues="ALL_NEW",
    )
    return resp.get("Attributes", {})

def delete(event_id: str):
    table("calendar").delete_item(Key={"event_id": event_id})
