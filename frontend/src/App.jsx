import { useEffect, useState } from "react";
import "./style.css";

export default function App() {
  const [services, setServices] = useState([]);

  useEffect(() => {
    fetch("/api/services/")
      .then((response) => response.json())
      .then((data) => setServices(data.services));
  }, []);

  return (
    <main className="frontend-preview">
      <h1>M &amp;M Spa, Salon &amp; Barbershop</h1>
      <p>React frontend workspace connected to the Django service API.</p>
      <section className="preview-grid">
        {services.map((service) => (
          <article key={service.id}>
            <h2>{service.name}</h2>
            <p>{service.description}</p>
            <strong>{service.price}</strong>
          </article>
        ))}
      </section>
    </main>
  );
}
