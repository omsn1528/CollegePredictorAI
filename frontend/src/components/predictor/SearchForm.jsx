import { useEffect, useState, useRef, useCallback } from "react";
import {
  Percent,
  Hash,
  GraduationCap,
  CalendarClock,
  Search,
  AlertCircle,
  Loader2,
  RefreshCw,
  MapPin,
  Building,
  Users,
  ServerCrash,
  Shield,
} from "lucide-react";
import Dropdown from "../common/Dropdown.jsx";
import Button from "../common/Button.jsx";
import BranchMultiSelect from "../common/BranchMultiSelect.jsx";
import { initializeApp } from "../../services/init.js";
import { predict } from "../../services/api.js";

// ── Static options ─────────────────────────────────────────────────────────────

const INPUT_METHODS = [
  { value: "percentile", label: "Percentile", icon: Percent },
  { value: "rank",       label: "Rank",       icon: Hash },
];

const GENDER_OPTIONS = [
  { value: "Any",    label: "Any Gender" },
  { value: "Male",   label: "Male" },
  { value: "Female", label: "Female" },
];

function validateValue(method, raw) {
  const trimmed = raw.trim();
  if (!trimmed)
    return method === "percentile" ? "Enter your percentile" : "Enter your rank";
  const num = Number(trimmed);
  if (Number.isNaN(num)) return "Enter a valid number";
  if (method === "percentile") {
    if (num < 0 || num > 100) return "Percentile must be 0–100";
  } else {
    if (num < 1 || !Number.isInteger(num))
      return "Enter a valid whole-number rank";
  }
  return null;
}

// ── Status messages shown during initialization ──────────────────────────────

const STATUS_ICONS = {
  "Connecting to server…":       { icon: Loader2, spin: true,  text: "Connecting…" },
  "Server ready.":               { icon: Loader2, spin: true,  text: "Server ready." },
  "Loading filter options…":     { icon: Loader2, spin: true,  text: "Loading filter options…" },
  "Initialization complete.":    { icon: Loader2, spin: true,  text: "Almost ready…" },
};

function getStatusDisplay(msg) {
  for (const [key, val] of Object.entries(STATUS_ICONS)) {
    if (msg?.startsWith(key.replace("…", ""))) return val;
  }
  // Retry messages
  if (msg?.startsWith("Checking server…")) {
    return { icon: Loader2, spin: true, text: msg };
  }
  return { icon: Loader2, spin: true, text: msg };
}

// ── Component ──────────────────────────────────────────────────────────────────

/**
 * SearchForm
 *
 * Uses initializeApp() for robust startup with exponential-backoff retries.
 * Supports: percentile/rank, category, gender, stage, branches (multi),
 *           region, college_type.
 */
