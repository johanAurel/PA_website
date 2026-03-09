"""Private Equity company CRUD."""
import uuid
from datetime import datetime
from .client import table

STATUSES = ["pipeline", "due_diligence", "offer_pending", "owned", "processing_sale", "sold", "rejected"]

def list_all() -> list:
    return table("pe_companies").scan().get("Items", [])

def get_by_id(company_id: str) -> dict | None:
    return table("pe_companies").get_item(Key={"company_id": company_id}).get("Item")

def create(data: dict, worker_name: str) -> dict:
    now = datetime.utcnow().isoformat()
    item = {
        "company_id":      str(uuid.uuid4()),
        "name":            data["name"],
        "sector":          data.get("sector", ""),
        "status":          data.get("status", "pipeline"),
        "due_diligence":   data.get("due_diligence", ""),
        "analyst":         worker_name,
        "revenue":         str(data.get("revenue", 0)),
        "ebitda":          str(data.get("ebitda", 0)),
        "enterprise_value":str(data.get("enterprise_value", 0)),
        "equity_stake":    str(data.get("equity_stake", 0)),
        "notes":           data.get("notes", ""),
        "created_at":      now,
        "updated_at":      now,
        "updated_by":      worker_name,
    }
    table("pe_companies").put_item(Item=item)
    return item

def update(company_id: str, updates: dict, worker_name: str) -> dict:
    updates["updated_at"] = datetime.utcnow().isoformat()
    updates["updated_by"] = worker_name
    t = table("pe_companies")
    expr_parts, expr_values, expr_names = [], {}, {}
    for k, v in updates.items():
        safe = f"#attr_{k}"
        expr_names[safe] = k
        expr_values[f":{k}"] = v
        expr_parts.append(f"{safe} = :{k}")
    resp = t.update_item(
        Key={"company_id": company_id},
        UpdateExpression="SET " + ", ".join(expr_parts),
        ExpressionAttributeValues=expr_values,
        ExpressionAttributeNames=expr_names,
        ReturnValues="ALL_NEW",
    )
    return resp.get("Attributes", {})

def delete(company_id: str):
    table("pe_companies").delete_item(Key={"company_id": company_id})
