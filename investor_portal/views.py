"""Investor portal views."""
import json
from functools import wraps
from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.views.decorators.http import require_POST

from core.dynamo import investors as inv_db, portfolios as port_db, articles as art_db
from core.auth_utils import (
    check_password, generate_2fa_code, get_2fa_expiry,
    validate_2fa_code, send_2fa_email, hash_password,
)

# ── Auth decorator ─────────────────────────────────────────────────────────────
def investor_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("investor_id"):
            return redirect("investor_login")
        return view_func(request, *args, **kwargs)
    return wrapper

def _get_investor(request):
    return inv_db.get_by_id(request.session["investor_id"])

# ── Views ──────────────────────────────────────────────────────────────────────
def login_view(request):
    if request.session.get("investor_id"):
        return redirect("investor_dashboard")
    error = None
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        investor = inv_db.get_by_email(email)
        if investor and check_password(password, investor["password_hash"]):
            code = generate_2fa_code()
            expiry = get_2fa_expiry()
            inv_db.set_2fa(investor["investor_id"], code, expiry)
            request.session["pending_investor_id"] = investor["investor_id"]
            try:
                send_2fa_email(email, code, settings.FIRM_NAME)
            except Exception:
                pass  # log in production
            return redirect("investor_verify")
        else:
            error = "Invalid credentials."
    return render(request, "investor/login.html", {"error": error})

def verify_2fa(request):
    pending_id = request.session.get("pending_investor_id")
    if not pending_id:
        return redirect("investor_login")
    error = None
    if request.method == "POST":
        submitted = request.POST.get("code", "").strip()
        investor = inv_db.get_by_id(pending_id)
        if investor and validate_2fa_code(
            investor.get("two_fa_code", ""),
            investor.get("two_fa_expiry", ""),
            submitted,
        ):
            inv_db.clear_2fa(investor["investor_id"])
            del request.session["pending_investor_id"]
            request.session["investor_id"] = investor["investor_id"]
            return redirect("investor_dashboard")
        else:
            error = "Invalid or expired code."
    return render(request, "investor/verify.html", {"error": error})

def logout_view(request):
    request.session.flush()
    return redirect("investor_login")

@investor_required
def dashboard(request):
    investor = _get_investor(request)
    portfolio = None
    try:
        portfolio = port_db.get_by_investor(investor["investor_id"])
    except Exception:
        pass
    return render(request, "investor/dashboard.html", {
        "investor": investor,
        "portfolio": portfolio,
    })

@investor_required
def portfolio(request):
    investor = _get_investor(request)
    portfolio = None
    try:
        portfolio = port_db.get_by_investor(investor["investor_id"])
    except Exception:
        pass
    return render(request, "investor/portfolio.html", {
        "investor": investor,
        "portfolio": portfolio,
    })

@investor_required
def documents(request):
    investor = _get_investor(request)
    from core.dynamo.client import table
    from boto3.dynamodb.conditions import Attr
    docs = []
    try:
        resp = table("documents").scan(
            FilterExpression=Attr("investor_id").eq(investor["investor_id"])
        )
        docs = sorted(resp.get("Items", []), key=lambda x: x.get("created_at",""), reverse=True)
    except Exception:
        pass
    return render(request, "investor/documents.html", {"docs": docs})

@investor_required
def research(request):
    articles = []
    try:
        articles = art_db.list_published()
    except Exception:
        pass
    return render(request, "investor/research.html", {"articles": articles})

@investor_required
def profile(request):
    investor = _get_investor(request)
    success = None
    error = None
    if request.method == "POST":
        updates = {}
        if request.POST.get("phone"):
            updates["phone"] = request.POST["phone"]
        if request.POST.get("full_name"):
            updates["full_name"] = request.POST["full_name"]
        if updates:
            try:
                inv_db.update(investor["investor_id"], updates)
                investor = _get_investor(request)
                success = "Profile updated."
            except Exception as e:
                error = str(e)
    return render(request, "investor/profile.html", {
        "investor": investor,
        "success": success,
        "error": error,
    })

@investor_required
def change_password(request):
    investor = _get_investor(request)
    success = error = None
    if request.method == "POST":
        current = request.POST.get("current_password","")
        new_pw  = request.POST.get("new_password","")
        confirm = request.POST.get("confirm_password","")
        if not check_password(current, investor["password_hash"]):
            error = "Current password is incorrect."
        elif new_pw != confirm:
            error = "New passwords do not match."
        elif len(new_pw) < 8:
            error = "Password must be at least 8 characters."
        else:
            try:
                inv_db.update(investor["investor_id"], {"password_hash": hash_password(new_pw)})
                success = "Password changed successfully."
            except Exception as e:
                error = str(e)
    return render(request, "investor/change_password.html", {"success": success, "error": error})
