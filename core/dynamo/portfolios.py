"""Portfolio & position CRUD."""
import uuid
from datetime import datetime
from .client import table

def get_by_investor(investor_id: str) -> dict | None:
    resp = table("portfolios").get_item(Key={"investor_id": investor_id})
    return resp.get("Item")

def upsert(investor_id: str, data: dict) -> dict:
    t = table("portfolios")
    item = {
        "investor_id":    investor_id,
        "positions":      data.get("positions", []),  # list of {asset, amount, currency, value}
        "total_aum":      str(data.get("total_aum", 0)),
        "pnl_net":        str(data.get("pnl_net", 0)),
        "pnl_cumulative": str(data.get("pnl_cumulative", 0)),
        "updated_at":     datetime.utcnow().isoformat(),
    }
    t.put_item(Item=item)
    return item