export default function SearchForm({ onSubmit }) {
  // Input state
  const [inputMethod, setInputMethod] = useState("percentile");
  const [value,       setValue]       = useState("");
  const [touched,     setTouched]     = useState(false);
  const [inputError,  setInputError]  = useState(null);

  // Filter data from API
  const [categories,         setCategories]         = useState([]);
  const [specialQuotaOptions, setSpecialQuotaOptions] = useState([]);
  const [stages,             setStages]             = useState([]);
  const [branchGroups,       setBranchGroups]       = useState([]);
  const [regions,            setRegions]            = useState([]);
  const [collegeTypes,       setCollegeTypes]       = useState([]);

  // Init state machine
  const [initStatus,  setInitStatus]  = useState("idle"); // idle | loading | ready | error
  const [statusMsg,   setStatusMsg]   = useState("");
  const [initError,   setInitError]   = useState(null);

  // Selected filter values
  const [category,         setCategory]         = useState("OPEN");
  const [specialQuota,     setSpecialQuota]     = useState("None");
  const [gender,           setGender]           = useState("Any");
  const [stage,            setStage]            = useState("2026-I");
  const [selectedBranches, setSelectedBranches] = useState([]);
  const [region,           setRegion]           = useState("Any");
  const [collegeType,      setCollegeType]      = useState("Any");

  // Prevent double-init in React StrictMode
  const initStarted = useRef(false);

  // Auto-retry: track retry count so we can auto-retry a few times before showing manual button
  const autoRetryCount = useRef(0);
  const autoRetryTimer = useRef(null);

  // ── Initialization ──────────────────────────────────────────────────────────
  const runInit = useCallback(() => {
    setInitStatus("loading");
    setInitError(null);
    setStatusMsg("Connecting to server…");

    initializeApp((msg) => setStatusMsg(msg))
      .then((data) => {
        // Categories
        setCategories(data.categories || []);
        if ((data.categories || []).length > 0) {
          setCategory(data.categories[0].value);
        }

        // Special quota options
        setSpecialQuotaOptions(
          data.special_quota_options || [
            { value: "None",   label: "None" },
            { value: "DEF",    label: "Defence (DEF)" },
            { value: "PWD",    label: "Persons with Disability (PWD)" },
            { value: "ORPHAN", label: "Orphan" },
          ]
        );
        // Stages — API returns [{value, label}] with newest first
        // Default is always the first entry (2026-I = CAP Round I 2026-27)
        const stgs = data.stages || [];
        setStages(stgs);  // already [{value, label}] from API
        if (stgs.length > 0) setStage(stgs[0].value);

        // Branch groups (22 groups)
        setBranchGroups(data.branch_groups || []);

        // Regions
        setRegions(data.regions || []);

        // College types
        setCollegeTypes(data.college_types || []);

        setInitStatus("ready");
      })
      .catch((err) => {
        const msg = err.message || "Could not connect to backend.";
        setInitError(msg);

        // Auto-retry up to 3 times with a 5-second delay
        if (autoRetryCount.current < 3) {
          autoRetryCount.current += 1;
          setStatusMsg(`Connection failed. Retrying automatically (${autoRetryCount.current}/3)…`);
          setInitStatus("loading");
          autoRetryTimer.current = setTimeout(() => {
            initStarted.current = false;
            runInit();
          }, 5000);
        } else {
          setInitStatus("error");
        }
      });
  }, []);

  useEffect(() => {
    if (initStarted.current) return;
    initStarted.current = true;
    runInit();
  }, [runInit]);

  // ── Input handlers ──────────────────────────────────────────────────────────
  function handleMethodChange(method) {
    setInputMethod(method);
    setValue("");
    setInputError(null);
    setTouched(false);
  }

  function handleValueChange(e) {
    const next = e.target.value;
    setValue(next);
    if (touched) setInputError(validateValue(inputMethod, next));
  }

  function handleSubmit(e) {
    e.preventDefault();
    setTouched(true);
    const ve = validateValue(inputMethod, value);
    setInputError(ve);
    if (ve) return;

    onSubmit?.({
      method:        inputMethod,
      value:         Number(value),
      category,
      special_quota: specialQuota !== "None" ? specialQuota : undefined,
      gender,
      stage,
      branches:      selectedBranches.length > 0 ? selectedBranches : undefined,
      region:        region      !== "Any" ? region      : undefined,
      college_type:  collegeType !== "Any" ? collegeType : undefined,
    });
  }

  const hasError = touched && Boolean(inputError);

  // ── Loading state ───────────────────────────────────────────────────────────
  if (initStatus === "idle" || initStatus === "loading") {
    const { text } = getStatusDisplay(statusMsg);
    return (
      <div className="flex flex-col items-center gap-4 py-12 text-slate-500 dark:text-slate-400">
        <Loader2 size={32} className="animate-spin text-brand-500" />
        <p className="font-medium text-[14px] text-slate-700 dark:text-slate-200">
          {text || "Connecting…"}
        </p>
        <p className="text-[12px] text-slate-400 dark:text-slate-500">
          {statusMsg !== text ? statusMsg : "Please wait…"}
        </p>
      </div>
    );
  }

  // ── Error state ─────────────────────────────────────────────────────────────
  if (initStatus === "error") {
    return (
      <div className="flex flex-col items-center gap-4 py-10">
        <ServerCrash size={32} className="text-rose-500" />
        <div className="text-center max-w-sm">
          <p className="font-semibold text-rose-500 text-[14px] mb-2">
            Could not connect to backend
          </p>
          <p className="text-[12px] text-slate-500 dark:text-slate-400 mb-4">
            The server may still be waking up. Free-tier servers can take up to 90 seconds.
          </p>
        </div>
        <button
          onClick={() => {
            autoRetryCount.current = 0;
            initStarted.current = false;
            runInit();
          }}
          className="flex items-center gap-2 rounded-xl border border-brand-200
                     bg-brand-50 px-5 py-2.5 text-[13px] font-semibold text-brand-600
                     hover:-translate-y-0.5 transition-transform duration-150
                     dark:border-white/10 dark:bg-white/5 dark:text-brand-300
                     motion-reduce:transition-none"
        >
          <RefreshCw size={14} />
          Retry Connection
        </button>
      </div>
    );
  }

  // ── Form (ready) ────────────────────────────────────────────────────────────
  return (
    <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-6">

      {/* Input method toggle */}
      <div>
        <span className="mb-2 block text-[13px] font-medium text-slate-600 dark:text-slate-300">
          I know my
        </span>
        <div
          role="radiogroup"
          aria-label="Input method"
          className="grid grid-cols-2 gap-2 rounded-2xl bg-slate-100/80 p-1.5 dark:bg-white/5"
        >
          {INPUT_METHODS.map((m) => {
            const Icon = m.icon;
            return (
              <label key={m.value} className="relative cursor-pointer select-none">
                <input
                  type="radio"
                  name="inputMethod"
                  value={m.value}
                  checked={inputMethod === m.value}
                  onChange={() => handleMethodChange(m.value)}
                  className="peer sr-only"
                />
                <span
                  className="flex items-center justify-center gap-2 rounded-xl py-2.5
                             text-[14px] font-semibold text-slate-500 dark:text-slate-400
                             transition-transform duration-150
                             peer-checked:-translate-y-0.5 peer-checked:bg-white
                             peer-checked:text-brand-600 peer-checked:shadow-glass
                             dark:peer-checked:bg-white/10 dark:peer-checked:text-brand-300
                             peer-focus-visible:ring-2 peer-focus-visible:ring-brand-400
                             motion-reduce:transition-none"
                >
                  <Icon size={16} strokeWidth={2.25} />
                  {m.label}
                </span>
              </label>
            );
          })}
        </div>
      </div>

      {/* Numeric input */}
      <div className="flex flex-col gap-1.5">
        <label
          htmlFor="cet-value"
          className="text-[13px] font-medium text-slate-600 dark:text-slate-300"
        >
          {inputMethod === "percentile" ? "Your percentile" : "Your rank"}
        </label>
        <div className="relative">
          <input
            id="cet-value"
            type="number"
            inputMode="decimal"
            placeholder={
              inputMethod === "percentile" ? "e.g. 92.4568" : "e.g. 15234"
            }
            value={value}
            min={inputMethod === "percentile" ? 0 : 1}
            max={inputMethod === "percentile" ? 100 : undefined}
            step={inputMethod === "percentile" ? "0.0001" : "1"}
            onChange={handleValueChange}
            onBlur={() => {
              setTouched(true);
              setInputError(validateValue(inputMethod, value));
            }}
            aria-invalid={hasError}
            aria-describedby={hasError ? "cet-value-error" : undefined}
            className={[
              "w-full rounded-xl border bg-white dark:bg-slate-800 py-3 pl-4 pr-16",
              "text-[15px] font-semibold text-slate-800 dark:text-slate-100",
              "outline-none transition-transform duration-150",
              "focus-visible:-translate-y-0.5",
              "motion-reduce:transition-none",
              hasError
                ? "border-rose-400 dark:border-rose-400"
                : "border-slate-200 focus-visible:border-brand-400 dark:border-slate-600 dark:focus-visible:border-brand-400",
            ].join(" ")}
          />
          <span className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2
                           text-[13px] font-semibold text-slate-400 dark:text-slate-500">
            {inputMethod === "percentile" ? "%" : "rank"}
          </span>
        </div>
        {hasError && (
          <p
            id="cet-value-error"
            className="flex items-center gap-1.5 text-[13px] font-medium
                       text-rose-500 dark:text-rose-400"
          >
            <AlertCircle size={14} />
            {inputError}
          </p>
        )}
      </div>

      {/* ── Primary filters grid (2 col) ── */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

        {/* Category */}
        <Dropdown
          label="Category"
          id="category"
          icon={GraduationCap}
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          options={categories.map((c) => ({ value: c.value, label: c.label }))}
        />

        {/* Gender (replaces Seat Type) */}
        <Dropdown
          label="Gender"
          id="gender"
          icon={Users}
          value={gender}
          onChange={(e) => setGender(e.target.value)}
          options={GENDER_OPTIONS}
        />

        {/* CAP Round */}
        <Dropdown
          label="CAP Round"
          id="stage"
          icon={CalendarClock}
          value={stage}
          onChange={(e) => setStage(e.target.value)}
          options={stages.map((s) => ({ value: s.value, label: s.label }))}
        />

        {/* Preferred Region */}
        <Dropdown
          label="Preferred Region"
          id="region"
          icon={MapPin}
          value={region}
          onChange={(e) => setRegion(e.target.value)}
          options={regions}
        />

        {/* College Type */}
        <Dropdown
          label="College Type"
          id="collegeType"
          icon={Building}
          value={collegeType}
          onChange={(e) => setCollegeType(e.target.value)}
          options={collegeTypes}
        />

        {/* Special Quotas */}
        <Dropdown
          label="Special Quota"
          id="specialQuota"
          icon={Shield}
          value={specialQuota}
          onChange={(e) => setSpecialQuota(e.target.value)}
          options={specialQuotaOptions}
        />

      </div>

      {/* Branch multi-select — full width */}
      <div className="relative">
        <BranchMultiSelect
          groups={branchGroups}
          selected={selectedBranches}
          onChange={setSelectedBranches}
        />
      </div>

      {/* Hint */}
      <p className="text-center text-[12px] text-slate-400 dark:text-slate-500">
        Leave Branch empty to see every matching college.
        Use <strong>Special Quota</strong> for Defence / PWD / Orphan seats.
        Select <strong>Female</strong> to also see Ladies-quota seats.
      </p>

      {/* Submit */}
      <div className="mt-1 flex flex-col items-center">
        <Button
          type="submit"
          variant="primary"
          size="lg"
          icon={Search}
          fullWidth
          className="sm:w-auto sm:px-14"
        >
          Predict Colleges
        </Button>
      </div>

    </form>
  );
}
