// Valeurs envoyées à l'API = valeurs anglaises du contrat POST /predict ; les libellés sont en français.
export const DAYS = [
  { value: "Monday", label: "Lundi" },
  { value: "Tuesday", label: "Mardi" },
  { value: "Wednesday", label: "Mercredi" },
  { value: "Thursday", label: "Jeudi" },
  { value: "Friday", label: "Vendredi" },
  { value: "Saturday", label: "Samedi" },
  { value: "Sunday", label: "Dimanche" },
];

export const WEATHERS = [
  { value: "Sunny", label: "Ensoleillé", icon: "☀️" },
  { value: "Cloudy", label: "Nuageux", icon: "☁️" },
  { value: "Rainy", label: "Pluvieux", icon: "🌧️" },
  { value: "Storm", label: "Orageux", icon: "⛈️" },
];

export const HOURS = Array.from({ length: 12 }, (_, i) => 9 + i); // 9 à 20

export const ATTRACTIONS = [
  {
    id: "t_rex_escape",
    name: "T-Rex Escape",
    icon: "🦖",
    description: "Une course-poursuite dans l'enclos du plus célèbre des prédateurs.",
  },
  {
    id: "raptor_river",
    name: "Raptor River",
    icon: "🌊",
    description: "Une descente en bouée au milieu d'une meute de vélociraptors.",
  },
  {
    id: "jurassic_safari",
    name: "Jurassic Safari",
    icon: "🚙",
    description: "Un safari en véhicule tout-terrain à travers la vallée des herbivores.",
  },
];

export const DEFAULT_FORM = {
  day_of_week: "Saturday",
  hour: 14,
  weather: "Sunny",
  is_school_holiday: 1,
};
