
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("edit/<int:record_id>/", views.edit_record, name="edit_record"),
    path("delete/<int:record_id>/", views.delete_record, name="delete_record"),
]
