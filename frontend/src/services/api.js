import axios from "axios";

const IS_DEV = import.meta.env.DEV;

const baseURL = import.meta.env.VITE_API_BASE_URL || "/api";

/** Axios instance shared across the app */
const api = axios.create({
  baseURL,
  timeout: 30_000, // 30 s per request — Render cold starts need this
});

// ── Retry interceptor ────────────────────────────────────────────────────────
// Retries on: network errors, 502, 503, 504 (transient backend issues).
// Does NOT retry on: 400, 401, 403, 404, 422 (client / logic errors).

const RETRYABLE_STATUS = new Set([502, 503, 504]);
const MAX_RETRIES = 5;
const BASE_DELAY_MS = 500;

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const config = error.config;

    // Don't retry if already retried MAX_RETRIES times
    if (!config) return Promise.reject(error);
    config.__retryCount = config.__retryCount || 0;

    const isNetworkError = !error.response; // fetch failed / no connection
    const isRetryableStatus =
      error.response && RETRYABLE_STATUS.has(error.response.status);

    if (
      (isNetworkError || isRetryableStatus) &&
      config.__retryCount < MAX_RETRIES
    ) {
      config.__retryCount += 1;
      const delay = BASE_DELAY_MS * Math.pow(2, config.__retryCount - 1);
      if (IS_DEV) {
        console.log(
          `[api] Retry ${config.__retryCount}/${MAX_RETRIES} in ${delay}ms — ${config.url}`
        );
      }
      await new Promise((resolve) => setTimeout(resolve, delay));
      return api(config);
    }

    return Promise.reject(error);
  }
);

// ── Exports ──────────────────────────────────────────────────────────────────

/** Health-check the root endpoint */
export async function checkHealth() {
  const { data } = await api.get("/");
  return data;
}

/** Fetch all filter options (branch groups, categories, regions, …) */
export async function getFilters() {
  const { data } = await api.get("/filters");
  return data;
}

/** Run a prediction */
export async function predict(payload) {
  const { data } = await api.post("/predict", payload);
  return data;
}

export default api;
