import { useState, useEffect } from "react";
import { X, GraduationCap, Database, Shield, BookOpen, ExternalLink, CheckCircle, ChevronRight, BarChart3, Layers, Cpu, Info } from "lucide-react";

const GITHUB_URL = "https://github.com/omsn1528/CollegePredictorAI";

function GitHubIcon({ size = 16 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
      <path d="M12 2C6.477 2 2 6.484 2 12.021c0 4.428 2.865 8.185 6.839 9.504.5.092.682-.217.682-.482 0-.237-.009-.868-.013-1.703-2.782.605-3.369-1.342-3.369-1.342-.454-1.154-1.11-1.462-1.11-1.462-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.339-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.026 2.747-1.026.546 1.378.202 2.397.1 2.65.64.7 1.028 1.595 1.028 2.688 0 3.848-2.338 4.695-4.566 4.943.359.309.678.919.678 1.852 0 1.336-.012 2.415-.012 2.743 0 .267.18.578.688.48C19.138 20.203 22 16.447 22 12.021 22 6.484 17.523 2 12 2z" />
    </svg>
  );
}

/* ─── Modal base ─────────────────────────────────────────────────────────── */
function Modal({ open, onClose, title, children, maxWidth = "max-w-2xl" }) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="modal-title"
    >
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
        aria-hidden="true"
      />
      {/* Panel */}
      <div className={`
        relative w-full ${maxWidth} max-h-[92dvh] overflow-y-auto rounded-t-2xl sm:rounded-2xl
        bg-white dark:bg-slate-900
        shadow-2xl shadow-black/30
        border border-slate-200 dark:border-slate-700
        animate-[slideUp_0.22s_ease-out]
      `}>
        {/* Header */}
        <div className="sticky top-0 z-10 flex items-center justify-between px-6 py-4
                        border-b border-slate-200 dark:border-slate-700
                        bg-white/95 dark:bg-slate-900/95 backdrop-blur-sm rounded-t-2xl sm:rounded-t-2xl">
          <h2 id="modal-title" className="text-lg font-bold text-slate-800 dark:text-slate-100">
            {title}
          </h2>
          <button
            onClick={onClose}
            aria-label="Close dialog"
            className="flex h-8 w-8 items-center justify-center rounded-lg
                       text-slate-400 hover:text-slate-700 dark:hover:text-slate-200
                       hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          >
            <X size={18} />
          </button>
        </div>
        <div className="px-6 py-5">{children}</div>
      </div>
    </div>
  );
}

