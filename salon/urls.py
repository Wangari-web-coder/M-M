from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.about, name="about"),
    path("services/", views.services, name="services"),
    path("contact/", views.contact, name="contact"),
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("staff/", views.staff_dashboard, name="staff_dashboard"),
    path("staff/update/", views.staff_update, name="staff_update"),
    path("api/services/", views.services_api, name="services_api"),
    path("api/availability/", views.availability_api, name="availability_api"),
    path("api/appointments/", views.appointments_api, name="appointments_api"),
]
