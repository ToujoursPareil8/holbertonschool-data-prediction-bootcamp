// URL de l'API configurable (voir .env.example). Défaut : API lancée en local.
export const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

const TIMEOUT_MS = 10000;

export class ApiError extends Error {
  constructor(kind, message) {
    super(message);
    this.kind = kind; // "validation" | "unavailable" | "network" | "invalid"
  }
}

function isValidResponse(body) {
  return (
    body &&
    Array.isArray(body.predictions) &&
    body.predictions.every(
      (p) =>
        typeof p.attraction_id === "string" &&
        typeof p.predicted_wait_time === "number" &&
        Number.isFinite(p.predicted_wait_time) &&
        p.predicted_wait_time >= 0,
    )
  );
}

// Une seule requête POST /predict par appel ; jamais de valeurs de démonstration en cas d'échec.
export async function predictWaitTimes(conditions) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  let response;
  try {
    response = await fetch(`${API_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(conditions),
      signal: controller.signal,
    });
  } catch {
    throw new ApiError("network", "Impossible de joindre le service d'estimation.");
  } finally {
    clearTimeout(timer);
  }

  if (response.status === 422) {
    throw new ApiError("validation", "Certaines valeurs ne sont pas acceptées. Vérifiez le formulaire.");
  }
  if (!response.ok) {
    throw new ApiError("unavailable", "Le service est momentanément indisponible.");
  }

  let body;
  try {
    body = await response.json();
  } catch {
    throw new ApiError("invalid", "La réponse du service est illisible.");
  }
  if (!isValidResponse(body)) {
    throw new ApiError("invalid", "La réponse du service est incomplète.");
  }
  return body;
}
