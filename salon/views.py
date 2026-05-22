import json

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateformat import time_format
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_GET, require_POST

from .forms import ContactMessageForm, LoginForm, RegisterForm, ServiceAvailabilityForm
from .models import Appointment, ContactMessage, ServiceAvailability, UserProfile


SERVICES = [
    {
        "id": "haircuts",
        "name": "Haircuts",
        "description": "Clean trims, shape-ups, layered cuts, and style refreshes for adults and teens.",
        "price": "From KSh 700",
        "image": "https://images.unsplash.com/photo-1562322140-8baeececf3df?auto=format&fit=crop&w=900&q=80",
        "alt": "Stylist cutting hair in a salon",
    },
    {
        "id": "blow-dry",
        "name": "Blow Dry",
        "description": "Wash, blow dry, brush styling, and smooth finishing for everyday or events.",
        "price": "From KSh 800",
        "image": "https://images.unsplash.com/photo-1522337660859-02fbefca4702?auto=format&fit=crop&w=900&q=80",
        "alt": "Salon blow dry service",
    },
    {
        "id": "silk-press",
        "name": "Silk Press",
        "description": "Heat-styled smooth finish with careful prep for natural hair.",
        "price": "From KSh 1,500",
        "image": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=900&q=80",
        "alt": "Smooth styled hair in salon",
    },
    {
        "id": "braiding",
        "name": "Braiding",
        "description": "Protective braid styles, neat parting, finishing, and maintenance guidance.",
        "price": "From KSh 1,500",
        "image": "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=900&q=80",
        "alt": "Braided hairstyle at a salon",
    },
    {
        "id": "weaving-wigs",
        "name": "Weaving and Wigs",
        "description": "Weave installation, wig fitting, styling, and natural-looking finishing.",
        "price": "From KSh 2,000",
        "image": "https://images.unsplash.com/photo-1595476108010-b4d1f102b1b1?auto=format&fit=crop&w=900&q=80",
        "alt": "Styled hair for wig and weave service",
    },
    {
        "id": "hair-treatment",
        "name": "Hair Treatment",
        "description": "Deep conditioning, scalp care, protein treatments, and repair routines.",
        "price": "From KSh 1,000",
        "image": "https://images.unsplash.com/photo-1633681926022-84c23e8cb2d6?auto=format&fit=crop&w=900&q=80",
        "alt": "Salon hair tools and treatment station",
    },
    {
        "id": "hair-coloring",
        "name": "Hair Coloring",
        "description": "Color application, retouch, highlights, glossing, toning, and color refresh.",
        "price": "From KSh 2,500",
        "image": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=900&q=80",
        "alt": "Salon color and hair care station",
    },
    {
        "id": "relaxing-retouch",
        "name": "Relaxing and Retouch",
        "description": "Relaxer application, new growth retouch, neutralizing, and aftercare styling.",
        "price": "From KSh 1,200",
        "image": "https://images.unsplash.com/photo-1522337660859-02fbefca4702?auto=format&fit=crop&w=900&q=80",
        "alt": "Hair relaxing and retouch service",
    },
    {
        "id": "kids-hair",
        "name": "Kids Hair",
        "description": "Gentle hair care, trimming, braiding, and simple styling for children.",
        "price": "From KSh 500",
        "image": "https://images.unsplash.com/photo-1519415387722-a1c3bbef716c?auto=format&fit=crop&w=900&q=80",
        "alt": "Gentle salon service setup",
    },
    {
        "id": "hair-styling",
        "name": "Hair Styling",
        "description": "Cuts, blowouts, silk presses, braids, relaxers, treatments, and event styling.",
        "price": "From KSh 1,000",
        "image": "https://images.unsplash.com/photo-1562322140-8baeececf3df?auto=format&fit=crop&w=900&q=80",
        "alt": "Stylist finishing a client's hair",
    },
    {
        "id": "color-studio",
        "name": "Color Studio",
        "description": "Gloss, root touch-ups, highlights, balayage, corrective color, and toning.",
        "price": "From KSh 2,500",
        "image": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=900&q=80",
        "alt": "Salon color and hair care station",
    },
    {
        "id": "barber-cuts",
        "name": "Barber Cuts",
        "description": "Classic cuts, modern cuts, shape-ups, and clean finishing.",
        "price": "From KSh 500",
        "image": "https://images.unsplash.com/photo-1622286346003-c9c7e63b1088?auto=format&fit=crop&w=900&q=80",
        "alt": "Barber cutting hair in a barbershop",
    },
    {
        "id": "fades",
        "name": "Fades",
        "description": "Low, mid, high, taper, skin fades, and sharp line-up finishing.",
        "price": "From KSh 600",
        "image": "https://images.unsplash.com/photo-1621605815971-fbc98d665033?auto=format&fit=crop&w=900&q=80",
        "alt": "Barber fade haircut service",
    },
    {
        "id": "beard-trim-shaping",
        "name": "Beard Trim and Shaping",
        "description": "Beard trimming, shaping, line-ups, grooming, and clean razor finish.",
        "price": "From KSh 400",
        "image": "https://images.unsplash.com/photo-1503951914875-452162b0f3f1?auto=format&fit=crop&w=900&q=80",
        "alt": "Barber grooming beard service",
    },
    {
        "id": "barbershop",
        "name": "Barbershop",
        "description": "Clean cuts, fades, beard shaping, line-ups, grooming, and classic barber services.",
        "price": "From KSh 500",
        "image": "https://images.unsplash.com/photo-1622286346003-c9c7e63b1088?auto=format&fit=crop&w=900&q=80",
        "alt": "Barber cutting hair in a barbershop",
    },
    {
        "id": "facial-treatments",
        "name": "Facial Treatments",
        "description": "Cleansing facials, exfoliation, masks, hydration, and skin refresh treatments.",
        "price": "From KSh 1,500",
        "image": "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?auto=format&fit=crop&w=900&q=80",
        "alt": "Facial skin care treatment",
    },
    {
        "id": "massage",
        "name": "Massage",
        "description": "Relaxation massage, tension relief, and calm spa bodywork sessions.",
        "price": "From KSh 2,000",
        "image": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?auto=format&fit=crop&w=900&q=80",
        "alt": "Spa massage treatment room",
    },
    {
        "id": "waxing",
        "name": "Waxing",
        "description": "Face and body waxing services with clean prep and aftercare.",
        "price": "From KSh 500",
        "image": "https://images.unsplash.com/photo-1519823551278-64ac92734fb1?auto=format&fit=crop&w=900&q=80",
        "alt": "Spa treatment room for waxing",
    },
    {
        "id": "eyebrow-shaping",
        "name": "Eyebrow Shaping",
        "description": "Brow shaping, clean-up, definition, and grooming for a polished look.",
        "price": "From KSh 300",
        "image": "https://images.unsplash.com/photo-1519415387722-a1c3bbef716c?auto=format&fit=crop&w=900&q=80",
        "alt": "Beauty specialist preparing a brow treatment",
    },
    {
        "id": "eyelash-services",
        "name": "Eyelash Services",
        "description": "Lash application, lash grooming, and natural or glam lash finishing.",
        "price": "From KSh 800",
        "image": "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?auto=format&fit=crop&w=900&q=80",
        "alt": "Makeup and eyelash beauty service",
    },
    {
        "id": "body-scrub",
        "name": "Body Scrub",
        "description": "Body exfoliation, skin smoothing, and relaxing spa polish treatments.",
        "price": "From KSh 2,000",
        "image": "https://images.unsplash.com/photo-1607006483224-78b8b66e2c2f?auto=format&fit=crop&w=900&q=80",
        "alt": "Spa towels and body treatment setup",
    },
    {
        "id": "steam-treatment",
        "name": "Steam Treatment",
        "description": "Hair or skin steam sessions to support hydration, cleansing, and treatment absorption.",
        "price": "From KSh 800",
        "image": "https://images.unsplash.com/photo-1519823551278-64ac92734fb1?auto=format&fit=crop&w=900&q=80",
        "alt": "Spa steam treatment room",
    },
    {
        "id": "spa-treatment",
        "name": "Spa Treatments",
        "description": "Facials, massage, body scrubs, waxing, brow shaping, and skin refresh packages.",
        "price": "From KSh 1,500",
        "image": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?auto=format&fit=crop&w=900&q=80",
        "alt": "Spa massage treatment room",
    },
    {
        "id": "manicure",
        "name": "Manicure",
        "description": "Nail shaping, cuticle care, hand care, polish, and clean finishing.",
        "price": "From KSh 700",
        "image": "https://images.unsplash.com/photo-1604654894610-df63bc536371?auto=format&fit=crop&w=900&q=80",
        "alt": "Manicure polish service",
    },
    {
        "id": "pedicure",
        "name": "Pedicure",
        "description": "Foot soak, nail care, smoothing, polish, and relaxing pedicure finish.",
        "price": "From KSh 1,000",
        "image": "https://images.unsplash.com/photo-1519014816548-bf5fe059798b?auto=format&fit=crop&w=900&q=80",
        "alt": "Pedicure and nail care service",
    },
    {
        "id": "gel-polish",
        "name": "Gel Polish",
        "description": "Durable gel polish application with neat prep and glossy finishing.",
        "price": "From KSh 800",
        "image": "https://images.unsplash.com/photo-1596178060671-7a80dc8059ea?auto=format&fit=crop&w=900&q=80",
        "alt": "Gel polish bottles on a manicure table",
    },
    {
        "id": "acrylic-nails",
        "name": "Acrylic Nails",
        "description": "Acrylic nail sets, fills, shaping, polish, and custom finishing.",
        "price": "From KSh 1,500",
        "image": "https://images.unsplash.com/photo-1604654894610-df63bc536371?auto=format&fit=crop&w=900&q=80",
        "alt": "Acrylic nail service",
    },
    {
        "id": "nail-art",
        "name": "Nail Art",
        "description": "Simple and detailed nail art, accents, designs, and special occasion sets.",
        "price": "From KSh 300",
        "image": "https://images.unsplash.com/photo-1596178060671-7a80dc8059ea?auto=format&fit=crop&w=900&q=80",
        "alt": "Nail art polish bottles",
    },
    {
        "id": "nails",
        "name": "Nails",
        "description": "Classic manicures, gel polish, pedicures, nail art, and bridal nail sets.",
        "price": "From KSh 800",
        "image": "https://images.unsplash.com/photo-1604654894610-df63bc536371?auto=format&fit=crop&w=900&q=80",
        "alt": "Manicure polish service",
    },
    {
        "id": "makeup",
        "name": "Makeup",
        "description": "Soft glam, full glam, event makeup, photo-ready looks, and touch-ups.",
        "price": "From KSh 1,500",
        "image": "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?auto=format&fit=crop&w=900&q=80",
        "alt": "Makeup brushes and beauty products",
    },
    {
        "id": "bridal-package",
        "name": "Bridal Packages",
        "description": "Bride and group packages for hair, makeup, nails, grooming, and prep.",
        "price": "Custom quote",
        "image": "https://images.unsplash.com/photo-1519741497674-611481863552?auto=format&fit=crop&w=900&q=80",
        "alt": "Bridal beauty preparation",
    },
]


