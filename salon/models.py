from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    phone_number = models.CharField(max_length=40)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} profile"


class Appointment(models.Model):
    SERVICE_CHOICES = [
        ("haircuts", "Haircuts"),
        ("blow-dry", "Blow dry"),
        ("silk-press", "Silk press"),
        ("braiding", "Braiding"),
        ("weaving-wigs", "Weaving and wigs"),
        ("hair-treatment", "Hair treatment"),
        ("hair-coloring", "Hair coloring"),
        ("relaxing-retouch", "Relaxing and retouch"),
        ("kids-hair", "Kids hair"),
        ("hair-styling", "Hair styling"),
        ("color-studio", "Color studio"),
        ("barber-cuts", "Barber cuts"),
        ("fades", "Fades"),
        ("beard-trim-shaping", "Beard trim and shaping"),
        ("barbershop", "Barbershop"),
        ("facial-treatments", "Facial treatments"),
        ("massage", "Massage"),
        ("waxing", "Waxing"),
        ("eyebrow-shaping", "Eyebrow shaping"),
        ("eyelash-services", "Eyelash services"),
        ("body-scrub", "Body scrub"),
        ("steam-treatment", "Steam treatment"),
        ("spa-treatment", "Spa treatment"),
        ("manicure", "Manicure"),
        ("pedicure", "Pedicure"),
        ("gel-polish", "Gel polish"),
        ("acrylic-nails", "Acrylic nails"),
        ("nail-art", "Nail art"),
        ("nails", "Nails"),
        ("makeup", "Makeup"),
        ("bridal-package", "Bridal package"),
    ]
    DAY_CHOICES = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    service = models.CharField(max_length=40, choices=SERVICE_CHOICES)
    preferred_date = models.DateField()
    staff_member = models.CharField(max_length=120, blank=True)
    appointment_time = models.TimeField(null=True, blank=True)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.get_service_display()} on {self.preferred_date}"


class ServiceAvailability(models.Model):
    service = models.CharField(max_length=40, choices=Appointment.SERVICE_CHOICES)
    staff_member = models.CharField(max_length=120)
    day_of_week = models.IntegerField(choices=Appointment.DAY_CHOICES)
    appointment_time = models.TimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["day_of_week", "appointment_time", "service", "staff_member"]
        verbose_name_plural = "service availabilities"

    def __str__(self):
        return f"{self.get_service_display()} with {self.staff_member} on {self.get_day_of_week_display()} at {self.appointment_time:%H:%M}"


class ContactMessage(models.Model):
    STATUS_PENDING = "pending"
    STATUS_VERIFIED = "verified"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_VERIFIED, "Verified"),
    ]

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} - {self.email}"
