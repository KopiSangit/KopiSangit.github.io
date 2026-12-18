from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import editor, logins, views
from .lockout import LockoutLoginForm

app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),
    path("editor/", editor.editor, name="editor"),
    path("editor/<slug:part>/", editor.editor_part, name="editor_part"),
    path("login/", auth_views.LoginView.as_view(template_name="dashboard/login.html",
                                                authentication_form=LockoutLoginForm,
                                                redirect_authenticated_user=True), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("account/", auth_views.PasswordChangeView.as_view(
        template_name="dashboard/password.html",
        success_url=reverse_lazy("dashboard:password_done")), name="password"),
    path("account/done/", auth_views.PasswordChangeDoneView.as_view(
        template_name="dashboard/password_done.html"), name="password_done"),
    path("logins/", logins.logins, name="logins"),
    path("logins/<int:pk>/link/", logins.login_link, name="login_link"),
    path("logins/<int:pk>/remove/", logins.login_remove, name="login_remove"),
    path("logins/<int:pk>/unlock/", logins.login_unlock, name="login_unlock"),
    path("set-password/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="dashboard/set_password.html",
        success_url=reverse_lazy("dashboard:set_password_done")), name="set_password"),
    path("set-password/done/", auth_views.PasswordResetCompleteView.as_view(
        template_name="dashboard/set_password_done.html"), name="set_password_done"),
    path("preview/", views.preview, name="preview"),
    path("preview/static/<path:path>", views.preview_file, {"folder": "STATIC_URL"}),
    path("preview/media/<path:path>", views.preview_file, {"folder": "MEDIA_URL"}),
    path("preview/products/", views.preview, {"page": "products"}),
    path("preview/activities/", views.preview, {"page": "activities"}),
    path("preview/<str:lang>/", views.preview, name="preview_lang"),
    path("preview/<str:lang>/products/", views.preview, {"page": "products"}),
    path("preview/<str:lang>/activities/", views.preview, {"page": "activities"}),
    path("contact/", views.contact, name="contact"),
    path("publish/", views.publish_page, name="publish"),
    path("edit/<slug:section>/", views.single, name="single"),
    path("edit/<slug:section>/translate/", views.single_translate, name="single_translate"),
    path("list/<slug:section>/", views.list_view, name="list"),
    path("list/<slug:section>/new/", views.item_edit, name="item_new"),
    path("list/<slug:section>/<int:pk>/", views.item_edit, name="item_edit"),
    path("list/<slug:section>/<int:pk>/delete/", views.item_delete, name="item_delete"),
    path("list/<slug:section>/<int:pk>/translate/", views.item_translate, name="item_translate"),
    path("list/<slug:section>/<int:pk>/<str:direction>/", views.item_move, name="item_move"),
]

