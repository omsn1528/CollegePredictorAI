/**
 * initializeApp()
 *
 * Single entry-point that orchestrates the full startup sequence:
 *   1. waitForBackend()   → GET /  with retries + exponential backoff
 *   2. loadFilters()      → GET /filters  (single call after backend is confirmed ready)
 *
 * The caller receives live status updates via `onStatus(message)` so the UI
 * can show progressive loading text instead of a blank spinner.
 *
 * Throws on final failure so the caller can show the error + Retry button.
 */

import { checkHealth, getFilters } from "./api.js";

const IS_DEV = import.meta.env.DEV;

const HEALTH_RETRIES = 6;        // up to 6 health-check attempts
const HEALTH_BASE_MS = 500;      // 500 → 1000 → 2000 → 4000 → 8000 → 16000

/**
 * @param {(msg: string) => void} onStatus   — called with each status string
 * @returns {Promise<object>}                — the /filters data
 */
export async function initializeApp(onStatus) {
  const log = (msg) => {
    if (IS_DEV) console.log(`[init] ${msg}`);
    onStatus?.(msg);
  };

  // ── Step 1: Wait for backend ─────────────────────────────────────────────
  log("Connecting to server…");

  let lastError = null;
  for (let attempt = 1; attempt <= HEALTH_RETRIES; attempt++) {
    try {
      await checkHealth();
      log("Server ready.");
      break; // success → continue
    } catch (err) {
      lastError = err;
      if (attempt === HEALTH_RETRIES) {
        // All retries exhausted
        throw new Error(
          "Could not reach the backend after several attempts. " +
            "The server may be starting up — please try again in a moment."
        );
      }
      const delay = HEALTH_BASE_MS * Math.pow(2, attempt - 1);
      log(`Checking server… (attempt ${attempt}/${HEALTH_RETRIES})`);
      await new Promise((r) => setTimeout(r, delay));
    }
  }

  // ── Step 2: Load filters ─────────────────────────────────────────────────
  log("Loading filter options…");
  try {
    const filters = await getFilters();
    log("Initialization complete.");
    return filters;
  } catch (err) {
    throw new Error(
      "Backend is reachable but /filters failed: " +
        (err?.response?.data?.detail || err.message)
    );
  }
}
