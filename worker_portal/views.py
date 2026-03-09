"""Worker portal views."""
import json
from functools import wraps
from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.core.mail import send_mail

from core.dynamo import (
    workers as wkr_db, investors as inv_db, articles as art_db,
    pe_companies as pe_db, credit as credit_db,
    portfolios as port_db, calendar_events as cal_db,
)
from core.auth_utils import (
    check_password, generate_2fa_code, get_2fa_expiry,
    validate_2fa_code, send_2fa_email, hash_password,
)

# ── Auth ────────────────────────────────────────────────────────────────────────
def worker_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("worker_id"):
            return redirect("worker_login")
        return view_func(request, *args, **kwargs)
    return wrapper

def _get_worker(request):
    return wkr_db.get_by_id(request.session["worker_id"])

# ── Auth views ─────────────────────────────────────────────────────────────────
def login_view(request):
    if request.session.get("worker_id"):
        return redirect("worker_dashboard")
    error = None
    if request.method == "POST":
        email = request.POST.get("email","").strip()
        pw    = request.POST.get("password","")
        worker = wkr_db.get_by_email(email)
        if worker and check_password(pw, worker["password_hash"]):
            code   = generate_2fa_code()
            expiry = get_2fa_expiry()
            wkr_db.set_2fa(worker["worker_id"], code, expiry)
            request.session["pending_worker_id"] = worker["worker_id"]
            try:
                send_2fa_email(email, code, settings.FIRM_NAME)
            except Exception:
                pass
            return redirect("worker_verify")
        else:
            error = "Invalid credentials."
    return render(request, "worker/login.html", {"error": error})

def verify_2fa(request):
    pending_id = request.session.get("pending_worker_id")
    if not pending_id:
        return redirect("worker_login")
    error = None
    if request.method == "POST":
        submitted = request.POST.get("code","").strip()
        worker = wkr_db.get_by_id(pending_id)
        if worker and validate_2fa_code(
            worker.get("two_fa_code",""), worker.get("two_fa_expiry",""), submitted
        ):
            wkr_db.set_2fa(worker["worker_id"], "", "")
            del request.session["pending_worker_id"]
            request.session["worker_id"] = worker["worker_id"]
            return redirect("worker_dashboard")
        else:
            error = "Invalid or expired code."
    return render(request, "worker/verify.html", {"error": error})

def logout_view(request):
    request.session.flush()
    return redirect("worker_login")

# ── Dashboard ──────────────────────────────────────────────────────────────────
@worker_required
def dashboard(request):
    worker = _get_worker(request)
    investors = []
    try:
        investors = inv_db.list_all()
    except Exception:
        pass
    total_aum = sum(float(i.get("aum", 0)) for i in investors)
    return render(request, "worker/dashboard.html", {
        "worker": worker,
        "investor_count": len(investors),
        "total_aum": total_aum,
    })

# ── Investor management ────────────────────────────────────────────────────────
@worker_required
def investor_list(request):
    try:
        investors = inv_db.list_all()
    except Exception:
        investors = []
    q = request.GET.get("q","").lower()
    if q:
        investors = [i for i in investors if q in i.get("full_name","").lower() or q in i.get("email","").lower()]
    return render(request, "worker/investor_list.html", {"investors": investors, "q": q})

@worker_required
def investor_add(request):
    error = success = None
    if request.method == "POST":
        try:
            data = {
                "email":           request.POST["email"],
                "password_hash":   hash_password(request.POST["password"]),
                "full_name":       request.POST.get("full_name",""),
                "phone":           request.POST.get("phone",""),
                "aum":             request.POST.get("aum", 0),
                "investment_term": request.POST.get("investment_term",""),
                "status":          request.POST.get("status","active"),
            }
            inv_db.create(data)
            return redirect("worker_investors")
        except Exception as e:
            error = str(e)
    return render(request, "worker/investor_form.html", {"action":"Add","error":error})

@worker_required
def investor_detail(request, iid):
    try:
        investor = inv_db.get_by_id(iid)
        portfolio = port_db.get_by_investor(iid)
    except Exception:
        investor, portfolio = None, None
    return render(request, "worker/investor_detail.html", {
        "investor": investor, "portfolio": portfolio
    })

