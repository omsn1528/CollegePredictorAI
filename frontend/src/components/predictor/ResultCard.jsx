import { motion } from "framer-motion";
import { TrendingUp, TrendingDown } from "lucide-react";

// ── Chance config ──────────────────────────────────────────────────────────────

const CHANCE = {
  Safe: {
    badge: "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200 dark:bg-emerald-400/10 dark:text-emerald-300 dark:ring-emerald-400/25",
    bar:   "bg-emerald-400",
    emoji: "🟢",
  },
  Moderate: {
    badge: "bg-amber-50 text-amber-700 ring-1 ring-amber-200 dark:bg-amber-400/10 dark:text-amber-300 dark:ring-amber-400/25",
    bar:   "bg-amber-400",
    emoji: "🟡",
  },
  Reach: {
    badge: "bg-rose-50 text-rose-600 ring-1 ring-rose-200 dark:bg-rose-400/10 dark:text-rose-400 dark:ring-rose-400/25",
    bar:   "bg-rose-400",
    emoji: "🔴",
  },
};

// ── Seat type short label ──────────────────────────────────────────────────────

function seatTypeShort(st) {
  if (!st) return "";
  if (st === "State Level")           return "State Level";
  if (st.startsWith("Home") && st.includes("Other Than Home University Candidates"))
                                      return "Home → Other";
  if (st.startsWith("Home"))          return "Home → Home";
  if (st.includes("Other Than Home University Candidates"))
                                      return "Other → Other";
  if (st.includes("Other Than"))      return "Other → Home";
  return st.slice(0, 18);
}

// ── Pill component ─────────────────────────────────────────────────────────────

function Pill({ children, accent = false }) {
  return (
    <span
      className={[
        "inline-flex items-center rounded-md px-2 py-0.5",
        "text-[10px] font-semibold leading-none",
        accent
          ? "bg-brand-50 text-brand-600 ring-1 ring-brand-200 dark:bg-brand-400/10 dark:text-brand-300 dark:ring-brand-400/20"
          : "bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400",
      ].join(" ")}
    >
      {children}
    </span>
  );
}

// ── Component ──────────────────────────────────────────────────────────────────

/**
 * ResultCard
 *
 * Displays one prediction result with full college info as a student would
 * need it during CAP counselling: code, type, autonomous status, branch,
 * cutoff, margin and seat-level details.
 *
 * Props
 * -----
 * result – from POST /predict results[] (includes college_type, autonomous)
 * index  – list index for stagger animation delay
 * method – "percentile" | "rank"
 */
export default function ResultCard({ result, index, method }) {
  const s = CHANCE[result.chance] ?? CHANCE.Safe;

  const isAbove   = result.margin >= 0;
  const absMargin = Math.abs(result.margin);

  const marginLabel =
    method === "percentile"
      ? `${isAbove ? "+" : "−"}${absMargin.toFixed(2)}%`
      : `${isAbove ? "+" : "−"}${Math.round(absMargin).toLocaleString()} ranks`;

  const cutoffDisplay =
    method === "percentile"
      ? `${result.cutoff_pct?.toFixed(2) ?? "—"}%`
      : `Rank ${result.cutoff_rank?.toLocaleString() ?? "—"}`;

  // Subtitle: "Code: 6006 • Government Autonomous • Pune"
  const collegeType  = result.college_type || "";
  const autonomous   = result.autonomous ? "Autonomous" : "Non-Autonomous";
  const subtitle     = [
    result.college_code ? `Code: ${result.college_code}` : null,
    collegeType ? `${collegeType} · ${autonomous}` : autonomous,
    result.district   || null,
  ].filter(Boolean).join("  •  ");

  // Stagger delay, capped so later cards don't wait forever
  const delay = Math.min(index * 0.03, 0.4);

  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.32, ease: [0.22, 1, 0.36, 1], delay }}
      className="rounded-2xl border border-slate-200 bg-white p-4
                 dark:border-slate-700/60 dark:bg-slate-800/60
                 hover:-translate-y-0.5 transition-transform duration-150
                 motion-reduce:transition-none"
    >
      {/* ── Row 1: College name + chance badge ── */}
      <div className="flex items-start justify-between gap-3 mb-1">
        <p className="text-[13px] font-bold leading-snug
                      text-slate-800 dark:text-slate-100 flex-1 min-w-0">
          {result.college_name}
        </p>
        <span className={`shrink-0 rounded-full px-2.5 py-1
                          text-[11px] font-bold leading-none ${s.badge}`}>
          {s.emoji} {result.chance}
        </span>
      </div>

      {/* ── Row 2: Code • Type • Autonomous ── */}
      {subtitle && (
        <p className="mb-2 text-[11px] font-medium text-slate-400 dark:text-slate-500">
          {subtitle}
        </p>
      )}

      {/* ── Row 3: Branch name ── */}
      <p className="mb-3 text-[12px] font-semibold text-slate-600 dark:text-slate-300">
        {result.branch_name}
      </p>

      {/* ── Confidence bar ── */}
      <div className="mb-3 h-1 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-700">
        <motion.div
          className={`h-full rounded-full ${s.bar}`}
          style={{ transformOrigin: "left" }}
          initial={{ scaleX: 0 }}
          animate={{ scaleX: 1 }}
          transition={{ duration: 0.55, ease: "easeOut", delay: delay + 0.1 }}
        />
      </div>

      {/* ── Row 4: Cutoff + margin ── */}
      <div className="flex items-center justify-between mb-3">
        <span className="text-[12px] text-slate-500 dark:text-slate-400">
          Cutoff&nbsp;
          <span className="font-bold text-slate-700 dark:text-slate-200">
            {cutoffDisplay}
          </span>
        </span>

        <div className={`flex items-center gap-1 text-[12px] font-bold
          ${isAbove
            ? "text-emerald-600 dark:text-emerald-400"
            : "text-rose-500 dark:text-rose-400"
          }`}
        >
          {isAbove
            ? <TrendingUp size={13} strokeWidth={2.5} />
            : <TrendingDown size={13} strokeWidth={2.5} />
          }
          {marginLabel}
        </div>
      </div>

      {/* ── Row 5: Metadata pills ── */}
      <div className="flex flex-wrap gap-1.5">
        {/* College code — most important for CAP counselling */}
        {result.college_code && (
          <Pill accent>{result.college_code}</Pill>
        )}

        <Pill>Round {result.stage}</Pill>
        <Pill>{result.category}</Pill>
        <Pill>{seatTypeShort(result.seat_type)}</Pill>

        {/* College type short form */}
        {collegeType && (
          <Pill>
            {collegeType === "Government"             ? "Govt."         :
             collegeType === "Government Autonomous"  ? "Govt."         :
             collegeType === "Government Aided"       ? "Govt.-Aided"   :
             collegeType === "Government Aided Autonomous" ? "Govt.-Aided" :
             collegeType === "Private"                ? "Private"       :
             collegeType === "Private Autonomous"     ? "Private"       :
             collegeType === "University Department"  ? "Univ. Dept."   :
             collegeType === "University Managed"     ? "Univ. Managed" :
             collegeType === "Deemed University"      ? "Deemed"        :
             collegeType}
          </Pill>
        )}

        {/* Autonomous status */}
        <Pill>{result.autonomous ? "Autonomous" : "Non-Autonomous"}</Pill>

        {/* Region — geographic grouping */}
        {result.region && result.region !== "Any" && (
          <Pill>{result.region.replace(" Region", "")}</Pill>
        )}
      </div>
    </motion.div>
  );
}
