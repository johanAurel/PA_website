"""Articles (research/news) CRUD."""
import uuid
from datetime import datetime
from boto3.dynamodb.conditions import Attr
from .client import table

def list_published(limit=20) -> list:
    resp = table("articles").scan(FilterExpression=Attr("status").eq("published"))
    items = resp.get("Items", [])
    return sorted(items, key=lambda x: x.get("published_at", ""), reverse=True)[:limit]

def get_by_id(article_id: str) -> dict | None:
    resp = table("articles").get_item(Key={"article_id": article_id})
    return resp.get("Item")

def list_all() -> list:
    return sorted(table("articles").scan().get("Items", []),
                  key=lambda x: x.get("created_at", ""), reverse=True)

def create(data: dict, author_name: str) -> dict:
    now = datetime.utcnow().isoformat()
    item = {
        "article_id":    str(uuid.uuid4()),
        "title":         data["title"],
        "body":          data["body"],
        "category":      data.get("category", "general"),
        "status":        data.get("status", "draft"),
        "author":        author_name,
        "created_at":    now,
        "published_at":  now if data.get("status") == "published" else "",
        "tags":          data.get("tags", ""),
    }
    table("articles").put_item(Item=item)
    return item

def update(article_id: str, updates: dict) -> dict:
    t = table("articles")
    expr_parts, expr_values, expr_names = [], {}, {}
    for k, v in updates.items():
        safe = f"#attr_{k}"
        expr_names[safe] = k
        expr_values[f":{k}"] = v
        expr_parts.append(f"{safe} = :{k}")
    resp = t.update_item(
        Key={"article_id": article_id},
        UpdateExpression="SET " + ", ".join(expr_parts),
        ExpressionAttributeValues=expr_values,
        ExpressionAttributeNames=expr_names,
        ReturnValues="ALL_NEW",
    )
    return resp.get("Attributes", {})

def delete(article_id: str):
    table("articles").delete_item(Key={"article_id": article_id})
