"""Private credit application CRUD + risk grading engine."""
import uuid
from datetime import datetime
from .client import table

# ── Risk grading tables ───────────────────────────────────────────────────────
BUSINESS_GRADES = {
    1:  {"desc": "Excellent",    "pd_low": 1,  "pd_high": 2,  "notes": "Strong sponsor, low leverage, predictable cash flows"},
    2:  {"desc": "Very Good",    "pd_low": 2,  "pd_high": 4,  "notes": "Moderate leverage, stable industry, good covenant compliance"},
    3:  {"desc": "Good",         "pd_low": 4,  "pd_high": 6,  "notes": "Medium leverage, cyclical industry, some concentration"},
    4:  {"desc": "Satisfactory", "pd_low": 6,  "pd_high": 8,  "notes": "Moderate stress risk, EBITDA volatility, mid-market sponsor"},
    5:  {"desc": "Moderate",     "pd_low": 8,  "pd_high": 12, "notes": "High leverage, mid-to-high risk industry, covenant light"},
    6:  {"desc": "Marginal",     "pd_low": 12, "pd_high": 20, "notes": "Stressed industry, weak sponsor support, high EBITDA volatility"},
    7:  {"desc": "Substantial",  "pd_low": 20, "pd_high": 30, "notes": "Distressed / turnaround, single customer dependency, covenant-lite"},
    8:  {"desc": "High",         "pd_low": 30, "pd_high": 50, "notes": "Special situations, speculative cash flows, unitranche / unsecured only"},
    9:  {"desc": "Very High",    "pd_low": 50, "pd_high": 70, "notes": "Distressed, limited collateral, short-term recovery possible"},
    10: {"desc": "Extreme",      "pd_low": 70, "pd_high": 100,"notes": "Default imminent, restructuring likely, mostly unsecured"},
}

INDIVIDUAL_GRADES = {
    2:  {"pd": 3,  "lgd": 15, "notes": "Very low expected loss, pricing margin mostly fund target + illiquidity"},
    5:  {"pd": 10, "lgd": 50, "notes": "Mid-market leveraged, needs pricing above EL + risk premium"},
    7:  {"pd": 25, "lgd": 60, "notes": "Special situations, bespoke structuring required"},
    10: {"pd": 80, "lgd": 95, "notes": "Extreme, likely rejected or for distressed fund allocation"},
}

def grade_business(data: dict) -> dict:
    """Score a business credit application and return grade + risk info."""
    score = 0
    # Simple scoring heuristic – adjust weights as needed
    leverage = float(data.get("leverage_ratio", 5))
    ebitda_growth = float(data.get("ebitda_growth", 0))
    collateral = data.get("collateral_type", "unsecured")
    sponsor_quality = int(data.get("sponsor_quality", 3))  # 1-5

    if leverage < 2:    score += 1
    elif leverage < 3:  score += 2
    elif leverage < 4:  score += 3
    elif leverage < 5:  score += 5
    elif leverage < 6:  score += 6
    else:               score += 8

    if ebitda_growth > 15:   score -= 1
    elif ebitda_growth < -5: score += 2

    if collateral == "first_lien":   score -= 1
    elif collateral == "second_lien":score += 0
    elif collateral == "unsecured":  score += 2

    score -= (sponsor_quality - 3)  # Better sponsor → lower score

    grade = max(1, min(10, score))
    info = BUSINESS_GRADES[grade]
    pd_mid = (info["pd_low"] + info["pd_high"]) / 2
    return {"grade": grade, **info, "pd_mid": pd_mid}

def grade_individual(data: dict) -> dict:
    """Score an individual credit application."""
    score = 0
    credit_score = int(data.get("credit_score", 650))
    dti = float(data.get("dti_ratio", 0.4))
    collateral = data.get("collateral_type", "unsecured")

    if credit_score >= 750:  score += 1
    elif credit_score >= 700:score += 3
    elif credit_score >= 650:score += 5
    elif credit_score >= 600:score += 7
    else:                    score += 9

    if dti < 0.2:   score = max(1, score - 1)
    elif dti > 0.5: score = min(10, score + 2)

    if collateral == "secured": score = max(1, score - 1)

    grade = max(1, min(10, score))
    # Map to nearest individual grade
    available = list(INDIVIDUAL_GRADES.keys())
    closest = min(available, key=lambda g: abs(g - grade))
    info = INDIVIDUAL_GRADES[closest]
    el = round(info["pd"] * info["lgd"] / 100, 2)
    return {"grade": grade, "pd": info["pd"], "lgd": info["lgd"], "el": el, "notes": info["notes"]}

def save_application(data: dict, app_type: str, risk_result: dict) -> dict:
    now = datetime.utcnow().isoformat()
    item = {
        "application_id": str(uuid.uuid4()),
        "app_type":       app_type,  # 'business' | 'individual'
        "status":         "pending_review",
        "submitted_at":   now,
        "risk_grade":     str(risk_result.get("grade", "")),
        "risk_desc":      risk_result.get("desc", ""),
        "risk_notes":     risk_result.get("notes", ""),
        **{k: str(v) for k, v in data.items()},
    }
    table("credit_apps").put_item(Item=item)
    return item

def list_all() -> list:
    return sorted(table("credit_apps").scan().get("Items", []),
                  key=lambda x: x.get("submitted_at", ""), reverse=True)
