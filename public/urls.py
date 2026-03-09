from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("who-we-are/", views.who_we_are, name="who_we_are"),
    path("who-we-are/our-culture/", views.culture, name="culture"),
    path("who-we-are/leadership/", views.leadership, name="leadership"),
    path("who-we-are/civic-priorities/", views.civic, name="civic"),
    path("what-we-do/", views.what_we_do, name="what_we_do"),
    path("what-we-do/private-equity/", views.private_equity, name="private_equity"),
    path("what-we-do/private-credit/", views.private_credit, name="private_credit"),
    path("what-we-do/real-estate/", views.real_estate_public, name="real_estate_public"),
    path("what-we-do/fixed-income-fx/", views.fixed_income, name="fixed_income"),
    path("careers/", views.careers, name="careers"),
    path("research/", views.research, name="research"),
    path("research/<str:article_id>/", views.article_detail, name="article_detail"),
    path("contact/", views.contact, name="contact"),
    path("privacy/", views.privacy, name="privacy"),
    path("terms/", views.terms, name="terms"),
    path("notices/", views.notices, name="notices"),
    path("disclosures/", views.disclosures, name="disclosures"),
    path("sign-in/", views.sign_in_redirect, name="sign_in"),
    # AJAX
    path("api/credit-apply/", views.credit_apply_api, name="credit_apply_api"),
    path("api/contact-send/", views.contact_send_api, name="contact_send_api"),
]
