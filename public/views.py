"""Public-facing views."""
import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.conf import settings
from django.core.mail import send_mail
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

from core.dynamo import articles as articles_db, credit as credit_db

# ── Helpers ────────────────────────────────────────────────────────────────────
def _ctx(extra=None):
    return extra or {}

# ── Pages ──────────────────────────────────────────────────────────────────────
def home(request):
    return render(request, "public/home.html")

def who_we_are(request):
    return render(request, "public/who_we_are.html")

def culture(request):
    return render(request, "public/culture.html")

def leadership(request):
    return render(request, "public/leadership.html")

def civic(request):
    return render(request, "public/civic.html")

def what_we_do(request):
    return render(request, "public/what_we_do.html")

def private_equity(request):
    return render(request, "public/private_equity.html")

def private_credit(request):
    return render(request, "public/private_credit.html")

def real_estate_public(request):
    return render(request, "public/real_estate.html")

def fixed_income(request):
    return render(request, "public/fixed_income.html")

def careers(request):
    return render(request, "public/careers.html")

def research(request):
    try:
        published = articles_db.list_published()
    except Exception:
        published = []
    return render(request, "public/research.html", {"articles": published})

def article_detail(request, article_id):
    try:
        article = articles_db.get_by_id(article_id)
    except Exception:
        article = None
    if not article or article.get("status") != "published":
        return redirect("research")
    return render(request, "public/article_detail.html", {"article": article})

def contact(request):
    return render(request, "public/contact.html")

def privacy(request):
    return render(request, "public/legal.html", {"page": "privacy"})

def terms(request):
    return render(request, "public/legal.html", {"page": "terms"})

def notices(request):
    return render(request, "public/legal.html", {"page": "notices"})

def disclosures(request):
    return render(request, "public/legal.html", {"page": "disclosures"})

def sign_in_redirect(request):
    return render(request, "public/sign_in_redirect.html")

# ── AJAX endpoints ─────────────────────────────────────────────────────────────
@require_POST
def credit_apply_api(request):
    try:
        data = json.loads(request.body)
        app_type = data.get("app_type", "individual")
        if app_type == "business":
            risk = credit_db.grade_business(data)
        else:
            risk = credit_db.grade_individual(data)
        app = credit_db.save_application(data, app_type, risk)
        # Email the credit team
        send_mail(
            subject=f"New {app_type.title()} Credit Application – Grade {risk['grade']}",
            message=f"Application ID: {app['application_id']}\nRisk Grade: {risk['grade']}\n"
                    f"Description: {risk.get('desc','')}\nNotes: {risk.get('notes','')}\n\n"
                    f"Applicant data:\n{json.dumps(data, indent=2)}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.FIRM_CREDIT_EMAIL],
            fail_silently=True,
        )
        return JsonResponse({
            "ok": True,
            "grade": risk.get("grade"),
            "description": risk.get("desc", ""),
            "pd_range": f"{risk.get('pd_low','')}-{risk.get('pd_high','')}%" if "pd_low" in risk else f"{risk.get('pd','')}%",
            "notes": risk.get("notes", ""),
            "message": "Your application has been received. A team member will contact you.",
        })
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)

@require_POST
def contact_send_api(request):
    try:
        data = json.loads(request.body)
        send_mail(
            subject=f"Website Enquiry – {data.get('subject','General')}",
            message=f"From: {data.get('name','')} <{data.get('email','')}>\n"
                    f"Phone: {data.get('phone','')}\n\nMessage:\n{data.get('message','')}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.FIRM_EMAIL],
            fail_silently=True,
        )
        return JsonResponse({"ok": True})
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)
