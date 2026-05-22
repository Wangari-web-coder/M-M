from django.contrib import admin

from .models import Appointment, ContactMessage, ServiceAvailability, UserProfile


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "service", "preferred_date", "staff_member", "appointment_time", "confirmed", "created_at")
    list_filter = ("service", "confirmed", "preferred_date", "staff_member")
    search_fields = ("name", "phone", "email", "staff_member")


@admin.register(ServiceAvailability)
class ServiceAvailabilityAdmin(admin.ModelAdmin):
    list_display = ("service", "staff_member", "day_of_week", "appointment_time", "is_active")
    list_editable = ("is_active",)
    list_filter = ("service", "day_of_week", "is_active")
    search_fields = ("staff_member",)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone_number", "created_at")
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email", "phone_number")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "created_at")
    search_fields = ("full_name", "email", "message")
    readonly_fields = ("created_at",)
    actions = ("mark_verified", "mark_pending")

    @admin.action(description="Mark selected messages as verified")
    def mark_verified(self, request, queryset):
        queryset.update(status=ContactMessage.STATUS_VERIFIED)

    @admin.action(description="Mark selected messages as pending")
    def mark_pending(self, request, queryset):
        queryset.update(status=ContactMessage.STATUS_PENDING)
