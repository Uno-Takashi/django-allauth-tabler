from allauth.account import views
from demo import VERSION
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="account_email")),
    path("accounts/", include("allauth.urls")),
    *([path("", include("allauth.idp.urls"))] if VERSION >= (65, 10) else []),
    path("links/email/<key>/", views.confirm_email, name="account_confirm_email"),
    path("links/password/done/", views.password_reset_from_key_done, name="account_reset_password_from_key_done"),
    path("links/password/sent/", views.password_reset_done, name="account_reset_password_done"),
    path("links/password/<uidb36>-<key>/", views.password_reset_from_key, name="account_reset_password_from_key"),
]
