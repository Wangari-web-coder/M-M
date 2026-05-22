const { createElement: h, useEffect, useState } = React;

function ServicesApp() {
  const [services, setServices] = useState([]);

  useEffect(() => {
    fetch("/api/services/")
      .then((response) => response.json())
      .then((data) => setServices(data.services))
      .catch(() => setServices([]));
  }, []);

  if (!services.length) {
    return null;
  }

  return services.map((service) =>
    h(
      "article",
      { className: "service-card", key: service.id },
      h("img", { src: service.image, alt: service.alt }),
      h(
        "div",
        null,
        h("h3", null, service.name),
        h("p", null, service.description),
        h("span", null, service.price)
      )
    )
  );
}

function BookingApp({ csrfToken }) {
  const [services, setServices] = useState([]);
  const [availability, setAvailability] = useState([]);
  const [selectedService, setSelectedService] = useState("");
  const [selectedDate, setSelectedDate] = useState("");
  const [status, setStatus] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    fetch("/api/services/")
      .then((response) => response.json())
      .then((data) => setServices(data.services))
      .catch(() => setStatus("Services are temporarily unavailable."));
  }, []);

  useEffect(() => {
    if (!selectedService || !selectedDate) {
      setAvailability([]);
      return;
    }

    fetch(`/api/availability/?service=${encodeURIComponent(selectedService)}&date=${encodeURIComponent(selectedDate)}`)
      .then((response) => response.json())
      .then((data) => setAvailability(data.availability || []))
      .catch(() => {
        setAvailability([]);
        setStatus("Availability is temporarily unavailable.");
      });
  }, [selectedService, selectedDate]);

  function handleSubmit(event) {
    event.preventDefault();
    setIsSubmitting(true);
    setStatus("");

    const formData = new FormData(event.currentTarget);
    const payload = Object.fromEntries(formData.entries());

    fetch("/api/appointments/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken,
      },
      body: JSON.stringify(payload),
    })
      .then(async (response) => {
        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.error || "Could not submit appointment.");
        }
        return data;
      })
      .then((data) => {
        setStatus(
          `${data.message} Reference number: ${data.appointment.id}. Come at ${data.appointment.appointment_time} with ${data.appointment.staff_member}.`
        );
        setSelectedService("");
        setSelectedDate("");
        setAvailability([]);
        event.target.reset();
      })
      .catch((error) => setStatus(error.message))
      .finally(() => setIsSubmitting(false));
  }

  return h(
    "form",
    { className: "booking-form", onSubmit: handleSubmit },
    h("label", null, "Name", h("input", { type: "text", name: "name", placeholder: "Your name", required: true })),
    h("label", null, "Phone", h("input", { type: "tel", name: "phone", placeholder: "Your phone number", required: true })),
    h("label", null, "Email", h("input", { type: "email", name: "email", placeholder: "you@example.com" })),
    h(
      "label",
      null,
      "Service",
      h(
        "select",
        { name: "service", required: true, value: selectedService, onChange: (event) => setSelectedService(event.target.value) },
        h("option", { value: "" }, "Select a service"),
        services.map((service) => h("option", { key: service.id, value: service.id }, service.name))
      )
    ),
    h("label", null, "Preferred date", h("input", { type: "date", name: "preferred_date", required: true, value: selectedDate, onChange: (event) => setSelectedDate(event.target.value) })),
    h(
      "label",
      { className: "wide-field" },
      "Available staff and time",
      h(
        "select",
        { name: "availability_id", required: true, disabled: !selectedService || !selectedDate || !availability.length },
        h("option", { value: "" }, selectedService && selectedDate ? "Select staff and time" : "Choose service and date first"),
        availability.map((slot) =>
          h("option", { key: slot.id, value: slot.id }, `${slot.staff_member} - ${slot.day_label} at ${slot.appointment_time_label}`)
        )
      )
    ),
    selectedService && selectedDate && !availability.length
      ? h("p", { className: "availability-note wide-field" }, "No staff availability has been set for this service on that day.")
      : null,
    h("label", { className: "wide-field" }, "Notes", h("textarea", { name: "note", placeholder: "Tell us anything helpful before your visit" })),
    h("button", { className: "button primary", type: "submit", disabled: isSubmitting }, isSubmitting ? "Sending..." : "Request appointment"),
    h("p", { className: "form-status", role: "status", "aria-live": "polite" }, status)
  );
}

const servicesMount = document.querySelector("#servicesApp");
if (servicesMount) {
  const servicesRoot = ReactDOM.createRoot(servicesMount);
  servicesRoot.render(h(ServicesApp));
}

const bookingMount = document.querySelector("#bookingApp");
if (bookingMount) {
  const bookingRoot = ReactDOM.createRoot(bookingMount);
  bookingRoot.render(h(BookingApp, { csrfToken: bookingMount.dataset.csrfToken }));
}
