import { useRef, useState } from "react";
import { ApiError, predictWaitTimes } from "./api.js";
import { ATTRACTIONS, DAYS, DEFAULT_FORM, HOURS, WEATHERS } from "./constants.js";

const labelOf = (list, value) => list.find((item) => item.value === value)?.label ?? value;

const fieldClass =
  "mt-1 w-full rounded-lg border border-jungle-700 bg-jungle-900 px-3 py-2.5 text-base text-stone-100 " +
  "focus:border-amber-glow focus:outline-none focus:ring-2 focus:ring-amber-glow/40";

function Spinner() {
  return (
    <span
      aria-hidden="true"
      className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-jungle-950 border-t-transparent"
    />
  );
}

function AttractionCard({ attraction, prediction }) {
  return (
    <li className="rounded-xl border border-jungle-700 bg-jungle-900 p-5">
      <p className="text-3xl" aria-hidden="true">
        {attraction.icon}
      </p>
      <h3 className="mt-2 text-lg font-semibold">{attraction.name}</h3>
      {prediction === undefined ? (
        <p className="mt-1 text-sm text-stone-300">{attraction.description}</p>
      ) : prediction === null ? (
        <p className="mt-3 text-base text-stone-300">Estimation indisponible</p>
      ) : (
        <p className="mt-3 text-2xl font-bold text-amber-glow">
          Environ {Math.round(prediction)} min
        </p>
      )}
    </li>
  );
}

