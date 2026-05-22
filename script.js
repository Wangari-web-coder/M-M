const bookingForm = document.querySelector("#bookingForm");
const formStatus = document.querySelector("#formStatus");

bookingForm.addEventListener("submit", (event) => {
  event.preventDefault();

  const data = new FormData(bookingForm);
  const name = data.get("name");
  const service = data.get("service");
  const date = data.get("date");

  formStatus.textContent = `Thanks, ${name}. Your ${service} request for ${date} has been received.`;
  bookingForm.reset();
});