/* ─── About Modal ────────────────────────────────────────────────────────── */
function AboutModal({ open, onClose }) {
  const features = [
    "Official CAP Round I & II cutoff-based predictions",
    "Safe / Moderate / Reach analysis per college-branch",
    "All reservation categories — SEBC, OBC, SC, ST, NT, VJ, EWS",
    "Defence, PWD (+ PWDR fallback) & Orphan special quota support",
    "Branch grouping — CS, AI/DS, Mechanical, ENTC and more",
    "Merit Rank & Percentile input support",
    "Region, college type & autonomy filters",
    "Mobile-friendly responsive interface",
    "Dark mode support",
  ];

  const steps = [
    "Enter your Merit Rank or Percentile",
    "Select your Category & Special Quota",
    "Choose preferred Branch group(s)",
    "Select Region and College Type",
    "Click Predict — results in seconds",
  ];

  return (
    <Modal open={open} onClose={onClose} title="About CollegePredictorAI" maxWidth="max-w-2xl">
      {/* Hero */}
      <div className="flex items-center gap-4 mb-6 p-4 rounded-xl
                      bg-gradient-to-r from-brand-50 to-violet-50
                      dark:from-brand-950 dark:to-violet-950
                      border border-brand-100 dark:border-brand-900">
        <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl
                         bg-gradient-to-br from-brand-500 to-violet-600 text-white shadow-lg">
          <GraduationCap size={26} strokeWidth={2} />
        </span>
        <div>
          <h3 className="text-lg font-bold text-slate-800 dark:text-slate-100">CollegePredictorAI</h3>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            AI-powered MHT CET Engineering College Predictor
          </p>
          <span className="inline-flex items-center gap-1 mt-1 px-2 py-0.5 rounded-full
                           text-[11px] font-semibold bg-brand-100 dark:bg-brand-900
                           text-brand-700 dark:text-brand-300">
            Version 2.0 · 2025–26 Dataset
          </span>
        </div>
      </div>

      <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed mb-6">
        CollegePredictorAI helps MHT CET students estimate their college admission chances using
        official Maharashtra State CET Cell CAP cutoff data. Every prediction is grounded in
        verified historical data — not guesses.
      </p>

      {/* Features */}
      <h4 className="text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
        <Cpu size={15} className="text-brand-500" /> Features
      </h4>
      <ul className="grid grid-cols-1 sm:grid-cols-2 gap-2 mb-6">
        {features.map((f) => (
          <li key={f} className="flex items-start gap-2 text-sm text-slate-600 dark:text-slate-400">
            <CheckCircle size={14} className="mt-0.5 shrink-0 text-emerald-500" />
            {f}
          </li>
        ))}
      </ul>

      {/* How it works */}
      <h4 className="text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
        <BarChart3 size={15} className="text-brand-500" /> How It Works
      </h4>
      <ol className="flex flex-col gap-2 mb-6">
        {steps.map((s, i) => (
          <li key={s} className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-400">
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full
                             bg-brand-100 dark:bg-brand-900 text-brand-700 dark:text-brand-300
                             text-xs font-bold">{i + 1}</span>
            {s}
            {i < steps.length - 1 && (
              <ChevronRight size={13} className="ml-auto text-slate-300 dark:text-slate-600" />
            )}
          </li>
        ))}
      </ol>

      {/* Developer */}
      <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 mb-4">
        <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1">ABOUT THE DEVELOPER</p>
        <p className="text-sm font-semibold text-slate-800 dark:text-slate-100">OM SN</p>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          Built with ❤️ to help MHT CET students make better admission decisions.
        </p>
        <a
          href={GITHUB_URL}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 mt-3 text-xs font-medium text-brand-600 dark:text-brand-400 hover:underline"
        >
          <GitHubIcon size={13} /> View on GitHub <ExternalLink size={11} />
        </a>
      </div>
    </Modal>
  );
}

/* ─── Disclaimer Modal ───────────────────────────────────────────────────── */
function DisclaimerModal({ open, onClose }) {
  const points = [
    {
      icon: Shield,
      title: "Independent Educational Tool",
      body: "This tool is not affiliated with the Maharashtra State CET Cell, DTE Maharashtra, or any government authority. It is an independent project built to assist students.",
    },
    {
      icon: Database,
      title: "Historical Data Only",
      body: "All predictions are based on historical official CAP cutoff data. Actual 2026-27 allotments depend on seat availability, candidate preferences, reservation policies, and yearly CAP rules which may change.",
    },
    {
      icon: BarChart3,
      title: "Dynamic Cutoffs",
      body: "Cutoffs change every year based on exam difficulty, total applicants, category-wise demand, and seat matrix revisions. A 'Safe' prediction is an estimate, not a guarantee.",
    },
    {
      icon: CheckCircle,
      title: "Verify Officially",
      body: "Always cross-check with official CET Cell publications at cetcell.mahacet.org before submitting your CAP Option Form. Verify institute codes, branch names, and seat availability.",
    },
    {
      icon: Info,
      title: "No Liability",
      body: "The developers are not responsible for any admission decisions made solely on the basis of these predictions. Use this tool as a starting point for research, not as a final answer.",
    },
  ];

  return (
    <Modal open={open} onClose={onClose} title="Disclaimer" maxWidth="max-w-xl">
      <p className="text-sm text-slate-500 dark:text-slate-400 mb-5">
        Please read the following carefully before using CollegePredictorAI.
      </p>
      <div className="flex flex-col gap-4">
        {points.map(({ icon: Icon, title, body }) => (
          <div key={title} className="flex gap-3">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg
                             bg-amber-50 dark:bg-amber-950 border border-amber-200 dark:border-amber-800">
              <Icon size={15} className="text-amber-600 dark:text-amber-400" />
            </span>
            <div>
              <p className="text-sm font-semibold text-slate-700 dark:text-slate-200">{title}</p>
              <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed mt-0.5">{body}</p>
            </div>
          </div>
        ))}
      </div>
      <div className="mt-6 p-3 rounded-lg bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-center">
        <p className="text-xs text-slate-400 dark:text-slate-500">
          By using CollegePredictorAI you acknowledge that you have read and understood this disclaimer.
        </p>
      </div>
    </Modal>
  );
}