export default function App() {
  const [form, setForm] = useState(DEFAULT_FORM);
  const [status, setStatus] = useState("idle"); // idle | loading | success | error
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null); // { byId, conditions, model_version }
  const submitting = useRef(false);

  const update = (field, value) => setForm((previous) => ({ ...previous, [field]: value }));

  async function handleSubmit(event) {
    event.preventDefault();
    if (submitting.current) return; // pas d'envois répétés pendant une requête
    submitting.current = true;

    const conditions = { ...form };
    setStatus("loading");
    setError(null);
    setResult(null); // les anciennes estimations ne passent pas pour des résultats frais

    try {
      const body = await predictWaitTimes(conditions);
      const byId = Object.fromEntries(
        body.predictions.map((p) => [p.attraction_id, p.predicted_wait_time]),
      );
      setResult({ byId, conditions, modelVersion: body.model_version });
      setStatus("success");
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught
          : new ApiError("network", "Une erreur inattendue est survenue."),
      );
      setStatus("error");
    } finally {
      submitting.current = false;
    }
  }

  const loading = status === "loading";

  return (
    <div className="min-h-screen">
      <header className="border-b border-jungle-800 bg-jungle-900">
        <div className="mx-auto flex max-w-4xl items-center gap-3 px-4 py-4">
          <span className="text-2xl" aria-hidden="true">
            🦕
          </span>
          <span className="text-lg font-bold tracking-widest text-amber-glow">JURASSIC WAIT</span>
        </div>
      </header>

      <main className="mx-auto max-w-4xl px-4 py-8 sm:py-12">
        <section>
          <h1 className="text-3xl font-bold leading-tight sm:text-4xl">Préparez votre aventure</h1>
          <p className="mt-3 max-w-2xl text-lg text-stone-300">
            Indiquez le jour, l'heure et la météo de votre visite : nous estimons combien de
            temps vous attendrez à chacune des trois attractions, pour choisir par laquelle
            commencer.
          </p>
        </section>

        <section aria-labelledby="form-title" className="mt-8 rounded-2xl bg-jungle-800 p-5 sm:p-7">
          <h2 id="form-title" className="text-xl font-semibold">
            Votre visite
          </h2>
          <form onSubmit={handleSubmit} className="mt-4" noValidate>
            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block text-sm font-medium">
                Jour de la semaine
                <select
                  className={fieldClass}
                  value={form.day_of_week}
                  onChange={(e) => update("day_of_week", e.target.value)}
                  disabled={loading}
                >
                  {DAYS.map((day) => (
                    <option key={day.value} value={day.value}>
                      {day.label}
                    </option>
                  ))}
                </select>
              </label>

              <label className="block text-sm font-medium">
                Heure d'arrivée
                <select
                  className={fieldClass}
                  value={form.hour}
                  onChange={(e) => update("hour", Number(e.target.value))}
                  disabled={loading}
                >
                  {HOURS.map((hour) => (
                    <option key={hour} value={hour}>
                      {hour} h
                    </option>
                  ))}
                </select>
              </label>

              <label className="block text-sm font-medium">
                Météo
                <select
                  className={fieldClass}
                  value={form.weather}
                  onChange={(e) => update("weather", e.target.value)}
                  disabled={loading}
                >
                  {WEATHERS.map((weather) => (
                    <option key={weather.value} value={weather.value}>
                      {weather.icon} {weather.label}
                    </option>
                  ))}
                </select>
              </label>

              <fieldset disabled={loading}>
                <legend className="text-sm font-medium">Vacances scolaires</legend>
                <div className="mt-1 flex gap-3">
                  {[
                    { value: 1, label: "Oui" },
                    { value: 0, label: "Non" },
                  ].map((option) => (
                    <label
                      key={option.value}
                      className={
                        "flex flex-1 cursor-pointer items-center justify-center gap-2 rounded-lg border px-3 py-2.5 " +
                        (form.is_school_holiday === option.value
                          ? "border-amber-glow bg-jungle-700 font-semibold"
                          : "border-jungle-700 bg-jungle-900")
                      }
                    >
                      <input
                        type="radio"
                        name="is_school_holiday"
                        value={option.value}
                        checked={form.is_school_holiday === option.value}
                        onChange={() => update("is_school_holiday", option.value)}
                        className="accent-amber-400"
                      />
                      {option.label}
                    </label>
                  ))}
                </div>
              </fieldset>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-amber-glow px-5 py-3 text-base font-bold text-jungle-950 transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-70 sm:w-auto"
            >
              {loading && <Spinner />}
              {loading ? "Calcul des estimations…" : "Estimer les temps d'attente"}
            </button>
          </form>

          <div aria-live="polite" className="mt-4">
            {status === "error" && (
              <div role="alert" className="rounded-lg border border-red-400/60 bg-red-950/60 p-4">
                <p className="font-semibold text-red-200">
                  {error.kind === "validation"
                    ? "Formulaire refusé"
                    : error.kind === "network"
                      ? "Service injoignable"
                      : "Estimation impossible"}
                </p>
                <p className="mt-1 text-red-100">{error.message} Réessayez dans un instant.</p>
              </div>
            )}
          </div>
        </section>

        <section aria-labelledby="results-title" className="mt-10">
          <h2 id="results-title" className="text-xl font-semibold">
            {status === "success" ? "Vos estimations" : "Les trois attractions"}
          </h2>
          {status === "success" && (
            <p className="mt-1 text-stone-300">
              {labelOf(DAYS, result.conditions.day_of_week)}, {result.conditions.hour} h,{" "}
              {labelOf(WEATHERS, result.conditions.weather).toLowerCase()},{" "}
              {result.conditions.is_school_holiday ? "pendant" : "hors"} vacances scolaires.
            </p>
          )}

          <ul className="mt-4 grid gap-4 sm:grid-cols-3">
            {ATTRACTIONS.map((attraction) => (
              <AttractionCard
                key={attraction.id}
                attraction={attraction}
                prediction={
                  status === "success" ? (result.byId[attraction.id] ?? null) : undefined
                }
              />
            ))}
          </ul>

          <p className="mt-5 rounded-lg border border-amber-glow/40 bg-jungle-900 p-3 text-sm text-stone-200">
            <strong>À savoir :</strong> ces durées sont des estimations calculées à partir de
            données fictives. Les durées réelles peuvent varier.
          </p>
        </section>
      </main>

      <footer className="border-t border-jungle-800 py-6 text-center text-sm text-stone-400">
        Jurassic Wait - projet pédagogique, données fictives.
      </footer>
    </div>
  );
}
