from django.urls import path
from . import views

urlpatterns = [
    path("",        views.dashboard, name="investor_dashboard"),
    path("login/",  views.login_view, name="investor_login"),
    path("verify/", views.verify_2fa, name="investor_verify"),
    path("logout/", views.logout_view, name="investor_logout"),
    path("portfolio/",  views.portfolio, name="investor_portfolio"),
    path("documents/",  views.documents, name="investor_documents"),
    path("research/",   views.research, name="investor_research"),
    path("profile/",    views.profile, name="investor_profile"),
    path("change-password/", views.change_password, name="investor_change_password"),
]