/* ─── Data Sources Modal ─────────────────────────────────────────────────── */
function DataSourcesModal({ open, onClose }) {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    if (!open || stats) return;
    // Fetch stats from backend
    const base = import.meta.env.VITE_API_URL || "http://localhost:8000";
    fetch(`${base}/`)
      .then((r) => r.json())
      .then((d) => setStats(d))
      .catch(() => {});
  }, [open, stats]);

  const datasets = [
    {
      label: "CAP Round I (2025–26)",
      tag: "Current",
      tagColor: "bg-emerald-100 dark:bg-emerald-900 text-emerald-700 dark:text-emerald-300",
      description: "Latest dataset. Used as the default for all predictions.",
      verified: true,
    },
    {
      label: "CAP Round I (2024–25)",
      tag: "Historical",
      tagColor: "bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300",
      description: "Previous year Round I data for trend comparison.",
      verified: true,
    },
    {
      label: "CAP Round II (2024–25)",
      tag: "Historical",
      tagColor: "bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300",
      description: "Round II data for colleges with multiple allocation rounds.",
      verified: true,
    },
  ];

  const pdfLinks = [
    { label: "2025–26 CAP Round I Cutoff PDF", href: "https://cetcell.mahacet.org/" },
    { label: "2024–25 CAP Round I Cutoff PDF", href: "https://cetcell.mahacet.org/" },
    { label: "2024–25 CAP Round II Cutoff PDF", href: "https://cetcell.mahacet.org/" },
    { label: "Official Seat Matrix 2025–26", href: "https://cetcell.mahacet.org/" },
  ];

  return (
    <Modal open={open} onClose={onClose} title="Data Sources" maxWidth="max-w-xl">
      {/* Live stats */}
      {stats && (
        <div className="grid grid-cols-3 gap-3 mb-6">
          {[
            { label: "Cutoff Records", value: stats.records?.toLocaleString() ?? "—" },
            { label: "Dataset Version", value: "v" + (stats.version ?? "4.0") },
            { label: "Last Updated", value: "Jul 2026" },
          ].map(({ label, value }) => (
            <div key={label} className="text-center p-3 rounded-xl
                                        bg-slate-50 dark:bg-slate-800
                                        border border-slate-200 dark:border-slate-700">
              <p className="text-lg font-bold text-brand-600 dark:text-brand-400">{value}</p>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{label}</p>
            </div>
          ))}
        </div>
      )}

      {/* Datasets */}
      <h4 className="text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
        <Layers size={14} className="text-brand-500" /> Included Datasets
      </h4>
      <div className="flex flex-col gap-3 mb-6">
        {datasets.map(({ label, tag, tagColor, description, verified }) => (
          <div key={label} className="flex items-start gap-3 p-3 rounded-xl
                                      bg-white dark:bg-slate-800/60
                                      border border-slate-200 dark:border-slate-700">
            <CheckCircle size={16} className={`mt-0.5 shrink-0 ${verified ? "text-emerald-500" : "text-slate-300"}`} />
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-sm font-semibold text-slate-700 dark:text-slate-200">{label}</span>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${tagColor}`}>{tag}</span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{description}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Official PDF links */}
      <h4 className="text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
        <BookOpen size={14} className="text-brand-500" /> Official CAP PDFs
      </h4>
      <div className="flex flex-col gap-2 mb-4">
        {pdfLinks.map(({ label, href }) => (
          <a
            key={label}
            href={href}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center justify-between p-2.5 rounded-lg text-sm
                       text-slate-600 dark:text-slate-400
                       bg-slate-50 dark:bg-slate-800
                       border border-slate-200 dark:border-slate-700
                       hover:border-brand-300 dark:hover:border-brand-700
                       hover:text-brand-600 dark:hover:text-brand-400
                       transition-colors group"
          >
            <span>{label}</span>
            <ExternalLink size={13} className="shrink-0 opacity-40 group-hover:opacity-100 transition-opacity" />
          </a>
        ))}
      </div>

      <p className="text-xs text-slate-400 dark:text-slate-500 text-center">
        All datasets are sourced from officially published Maharashtra State CET Cell CAP cutoff PDFs
        and validated before ingestion.
      </p>
    </Modal>
  );
}

/* ─── Footer (main export) ───────────────────────────────────────────────── */
export default function Footer() {
  const [modal, setModal] = useState(null); // "about" | "disclaimer" | "data"

  const open  = (id) => setModal(id);
  const close = ()   => setModal(null);

  const links = [
    { id: "about",      label: "About",        icon: GraduationCap },
    { id: "disclaimer", label: "Disclaimer",   icon: Shield },
    { id: "data",       label: "Data Sources", icon: Database },
  ];

  return (
    <>
      <footer className="mt-auto border-t border-slate-200 dark:border-slate-700/60
                         bg-white dark:bg-slate-900">
        {/* Main footer bar */}
        <div className="mx-auto max-w-6xl px-5 py-8 sm:px-8">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">

            {/* Brand */}
            <div className="flex items-center gap-3">
              <span className="flex h-9 w-9 items-center justify-center rounded-xl
                               bg-gradient-to-br from-brand-500 to-violet-600 text-white">
                <GraduationCap size={17} strokeWidth={2.2} />
              </span>
              <div className="leading-tight">
                <p className="text-sm font-bold text-slate-800 dark:text-slate-100">CollegePredictorAI</p>
                <p className="text-xs text-slate-500 dark:text-slate-400">AI-powered MHT CET College Predictor</p>
              </div>
            </div>

            {/* Nav links */}
            <nav aria-label="Footer navigation" className="flex flex-wrap items-center gap-1">
              {links.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  onClick={() => open(id)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm
                             text-slate-500 dark:text-slate-400
                             hover:text-slate-800 dark:hover:text-slate-100
                             hover:bg-slate-100 dark:hover:bg-slate-800
                             transition-colors"
                >
                  <Icon size={13} />
                  {label}
                </button>
              ))}
              <a
                href={GITHUB_URL}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm
                           text-slate-500 dark:text-slate-400
                           hover:text-slate-800 dark:hover:text-slate-100
                           hover:bg-slate-100 dark:hover:bg-slate-800
                           transition-colors"
              >
                <GitHubIcon size={13} />
                GitHub
              </a>
            </nav>
          </div>

          {/* Divider */}
          <div className="my-5 h-px bg-slate-200 dark:bg-slate-700/60" />

          {/* Bottom row */}
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
            {/* Dataset badge */}
            <div className="flex items-center gap-2">
              <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold
                               bg-emerald-50 dark:bg-emerald-950
                               border border-emerald-200 dark:border-emerald-800
                               text-emerald-700 dark:text-emerald-300">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
                CAP Round I 2026–27
              </span>
              <span className="text-xs text-slate-400 dark:text-slate-500">· Updated August 2026</span>
            </div>

            {/* Copyright */}
            <p className="text-xs text-slate-400 dark:text-slate-500">
              © 2026 OM SN ·{" "}
              <span className="text-slate-300 dark:text-slate-600">Not affiliated with DTE Maharashtra</span>
            </p>
          </div>

          {/* Inline micro-disclaimer */}
          <p className="mt-4 text-[11px] text-slate-400 dark:text-slate-600 leading-relaxed text-center">
            ⚠️ Predictions are estimates based on official CAP cutoff data and should be used for guidance only.
            Final admission depends on the official CAP allotment process. Always verify on{" "}
            <a
              href="https://cetcell.mahacet.org/"
              target="_blank"
              rel="noopener noreferrer"
              className="underline hover:text-brand-500 transition-colors"
            >
              cetcell.mahacet.org
            </a>.
          </p>
        </div>
      </footer>

      {/* Modals */}
      <AboutModal       open={modal === "about"}      onClose={close} />
      <DisclaimerModal  open={modal === "disclaimer"} onClose={close} />
      <DataSourcesModal open={modal === "data"}       onClose={close} />

      {/* Slide-up keyframe */}
      <style>{`
        @keyframes slideUp {
          from { opacity: 0; transform: translateY(24px); }
          to   { opacity: 1; transform: translateY(0);    }
        }
      `}</style>
    </>
  );
}