def index(request):
    return render(request, "salon/index.html", {"services": SERVICES})


def about(request):
    return render(request, "salon/about.html")


def services(request):
    return render(request, "salon/services.html", {"services": SERVICES})


def contact(request):
    contact_success = False
    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()
            contact_success = True
            form = ContactMessageForm()
    else:
        form = ContactMessageForm()

    return render(request, "salon/contact.html", {"contact_form": form, "contact_success": contact_success})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("index")
    else:
        form = RegisterForm()

    return render(request, "salon/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            login(request, form.user)
            return redirect("index")
    else:
        form = LoginForm()

    return render(request, "salon/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("index")


def is_staff_user(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_staff_user, login_url="login")
def staff_dashboard(request):
    User = get_user_model()
    appointments = Appointment.objects.all()[:25]
    contact_messages = ContactMessage.objects.all()[:25]
    availabilities = ServiceAvailability.objects.all()[:50]
    users = User.objects.select_related("profile").order_by("-date_joined")[:25]

    context = {
        "appointments": appointments,
        "contact_messages": contact_messages,
        "availabilities": availabilities,
        "availability_form": ServiceAvailabilityForm(),
        "users": users,
        "appointment_count": Appointment.objects.count(),
        "pending_appointments": Appointment.objects.filter(confirmed=False).count(),
        "message_count": ContactMessage.objects.count(),
        "pending_messages": ContactMessage.objects.filter(status=ContactMessage.STATUS_PENDING).count(),
        "user_count": User.objects.count(),
    }
    return render(request, "salon/staff_dashboard.html", context)


@require_POST
@user_passes_test(is_staff_user, login_url="login")
def staff_update(request):
    action = request.POST.get("action")

    if action == "confirm_appointment":
        appointment = get_object_or_404(Appointment, id=request.POST.get("appointment_id"))
        appointment.confirmed = True
        appointment.save(update_fields=["confirmed"])
        messages.success(request, "Appointment marked as confirmed.")
    elif action == "unconfirm_appointment":
        appointment = get_object_or_404(Appointment, id=request.POST.get("appointment_id"))
        appointment.confirmed = False
        appointment.save(update_fields=["confirmed"])
        messages.success(request, "Appointment moved back to pending.")
    elif action == "verify_message":
        contact_message = get_object_or_404(ContactMessage, id=request.POST.get("message_id"))
        contact_message.status = ContactMessage.STATUS_VERIFIED
        contact_message.save(update_fields=["status"])
        messages.success(request, "Message marked as verified.")
    elif action == "pending_message":
        contact_message = get_object_or_404(ContactMessage, id=request.POST.get("message_id"))
        contact_message.status = ContactMessage.STATUS_PENDING
        contact_message.save(update_fields=["status"])
        messages.success(request, "Message moved back to pending.")
    elif action == "add_availability":
        form = ServiceAvailabilityForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Service availability added.")
        else:
            messages.error(request, "Please check the service availability form.")
    elif action == "delete_availability":
        availability = get_object_or_404(ServiceAvailability, id=request.POST.get("availability_id"))
        availability.delete()
        messages.success(request, "Service availability deleted.")
    else:
        messages.error(request, "Unknown staff action.")

    return redirect("staff_dashboard")


@require_GET
def services_api(request):
    return JsonResponse({"services": SERVICES})


@require_GET
def availability_api(request):
    service = request.GET.get("service")
    date_value = request.GET.get("date")
    availabilities = ServiceAvailability.objects.filter(is_active=True)

    if service:
        availabilities = availabilities.filter(service=service)

    if date_value:
        preferred_date = parse_date(date_value)
        if preferred_date is None:
            return JsonResponse({"error": "Date must use YYYY-MM-DD format."}, status=400)
        availabilities = availabilities.filter(day_of_week=preferred_date.weekday())

    slots = [
        {
            "id": availability.id,
            "service": availability.service,
            "service_label": availability.get_service_display(),
            "staff_member": availability.staff_member,
            "day_of_week": availability.day_of_week,
            "day_label": availability.get_day_of_week_display(),
            "appointment_time": availability.appointment_time.strftime("%H:%M"),
            "appointment_time_label": time_format(availability.appointment_time, "g:i A"),
        }
        for availability in availabilities
    ]
    return JsonResponse({"availability": slots})


@require_POST
def appointments_api(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON."}, status=400)

    required = ["name", "phone", "service", "preferred_date", "availability_id"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return JsonResponse({"error": f"Missing fields: {', '.join(missing)}."}, status=400)

    valid_services = {service_id for service_id, _ in Appointment.SERVICE_CHOICES}
    if payload["service"] not in valid_services:
        return JsonResponse({"error": "Please choose a valid service."}, status=400)

    preferred_date = parse_date(payload["preferred_date"])
    if preferred_date is None:
        return JsonResponse({"error": "Preferred date must use YYYY-MM-DD format."}, status=400)

    availability = get_object_or_404(
        ServiceAvailability,
        id=payload["availability_id"],
        service=payload["service"],
        day_of_week=preferred_date.weekday(),
        is_active=True,
    )

    appointment = Appointment.objects.create(
        name=payload["name"].strip(),
        phone=payload["phone"].strip(),
        email=payload.get("email", "").strip(),
        service=payload["service"],
        preferred_date=preferred_date,
        staff_member=availability.staff_member,
        appointment_time=availability.appointment_time,
        note=payload.get("note", "").strip(),
    )

    return JsonResponse(
        {
            "message": "Your appointment request has been received.",
            "appointment": {
                "id": appointment.id,
                "name": appointment.name,
                "service": appointment.get_service_display(),
                "preferred_date": appointment.preferred_date.isoformat(),
                "staff_member": appointment.staff_member,
                "appointment_time": appointment.appointment_time.strftime("%H:%M"),
            },
        },
        status=201,
    )

