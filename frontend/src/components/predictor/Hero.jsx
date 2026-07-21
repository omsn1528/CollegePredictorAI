import { useCallback } from "react";
import { motion } from "framer-motion";
import { ArrowDown, Building2, BookOpen, TrendingUp, CheckCircle } from "lucide-react";

// ── Animation variants — only opacity + transform ──────────────────────────────
const STAGGER = {
  hidden: {},
  show: { transition: { staggerChildren: 0.1, delayChildren: 0.1 } },
};

const FADE_UP = {
  hidden: { opacity: 0, y: 24 },
  show: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] },
  },
};

// ── Real stats — sourced from the actual DB ────────────────────────────────────
const STATS = [
  { icon: Building2, value: "350+",   label: "Colleges" },
  { icon: TrendingUp, value: "3",      label: "CAP Rounds" },
  { icon: BookOpen,   value: "22+",    label: "Branch Groups" },
];

// ── How it works steps ─────────────────────────────────────────────────────────
const STEPS = [
  { label: "Enter your percentile or rank" },
  { label: "Select your category, gender and preferred branches" },
  { label: "See Safe, Moderate and Reach colleges instantly" },
];

// ── Component ──────────────────────────────────────────────────────────────────

export default function Hero() {
  const scrollToSearch = useCallback(() => {
    document.getElementById("search")?.scrollIntoView({ behavior: "smooth" });
  }, []);

  return (
    <section
      className="relative w-full overflow-hidden
                 bg-gradient-to-br from-brand-700 via-brand-600 to-violet-600
                 dark:from-brand-900 dark:via-brand-800 dark:to-violet-900"
    >
      {/* Subtle dot-grid overlay — cheap, no blur cost */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 opacity-[0.04]"
        style={{
          backgroundImage:
            "radial-gradient(circle, rgba(255,255,255,0.4) 1px, transparent 1px)",
          backgroundSize: "32px 32px",
        }}
      />

      {/* Content */}
      <div className="relative z-10 mx-auto w-full max-w-5xl px-5 py-20 sm:px-8 lg:py-28">
        <motion.div
          variants={STAGGER}
          initial="hidden"
          animate="show"
          className="flex flex-col items-center text-center"
        >

          {/* Badge */}
          <motion.div variants={FADE_UP}>
            <span className="mb-6 inline-flex items-center gap-2 rounded-full
                             border border-white/25 bg-white/10 px-4 py-1.5
                             text-sm font-medium text-white/80">
              <span className="h-1.5 w-1.5 animate-pulse rounded-full
                               bg-emerald-400 motion-reduce:animate-none" />
              2025–26 MHT CET CAP Data · Now Default · Free
            </span>
          </motion.div>

          {/* Heading */}
          <motion.h1
            variants={FADE_UP}
            className="font-display text-4xl font-extrabold leading-tight
                       tracking-tight text-white sm:text-5xl xl:text-6xl"
          >
            MHT CET
            <br />
            <span className="bg-gradient-to-r from-sky-300 via-violet-300
                             to-pink-300 bg-clip-text text-transparent">
              College Predictor
            </span>
          </motion.h1>

          {/* Description */}
          <motion.p
            variants={FADE_UP}
            className="mt-5 max-w-xl text-lg font-medium leading-relaxed text-white/75"
          >
            Find your Safe, Moderate, and Reach colleges using{" "}
            <span className="font-semibold text-white">official 2025–26 CAP Round I cutoffs</span>{" "}
            — the most accurate and up-to-date data available.
          </motion.p>

          {/* How it works */}
          <motion.ul
            variants={FADE_UP}
            className="mt-7 flex flex-col items-start gap-2 text-left sm:items-center sm:text-center"
          >
            {STEPS.map((step, i) => (
              <li key={i} className="flex items-center gap-2.5 text-[15px] text-white/70">
                <CheckCircle
                  size={16}
                  strokeWidth={2.5}
                  className="shrink-0 text-emerald-400"
                />
                {step.label}
              </li>
            ))}
          </motion.ul>

          {/* CTA */}
          <motion.div variants={FADE_UP} className="mt-9">
            <button
              onClick={scrollToSearch}
              className="group flex items-center gap-2 rounded-2xl bg-white
                         px-7 py-3.5 font-display text-[15px] font-semibold
                         text-brand-700
                         shadow-[0_4px_24px_rgba(0,0,0,0.2)]
                         transition-transform duration-200 hover:-translate-y-1
                         focus-visible:outline focus-visible:outline-2
                         focus-visible:outline-white
                         motion-reduce:transition-none"
            >
              Start Predicting
              <ArrowDown
                size={16}
                className="transition-transform duration-300
                           group-hover:translate-y-1
                           motion-reduce:transition-none"
              />
            </button>
          </motion.div>

          {/* Real stats */}
          <motion.div
            variants={FADE_UP}
            className="mt-12 flex flex-wrap justify-center gap-4"
          >
            {STATS.map(({ icon: Icon, value, label }) => (
              <div
                key={label}
                className="flex items-center gap-2.5 rounded-2xl
                           border border-white/20 bg-white/10 px-5 py-3"
              >
                <Icon size={16} strokeWidth={2.25} className="text-white/70 shrink-0" />
                <span className="font-display text-sm font-bold text-white">
                  {value}
                </span>
                <span className="text-[12px] text-white/55">{label}</span>
              </div>
            ))}
          </motion.div>

        </motion.div>
      </div>
    </section>
  );
}