@worker_required
def investor_edit(request, iid):
    investor = inv_db.get_by_id(iid)
    error = None
    if request.method == "POST":
        updates = {k: request.POST[k] for k in [
            "full_name","phone","aum","investment_term","status"
        ] if request.POST.get(k)}
        if request.POST.get("password"):
            updates["password_hash"] = hash_password(request.POST["password"])
        try:
            inv_db.update(iid, updates)
            return redirect("worker_investor_detail", iid=iid)
        except Exception as e:
            error = str(e)
    return render(request, "worker/investor_form.html", {
        "action":"Edit","investor":investor,"error":error
    })

@worker_required
def investor_delete(request, iid):
    if request.method == "POST":
        inv_db.delete(iid)
        return redirect("worker_investors")
    investor = inv_db.get_by_id(iid)
    return render(request, "worker/confirm_delete.html", {"item": investor, "item_name": investor.get("full_name","")})

@worker_required
def investor_portfolio(request, iid):
    investor = inv_db.get_by_id(iid)
    error = success = None
    portfolio = None
    try:
        portfolio = port_db.get_by_investor(iid)
    except Exception:
        pass
    if request.method == "POST":
        try:
            positions_raw = request.POST.get("positions_json","[]")
            positions = json.loads(positions_raw)
            port_db.upsert(iid, {
                "positions":      positions,
                "total_aum":      request.POST.get("total_aum",0),
                "pnl_net":        request.POST.get("pnl_net",0),
                "pnl_cumulative": request.POST.get("pnl_cumulative",0),
            })
            # Also update investor AUM
            inv_db.update(iid, {
                "aum":            request.POST.get("total_aum","0"),
                "pnl_net":        request.POST.get("pnl_net","0"),
                "pnl_cumulative": request.POST.get("pnl_cumulative","0"),
            })
            success = "Portfolio updated."
            portfolio = port_db.get_by_investor(iid)
        except Exception as e:
            error = str(e)
    return render(request, "worker/investor_portfolio.html", {
        "investor": investor, "portfolio": portfolio,
        "success": success, "error": error,
    })

# ── Articles ───────────────────────────────────────────────────────────────────
@worker_required
def article_list(request):
    try:
        articles = art_db.list_all()
    except Exception:
        articles = []
    return render(request, "worker/article_list.html", {"articles": articles})

@worker_required
def article_new(request):
    worker = _get_worker(request)
    error = None
    if request.method == "POST":
        try:
            art_db.create(request.POST, worker.get("full_name","Staff"))
            return redirect("worker_articles")
        except Exception as e:
            error = str(e)
    return render(request, "worker/article_form.html", {"action":"New","error":error})

@worker_required
def article_edit(request, aid):
    article = art_db.get_by_id(aid)
    worker = _get_worker(request)
    error = None
    if request.method == "POST":
        try:
            updates = dict(request.POST)
            updates.pop("csrfmiddlewaretoken", None)
            updates = {k: v[0] if isinstance(v, list) else v for k,v in updates.items()}
            if updates.get("status") == "published" and not article.get("published_at"):
                updates["published_at"] = datetime.utcnow().isoformat()
            art_db.update(aid, updates)
            return redirect("worker_articles")
        except Exception as e:
            error = str(e)
    return render(request, "worker/article_form.html", {"action":"Edit","article":article,"error":error})

@worker_required
def article_delete(request, aid):
    if request.method == "POST":
        art_db.delete(aid)
        return redirect("worker_articles")
    article = art_db.get_by_id(aid)
    return render(request, "worker/confirm_delete.html", {"item_name": article.get("title","")})

# ── Private Equity ─────────────────────────────────────────────────────────────
@worker_required
def pe_list(request):
    try:
        companies = pe_db.list_all()
    except Exception:
        companies = []
    return render(request, "worker/pe_list.html", {"companies": companies})

@worker_required
def pe_add(request):
    worker = _get_worker(request)
    error = None
    if request.method == "POST":
        try:
            data = dict(request.POST)
            data.pop("csrfmiddlewaretoken", None)
            data = {k: v[0] if isinstance(v,list) else v for k,v in data.items()}
            pe_db.create(data, worker.get("full_name",""))
            return redirect("worker_pe")
        except Exception as e:
            error = str(e)
    return render(request, "worker/pe_form.html", {"action":"Add","error":error,"statuses":pe_db.STATUSES})

@worker_required
def pe_detail(request, cid):
    company = pe_db.get_by_id(cid)
    return render(request, "worker/pe_detail.html", {"company": company})

