import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Appointment, ContactMessage, ServiceAvailability, UserProfile


class SalonSiteTests(TestCase):
    def test_homepage_loads(self):
        response = self.client.get(reverse("index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "M &amp;M Spa, Salon &amp; Barbershop")

    def test_page_templates_load(self):
        for route_name in ["about", "services", "contact", "login", "register"]:
            with self.subTest(route_name=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)

    def test_services_api_returns_services(self):
        response = self.client.get(reverse("services_api"))

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.json()["services"]), 4)

    def test_appointment_api_creates_booking_request(self):
        availability = ServiceAvailability.objects.create(
            service="hair-styling",
            staff_member="Maya",
            day_of_week=0,
            appointment_time="10:30",
        )
        payload = {
            "name": "Amina",
            "phone": "+254759862023",
            "email": "amina@example.com",
            "service": "hair-styling",
            "preferred_date": "2026-06-15",
            "availability_id": availability.id,
            "note": "Afternoon preferred",
        }

        response = self.client.post(
            reverse("appointments_api"),
            data=json.dumps(payload),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertEqual(Appointment.objects.first().name, "Amina")
        self.assertEqual(Appointment.objects.first().staff_member, "Maya")

    def test_availability_api_returns_slots_for_service_and_date(self):
        ServiceAvailability.objects.create(
            service="barbershop",
            staff_member="Kevin",
            day_of_week=5,
            appointment_time="14:00",
        )

        response = self.client.get(reverse("availability_api"), {"service": "barbershop", "date": "2026-06-20"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["availability"][0]["staff_member"], "Kevin")

    def test_register_creates_user_and_profile(self):
        response = self.client.post(
            reverse("register"),
            data={
                "first_name": "Immah",
                "surname": "Mwangi",
                "email": "immah@example.com",
                "phone_number": "+254759862023",
                "password": "771477",
                "confirm_password": "771477",
            },
        )

        User = get_user_model()
        self.assertRedirects(response, reverse("index"))
        self.assertEqual(User.objects.filter(username="immah@example.com").count(), 1)
        self.assertEqual(UserProfile.objects.get(user__username="immah@example.com").phone_number, "+254759862023")

    def test_login_accepts_registered_email(self):
        User = get_user_model()
        User.objects.create_user(username="client@example.com", email="client@example.com", password="771477")

        response = self.client.post(
            reverse("login"),
            data={"email": "client@example.com", "password": "771477"},
        )

        self.assertRedirects(response, reverse("index"))

    def test_contact_page_saves_message(self):
        response = self.client.post(
            reverse("contact"),
            data={
                "full_name": "Grace Njeri",
                "email": "grace@example.com",
                "message": "I would like to ask about weekend appointments.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(ContactMessage.objects.first().status, ContactMessage.STATUS_PENDING)
        self.assertContains(response, "Thank you. Your message has been sent.")

    def test_staff_dashboard_requires_staff_login(self):
        response = self.client.get(reverse("staff_dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_staff_dashboard_loads_for_staff_user(self):
        User = get_user_model()
        staff_user = User.objects.create_user(username="staff@example.com", password="771477", is_staff=True)
        self.client.force_login(staff_user)

        response = self.client.get(reverse("staff_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manage appointments, messages, and users.")

    def test_staff_can_confirm_appointment_and_verify_message(self):
        User = get_user_model()
        staff_user = User.objects.create_user(username="staff@example.com", password="771477", is_staff=True)
        appointment = Appointment.objects.create(
            name="Client One",
            phone="+254700000000",
            email="client@example.com",
            service="barbershop",
            preferred_date="2026-06-20",
        )
        contact_message = ContactMessage.objects.create(
            full_name="Client Two",
            email="client2@example.com",
            message="Please confirm your opening hours.",
        )
        self.client.force_login(staff_user)

        appointment_response = self.client.post(
            reverse("staff_update"),
            data={"action": "confirm_appointment", "appointment_id": appointment.id},
        )
        message_response = self.client.post(
            reverse("staff_update"),
            data={"action": "verify_message", "message_id": contact_message.id},
        )

        appointment.refresh_from_db()
        contact_message.refresh_from_db()
        self.assertRedirects(appointment_response, reverse("staff_dashboard"))
        self.assertRedirects(message_response, reverse("staff_dashboard"))
        self.assertTrue(appointment.confirmed)
        self.assertEqual(contact_message.status, ContactMessage.STATUS_VERIFIED)

    def test_staff_can_add_service_availability(self):
        User = get_user_model()
        staff_user = User.objects.create_user(username="staff@example.com", password="771477", is_staff=True)
        self.client.force_login(staff_user)

        response = self.client.post(
            reverse("staff_update"),
            data={
                "action": "add_availability",
                "service": "nails",
                "staff_member": "Amara",
                "day_of_week": 4,
                "appointment_time": "09:00",
                "is_active": "on",
            },
        )

        self.assertRedirects(response, reverse("staff_dashboard"))
        self.assertEqual(ServiceAvailability.objects.count(), 1)
        self.assertEqual(ServiceAvailability.objects.first().staff_member, "Amara")
