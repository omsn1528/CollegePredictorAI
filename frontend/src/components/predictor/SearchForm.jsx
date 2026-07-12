import { useEffect, useState } from "react";
import {
  Percent,
  Hash,
  GraduationCap,
  Building2,
  CalendarClock,
  Search,
  AlertCircle,
  BookOpen,
  Loader2,
  RefreshCw,
  MapPin,
  Building,
} from "lucide-react";
import Dropdown from "../common/Dropdown.jsx";
import Button from "../common/Button.jsx";
import { getFilters } from "../../services/api.js";

// ── Static options ─────────────────────────────────────────────────────────────

const INPUT_METHODS = [
  { value: "percentile", label: "Percentile", icon: Percent },
  { value: "rank",       label: "Rank",       icon: Hash },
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

// ── Component ──────────────────────────────────────────────────────────────────

/**
 * SearchForm
 *
 * Fetches filter options from GET /filters (single round-trip).
 * Supports: percentile/rank, category, seat_type, stage, branch,
 *           district, autonomous.
 *
 * Calls onSubmit({ method, value, category, seat_type, stage,
 *                  branch, district, autonomous })
 */
export default function SearchForm({ onSubmit }) {
  // Input state
  const [inputMethod, setInputMethod] = useState("percentile");
  const [value,       setValue]       = useState("");
  const [touched,     setTouched]     = useState(false);
  const [error,       setError]       = useState(null);

  // Filter data from API
  const [categories,    setCategories]    = useState([]);
  const [seatTypes,     setSeatTypes]     = useState([]);
  const [stages,        setStages]        = useState([]);
  const [branches,      setBranches]      = useState([]);
  const [regions,       setRegions]       = useState([]);
  const [collegeTypes,  setCollegeTypes]  = useState([]);
  const [filtersLoading, setFiltersLoading] = useState(true);
  const [filtersError,   setFiltersError]   = useState(null);

  // Selected values
  const [category,    setCategory]    = useState("OPEN");
  const [seatType,    setSeatType]    = useState("Any");
  const [stage,       setStage]       = useState("I");
  const [branch,      setBranch]      = useState("");
  const [region,      setRegion]      = useState("Any");
  const [collegeType, setCollegeType] = useState("Any");

  // Fetch all filters on mount
  function loadFilters() {
    setFiltersLoading(true);
    setFiltersError(null);
    getFilters()
      .then((data) => {
        setCategories(data.categories || []);

        const rawSt = data.seat_types || [];
        const hasAny = rawSt.some((s) => s.value === "Any");
        setSeatTypes(
          hasAny
            ? rawSt
            : [{ value: "Any", label: "Any (all seat types)" }, ...rawSt]
        );

        setBranches(data.branches || []);

        const stgs = data.stages || [];
        // No "Any" option — mixing rounds produces confusing duplicate results.
        // Students should always pick a specific CAP round.
        setStages(
          stgs.map((s) => ({ value: s, label: `CAP Round ${s}` }))
        );
        // Default to Round I
        if (stgs.length > 0) setStage(stgs[0]);

        // Regions from API
        const regionList = data.regions || [];
        setRegions(regionList.map((r) => ({ value: r.value, label: r.label })));

        // College types from API
        const ctList = data.college_types || [];
        setCollegeTypes(ctList.map((ct) => ({ value: ct.value, label: ct.label })));

        if ((data.categories || []).length > 0) {
          setCategory(data.categories[0].value);
        }
      })
      .catch(() =>
        setFiltersError(
          "Could not connect to backend. Make sure the API server is running."
        )
      )
      .finally(() => setFiltersLoading(false));
  }

  useEffect(() => {
    loadFilters();
  }, []);

  // Handlers
  function handleMethodChange(method) {
    setInputMethod(method);
    setValue("");
    setError(null);
    setTouched(false);
  }

  function handleValueChange(e) {
    const next = e.target.value;
    setValue(next);
    if (touched) setError(validateValue(inputMethod, next));
  }

  function handleSubmit(e) {
    e.preventDefault();
    setTouched(true);
    const ve = validateValue(inputMethod, value);
    setError(ve);
    if (ve) return;

    onSubmit?.({
      method:       inputMethod,
      value:        Number(value),
      category,
      seat_type:    seatType,
      stage,
      branch:       branch     || undefined,
      region:       region     !== "Any" ? region     : undefined,
      college_type: collegeType !== "Any" ? collegeType : undefined,
    });
  }

  const hasError = touched && Boolean(error);

  // ── Loading ──
  if (filtersLoading) {
    return (
      <div className="flex flex-col items-center gap-4 py-12 text-slate-500 dark:text-slate-400">
        <Loader2 size={32} className="animate-spin text-brand-500" />
        <p className="font-medium text-[14px]">Loading filter options…</p>
        <p className="text-[12px] text-slate-400 dark:text-slate-500">
          Connecting to the backend API
        </p>
      </div>
    );
  }

  // ── Error ──
  if (filtersError) {
    return (
      <div className="flex flex-col items-center gap-4 py-10">
        <AlertCircle size={28} className="text-rose-500" />
        <div className="text-center">
          <p className="font-semibold text-rose-500 text-[14px] mb-1">
            {filtersError}
          </p>
          <div className="rounded-xl bg-slate-100 dark:bg-white/5 px-4 py-3 text-left mt-3 max-w-sm mx-auto">
            <p className="text-[12px] font-semibold text-slate-600 dark:text-slate-300 mb-1">
              Start the backend:
            </p>
            <code className="text-[12px] font-mono text-brand-600 dark:text-brand-300 block">
              cd "C:\New folder\CollegePredictorAI"
            </code>
            <code className="text-[12px] font-mono text-brand-600 dark:text-brand-300 block">
              .venv\Scripts\Activate.ps1
            </code>
            <code className="text-[12px] font-mono text-brand-600 dark:text-brand-300 block">
              uvicorn api.main:app --reload
            </code>
          </div>
        </div>
        <button
          onClick={loadFilters}
          className="mt-2 flex items-center gap-2 rounded-xl border border-brand-200
                     bg-brand-50 px-4 py-2 text-[13px] font-semibold text-brand-600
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

  // ── Form ──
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
              setError(validateValue(inputMethod, value));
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
            {error}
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

        {/* Seat Type */}
        <Dropdown
          label="Seat Type"
          id="seatType"
          icon={Building2}
          value={seatType}
          onChange={(e) => setSeatType(e.target.value)}
          options={seatTypes.map((s) => ({ value: s.value, label: s.label }))}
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

        {/* Branch */}
        <Dropdown
          label="Branch (optional)"
          id="branch"
          icon={BookOpen}
          value={branch}
          onChange={(e) => setBranch(e.target.value)}
          options={[
            { value: "", label: "All Branches" },
            ...branches.map((b) => ({ value: b, label: b })),
          ]}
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

      </div>

      {/* Hint */}
      <p className="text-center text-[12px] text-slate-400 dark:text-slate-500">
        Leave Branch as &quot;All Branches&quot; to see every matching college.
        Use Seat Type &quot;Any&quot; for the widest results.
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
