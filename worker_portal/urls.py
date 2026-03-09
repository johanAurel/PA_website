from django.urls import path
from . import views

urlpatterns = [
    path("",              views.dashboard,         name="worker_dashboard"),
    path("login/",        views.login_view,        name="worker_login"),
    path("verify/",       views.verify_2fa,        name="worker_verify"),
    path("logout/",       views.logout_view,       name="worker_logout"),
    # Investors
    path("investors/",              views.investor_list,    name="worker_investors"),
    path("investors/add/",          views.investor_add,     name="worker_investor_add"),
    path("investors/<str:iid>/",    views.investor_detail,  name="worker_investor_detail"),
    path("investors/<str:iid>/edit/",views.investor_edit,   name="worker_investor_edit"),
    path("investors/<str:iid>/delete/",views.investor_delete,name="worker_investor_delete"),
    path("investors/<str:iid>/portfolio/",views.investor_portfolio,name="worker_investor_portfolio"),
    # Articles
    path("articles/",              views.article_list,   name="worker_articles"),
    path("articles/new/",          views.article_new,    name="worker_article_new"),
    path("articles/<str:aid>/edit/",views.article_edit,  name="worker_article_edit"),
    path("articles/<str:aid>/delete/",views.article_delete,name="worker_article_delete"),
    # Private Equity
    path("pe/",                  views.pe_list,      name="worker_pe"),
    path("pe/add/",              views.pe_add,       name="worker_pe_add"),
    path("pe/<str:cid>/",        views.pe_detail,    name="worker_pe_detail"),
    path("pe/<str:cid>/edit/",   views.pe_edit,      name="worker_pe_edit"),
    path("pe/<str:cid>/delete/", views.pe_delete,    name="worker_pe_delete"),
    # Private Credit
    path("credit/",              views.credit_list,  name="worker_credit"),
    path("credit/<str:aid>/",    views.credit_detail,name="worker_credit_detail"),
    # Calendar
    path("calendar/",           views.calendar_view, name="worker_calendar"),
    path("calendar/add/",       views.calendar_add,  name="worker_calendar_add"),
    path("calendar/<str:eid>/edit/",   views.calendar_edit,   name="worker_calendar_edit"),
    path("calendar/<str:eid>/delete/", views.calendar_delete, name="worker_calendar_delete"),
    # Email
    path("email/compose/", views.email_compose, name="worker_email_compose"),
    # AUM Dashboard
    path("aum/", views.aum_dashboard, name="worker_aum"),
]