@worker_required
def pe_edit(request, cid):
    company = pe_db.get_by_id(cid)
    worker  = _get_worker(request)
    error   = None
    if request.method == "POST":
        try:
            data = dict(request.POST)
            data.pop("csrfmiddlewaretoken", None)
            data = {k: v[0] if isinstance(v,list) else v for k,v in data.items()}
            pe_db.update(cid, data, worker.get("full_name",""))
            return redirect("worker_pe_detail", cid=cid)
        except Exception as e:
            error = str(e)
    return render(request, "worker/pe_form.html", {"action":"Edit","company":company,"error":error,"statuses":pe_db.STATUSES})

@worker_required
def pe_delete(request, cid):
    if request.method == "POST":
        pe_db.delete(cid)
        return redirect("worker_pe")
    company = pe_db.get_by_id(cid)
    return render(request, "worker/confirm_delete.html", {"item_name": company.get("name","")})

# ── Private Credit ─────────────────────────────────────────────────────────────
@worker_required
def credit_list(request):
    try:
        apps = credit_db.list_all()
    except Exception:
        apps = []
    return render(request, "worker/credit_list.html", {"applications": apps})

@worker_required
def credit_detail(request, aid):
    from core.dynamo.client import table
    app = table("credit_apps").get_item(Key={"application_id": aid}).get("Item")
    return render(request, "worker/credit_detail.html", {"application": app})

# ── Calendar ───────────────────────────────────────────────────────────────────
@worker_required
def calendar_view(request):
    try:
        events = cal_db.list_all()
    except Exception:
        events = []
    events_json = json.dumps([{
        "id": e["event_id"],
        "title": e["title"],
        "start": e["event_date"] + ("T" + e["event_time"] if e.get("event_time") else ""),
        "description": e.get("description",""),
    } for e in events])
    return render(request, "worker/calendar.html", {"events": events, "events_json": events_json})

@worker_required
def calendar_add(request):
    worker = _get_worker(request)
    error = None
    if request.method == "POST":
        try:
            data = {
                "title":       request.POST["title"],
                "description": request.POST.get("description",""),
                "event_date":  request.POST["event_date"],
                "event_time":  request.POST.get("event_time",""),
                "attendees":   request.POST.getlist("attendees"),
            }
            cal_db.create(data, worker.get("full_name",""))
            return redirect("worker_calendar")
        except Exception as e:
            error = str(e)
    workers_list = []
    try:
        workers_list = wkr_db.list_all()
    except Exception:
        pass
    return render(request, "worker/calendar_form.html", {"action":"Add","error":error,"workers":workers_list})

@worker_required
def calendar_edit(request, eid):
    error = None
    if request.method == "POST":
        try:
            data = {k: request.POST[k] for k in ["title","description","event_date","event_time"] if request.POST.get(k)}
            data["attendees"] = request.POST.getlist("attendees")
            cal_db.update(eid, data)
            return redirect("worker_calendar")
        except Exception as e:
            error = str(e)
    return render(request, "worker/calendar_form.html", {"action":"Edit","error":error})

@worker_required
def calendar_delete(request, eid):
    if request.method == "POST":
        cal_db.delete(eid)
    return redirect("worker_calendar")

# ── Email compose ──────────────────────────────────────────────────────────────
@worker_required
def email_compose(request):
    success = error = None
    investors = []
    try:
        investors = inv_db.list_all()
    except Exception:
        pass
    if request.method == "POST":
        to_email = request.POST.get("to_email","")
        subject  = request.POST.get("subject","")
        body     = request.POST.get("body","")
        try:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [to_email], fail_silently=False)
            success = f"Email sent to {to_email}"
        except Exception as e:
            error = str(e)
    return render(request, "worker/email_compose.html", {
        "investors": investors, "success": success, "error": error
    })

# ── AUM Dashboard ──────────────────────────────────────────────────────────────
@worker_required
def aum_dashboard(request):
    try:
        investors = inv_db.list_all()
    except Exception:
        investors = []
    total_aum  = sum(float(i.get("aum",0))            for i in investors)
    total_pnl  = sum(float(i.get("pnl_cumulative",0)) for i in investors)
    active     = [i for i in investors if i.get("status") == "active"]
    return render(request, "worker/aum_dashboard.html", {
        "investors": investors,
        "total_aum": total_aum,
        "total_pnl": total_pnl,
        "active_count": len(active),
        "aum_data": json.dumps([{
            "name": i.get("full_name","Unknown"),
            "aum":  float(i.get("aum",0)),
        } for i in investors]),
    })
