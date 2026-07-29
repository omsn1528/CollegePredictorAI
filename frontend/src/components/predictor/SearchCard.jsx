import { motion } from "framer-motion";
import { Sparkles, AlertTriangle } from "lucide-react";
import SearchForm from "./SearchForm.jsx";

const FADE_UP_HEADER = {
  hidden: { opacity: 0, y: 32 },
  show: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] },
  },
};

const FADE_UP_CARD = {
  hidden: { opacity: 0, y: 32 },
  show: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1], delay: 0.15 },
  },
};

/**
 * SearchCard
 *
 * Props
 * -----
 * onSubmit(payload) – called with the validated form payload when the user
 *                     clicks "Predict Colleges".  Lifted to Home so that the
 *                     results section can live as a sibling, not a child.
 */
export default function SearchCard({ onSubmit }) {
  return (
    <section
      id="search"
      className="relative w-full bg-app-gradient px-5 py-20 dark:bg-app-gradient-dark sm:px-8 lg:py-28"
    >
      <div className="mx-auto max-w-3xl">
        <motion.div
          initial="hidden"
          whileInView="show"
          viewport={{ once: true, amount: 0.3 }}
          variants={FADE_UP_HEADER}
          className="mb-10 text-center"
        >
          <span
            className="mb-4 inline-flex items-center gap-2 rounded-full border
                       border-brand-200 bg-brand-50 px-4 py-1.5 text-sm font-medium
                       text-brand-600 dark:border-white/10 dark:bg-white/5
                       dark:text-brand-300"
          >
            <Sparkles size={14} strokeWidth={2.25} />
            Step 1 of 1 · Takes 10 seconds
          </span>
          <h2 className="font-display text-3xl font-bold tracking-tight text-slate-800 dark:text-white sm:text-4xl">
            Enter your{" "}
            <span className="bg-gradient-to-r from-brand-500 to-violet-500 bg-clip-text text-transparent">
              CET details
            </span>
          </h2>
          <p className="mx-auto mt-3 max-w-md text-[15px] leading-relaxed text-slate-500 dark:text-slate-400">
            We&apos;ll match you against 30,832 previous CAP cutoff records to
            find your Safe, Moderate and Reach colleges.
          </p>
        </motion.div>

        <motion.div
          initial="hidden"
          whileInView="show"
          viewport={{ once: true, amount: 0.2 }}
          variants={FADE_UP_CARD}
          className="glass rounded-glass p-6 sm:p-10"
        >
          <SearchForm onSubmit={onSubmit} />

          {/* Inline micro-disclaimer below the predict button */}
          <div className="mt-5 flex items-start gap-2 rounded-lg px-3 py-2.5
                          bg-amber-50 dark:bg-amber-950/40
                          border border-amber-200 dark:border-amber-800/60">
            <AlertTriangle size={13} className="mt-0.5 shrink-0 text-amber-500" />
            <p className="text-[11.5px] leading-relaxed text-amber-700 dark:text-amber-400">
              <strong>Estimated Prediction:</strong> Results are generated from official CAP cutoff
              data and should be used for guidance only. Final CAP allotment may differ.{" "}
              <a
                href="https://cetcell.mahacet.org/"
                target="_blank"
                rel="noopener noreferrer"
                className="underline hover:text-amber-900 dark:hover:text-amber-200 transition-colors"
              >
                Verify on cetcell.mahacet.org
              </a>
              .
            </p>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
