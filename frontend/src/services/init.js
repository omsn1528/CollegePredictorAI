/**
 * initializeApp()
 *
 * Single entry-point that orchestrates the full startup sequence:
 *   1. waitForBackend()   → GET /  with aggressive retries (up to ~2 min)
 *   2. loadFilters()      → GET /filters  with 3 retries
 *
 * Designed to survive Render free-tier cold starts (30–90 seconds).
 *
 * The caller receives live status updates via `onStatus(message)` so the UI
 * can show progressive loading text instead of a blank spinner.
 *
 * Throws on final failure so the caller can show the error + Retry button.
 */

import { checkHealth, getFilters } from "./api.js";

const IS_DEV = import.meta.env.DEV;

// ── Health check config ──────────────────────────────────────────────────────
// 12 retries with capped exponential backoff:
//   1s → 2s → 4s → 8s → 10s → 10s → 10s → 10s → 10s → 10s → 10s → 10s
// Total wait: ~95 seconds — plenty of time for Render cold start.
const HEALTH_RETRIES  = 12;
const HEALTH_BASE_MS  = 1000;
const HEALTH_MAX_MS   = 10000;   // cap at 10s between retries

// ── Filters config ───────────────────────────────────────────────────────────
const FILTERS_RETRIES = 3;
const FILTERS_DELAY_MS = 2000;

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
      lastError = null;
      break; // success → continue
    } catch (err) {
      lastError = err;
      if (attempt === HEALTH_RETRIES) {
        // All retries exhausted
        throw new Error(
          "Could not reach the backend after several attempts. " +
            "The server may be starting up — please wait a moment."
        );
      }
      const delay = Math.min(HEALTH_BASE_MS * Math.pow(2, attempt - 1), HEALTH_MAX_MS);
      log(`Waking up server… (attempt ${attempt}/${HEALTH_RETRIES})`);
      await new Promise((r) => setTimeout(r, delay));
    }
  }

  // ── Step 2: Load filters (with retries) ──────────────────────────────────
  log("Loading filter options…");
  let filtersError = null;

  for (let attempt = 1; attempt <= FILTERS_RETRIES; attempt++) {
    try {
      const filters = await getFilters();

      // Sanity check — if the backend returned empty/broken data, retry
      if (!filters || !filters.categories || filters.categories.length === 0) {
        throw new Error("Server returned empty filter data");
      }

      log("Initialization complete.");
      return filters;
    } catch (err) {
      filtersError = err;
      if (attempt < FILTERS_RETRIES) {
        log(`Loading filters… (retry ${attempt}/${FILTERS_RETRIES})`);
        await new Promise((r) => setTimeout(r, FILTERS_DELAY_MS));
      }
    }
  }

  throw new Error(
    "Backend is reachable but filter data could not be loaded. " +
      (filtersError?.response?.data?.detail || filtersError?.message || "Please try again.")
  );
}
