from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", auth_views.LoginView.as_view(template_name="dashboard/login.html",
                                                redirect_authenticated_user=True), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("account/", auth_views.PasswordChangeView.as_view(
        template_name="dashboard/password.html",
        success_url=reverse_lazy("dashboard:password_done")), name="password"),
    path("account/done/", auth_views.PasswordChangeDoneView.as_view(
        template_name="dashboard/password_done.html"), name="password_done"),
    path("contact/", views.contact, name="contact"),
    path("publish/", views.publish_page, name="publish"),
    path("edit/<slug:section>/", views.single, name="single"),
    path("list/<slug:section>/", views.list_view, name="list"),
    path("list/<slug:section>/new/", views.item_edit, name="item_new"),
    path("list/<slug:section>/<int:pk>/", views.item_edit, name="item_edit"),
    path("list/<slug:section>/<int:pk>/delete/", views.item_delete, name="item_delete"),
    path("list/<slug:section>/<int:pk>/<str:direction>/", views.item_move, name="item_move"),
]

