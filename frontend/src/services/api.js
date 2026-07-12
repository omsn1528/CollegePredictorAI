import axios from "axios";

const baseURL = import.meta.env.VITE_API_BASE_URL || "/api";
const api = axios.create({
  baseURL,
  timeout: 15000,
});

/** Fetch all filter options in one round-trip. */
export async function getFilters() {
  const { data } = await api.get("/filters");
  return data;
}

/**
 * Run a prediction.
 * @param {Object} payload  – matches PredictRequest on the backend
 * @returns {{ total, method, value, results[] }}
 */
export async function predict(payload) {
  const { data } = await api.post("/predict", payload);
  return data;
}

export default api;
