import { Loader2, AlertCircle, SearchX, AlertTriangle, CheckCircle2, Flame } from "lucide-react";
import ResultCard from "./ResultCard.jsx";

// ── Group header ───────────────────────────────────────────────────────────────

function GroupHeader({ icon: Icon, label, count, color }) {
  return (
    <div className={`flex items-center gap-2 mb-3 ${color}`}>
      <Icon size={15} strokeWidth={2.5} />
      <h3 className="text-[14px] font-bold">{label}</h3>
      <span className="ml-auto rounded-full bg-current/10 px-2 py-0.5 text-[11px] font-semibold opacity-80">
        {count}
      </span>
    </div>
  );
}

// ── Main component ─────────────────────────────────────────────────────────────

/**
 * ResultsSection
 *
 * Display order (per spec): Moderate → Safe → Reach
 * Within each group: abs(margin) ascending — closest to user's input first
 * (Sorting is done by the backend; frontend just groups and displays)
 *
 * Props
 * -----
 * loading  – boolean
 * error    – string | null
 * data     – { total, shown, method, value, results[] } | null
 */
export default function ResultsSection({ loading, error, data }) {

  // ── Loading ──
  if (loading) {
    return (
      <section className="w-full px-5 pb-20 sm:px-8">
        <div className="mx-auto max-w-3xl">
          <div className="flex flex-col items-center gap-3 py-20
                          text-slate-500 dark:text-slate-400">
            <Loader2 size={32} className="animate-spin text-brand-500" />
            <p className="font-medium text-[14px]">Searching 30,832 cutoffs…</p>
          </div>
        </div>
      </section>
    );
  }

  // ── Error ──
  if (error) {
    return (
      <section className="w-full px-5 pb-20 sm:px-8">
        <div className="mx-auto max-w-3xl">
          <div className="flex flex-col items-center gap-3 py-16 text-rose-500">
            <AlertCircle size={28} />
            <p className="font-semibold text-center text-[14px] max-w-sm">{error}</p>
            <p className="text-[12px] text-slate-400 dark:text-slate-500 text-center">
              Make sure the backend is running:{" "}
              <code className="font-mono">uvicorn api.main:app --reload</code>
            </p>
          </div>
        </div>
      </section>
    );
  }

  if (!data) return null;

  // ── Zero results ──
  if (data.results.length === 0) {
    return (
      <section className="w-full px-5 pb-20 sm:px-8">
        <div className="mx-auto max-w-3xl">
          <div className="flex flex-col items-center gap-3 py-16 text-slate-400">
            <SearchX size={32} />
            <p className="font-semibold text-slate-600 dark:text-slate-300 text-[14px]">
              No colleges found
            </p>
            <p className="text-[12px] text-center max-w-sm text-slate-500 dark:text-slate-400">
              {data.hint || 'Try changing Category, Seat Type or CAP Round. Use "Any" for Seat Type to see all seat types.'}
            </p>
          </div>
        </div>
      </section>
    );
  }

  // ── Group results — order: Moderate → Safe → Reach ──
  // Backend already sorts by abs(margin) within groups
  const moderate = data.results.filter((r) => r.chance === "Moderate");
  const safe     = data.results.filter((r) => r.chance === "Safe");
  const reach    = data.results.filter((r) => r.chance === "Reach");

  const methodLabel =
    data.method === "percentile"
      ? `${data.value} percentile`
      : `Rank ${Number(data.value).toLocaleString()}`;

  return (
    <section
      id="results"
      className="w-full px-5 pb-24 sm:px-8
                 bg-slate-50 dark:bg-slate-900/50"
    >
      <div className="mx-auto max-w-3xl">

        {/* Summary */}
        <div className="py-8 text-center">
          <h2 className="text-xl font-bold text-slate-800 dark:text-slate-100 sm:text-2xl">
            Colleges for{" "}
            <span className="text-brand-600 dark:text-brand-400">{methodLabel}</span>
          </h2>
          <p className="mt-1.5 text-[13px] text-slate-500 dark:text-slate-400">
            {data.total} matches found
            {data.total > 200 && ` · showing first 200`}
            {" · "}
            <span className="text-amber-600 dark:text-amber-400 font-medium">
              {moderate.length} Moderate
            </span>
            {" · "}
            <span className="text-emerald-600 dark:text-emerald-400 font-medium">
              {safe.length} Safe
            </span>
            {" · "}
            <span className="text-rose-500 dark:text-rose-400 font-medium">
              {reach.length} Reach
            </span>
          </p>
        </div>

        {/* 1. Moderate — shown first (closest to user's input) */}
        {moderate.length > 0 && (
          <div className="mb-8">
            <GroupHeader
              icon={AlertTriangle}
              label="Moderate — Close to your score"
              count={moderate.length}
              color="text-amber-600 dark:text-amber-400"
            />
            <div className="flex flex-col gap-2.5">
              {moderate.map((r, i) => (
                <ResultCard
                  key={`${r.college_code}-${r.branch_code}-mod`}
                  result={r}
                  index={i}
                  method={data.method}
                />
              ))}
            </div>
          </div>
        )}

        {/* 2. Safe — comfortable margin */}
        {safe.length > 0 && (
          <div className="mb-8">
            <GroupHeader
              icon={CheckCircle2}
              label="Safe — Comfortable margin"
              count={safe.length}
              color="text-emerald-600 dark:text-emerald-400"
            />
            <div className="flex flex-col gap-2.5">
              {safe.map((r, i) => (
                <ResultCard
                  key={`${r.college_code}-${r.branch_code}-safe`}
                  result={r}
                  index={i}
                  method={data.method}
                />
              ))}
            </div>
          </div>
        )}

        {/* 3. Reach — aspirational */}
        {reach.length > 0 && (
          <div className="mb-8">
            <GroupHeader
              icon={Flame}
              label="Reach — Aspirational"
              count={reach.length}
              color="text-rose-500 dark:text-rose-400"
            />
            <div className="flex flex-col gap-2.5">
              {reach.map((r, i) => (
                <ResultCard
                  key={`${r.college_code}-${r.branch_code}-reach`}
                  result={r}
                  index={i}
                  method={data.method}
                />
              ))}
            </div>
          </div>
        )}

        {data.total > 200 && (
          <p className="text-center text-[12px] text-slate-400 dark:text-slate-500 pb-4">
            Add a Branch filter to narrow results and see more specific colleges.
          </p>
        )}

      </div>
    </section>
  );
}
