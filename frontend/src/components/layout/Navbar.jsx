import { GraduationCap, Moon, Sun } from "lucide-react";
import { useTheme } from "../../context/ThemeContext.jsx";

const GITHUB_URL = "https://github.com/omsn1528/CollegePredictorAI";

function GitHubIcon({ size = 17 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="currentColor"
      aria-hidden="true"
    >
      <path d="M12 2C6.477 2 2 6.484 2 12.021c0 4.428 2.865 8.185 6.839 9.504.5.092.682-.217.682-.482 0-.237-.009-.868-.013-1.703-2.782.605-3.369-1.342-3.369-1.342-.454-1.154-1.11-1.462-1.11-1.462-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.339-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.026 2.747-1.026.546 1.378.202 2.397.1 2.65.64.7 1.028 1.595 1.028 2.688 0 3.848-2.338 4.695-4.566 4.943.359.309.678.919.678 1.852 0 1.336-.012 2.415-.012 2.743 0 .267.18.578.688.48C19.138 20.203 22 16.447 22 12.021 22 6.484 17.523 2 12 2z" />
    </svg>
  );
}

export default function Navbar() {
  const { theme, toggleTheme } = useTheme();
  const isDark = theme === "dark";

  return (
    <header className="sticky top-0 z-50 w-full">
      <nav
        className="
          mx-auto flex max-w-full items-center justify-between px-5 py-3 sm:px-8
          border-b
          bg-white/95 border-slate-200
          dark:bg-slate-900/95 dark:border-slate-700/60
          backdrop-blur-sm
        "
        aria-label="Primary Navigation"
      >
        {/* ── Logo ── */}
        <a
          href="/"
          className="flex items-center gap-3"
          aria-label="MHT CET College Predictor — home"
        >
          <span
            className="flex h-9 w-9 items-center justify-center rounded-xl
                       bg-gradient-to-br from-brand-500 to-violet-600 text-white"
          >
            <GraduationCap size={18} strokeWidth={2.2} />
          </span>

          <span className="hidden flex-col leading-tight sm:flex">
            <span className="font-display text-sm font-bold tracking-tight
                             text-slate-800 dark:text-slate-100">
              MHT CET
            </span>
            <span className="text-[11px] text-slate-500 dark:text-slate-400">
              College Predictor
            </span>
          </span>

          <span className="font-display text-sm font-bold text-slate-800
                           dark:text-slate-100 sm:hidden">
            Predictor
          </span>
        </a>

        {/* ── Actions ── */}
        <div className="flex items-center gap-2">
          <a
            href={GITHUB_URL}
            target="_blank"
            rel="noopener noreferrer"
            aria-label="View source on GitHub"
            className="
              flex items-center gap-1.5 rounded-lg px-3 py-2
              text-[13px] font-medium
              text-slate-600 dark:text-slate-300
              border border-slate-200 dark:border-slate-700
              bg-white dark:bg-slate-800
              hover:-translate-y-0.5 transition-transform duration-150
              motion-reduce:transition-none
            "
          >
            <GitHubIcon size={15} />
            <span className="hidden sm:inline">GitHub</span>
          </a>

          <button
            type="button"
            onClick={toggleTheme}
            aria-label={isDark ? "Switch to light mode" : "Switch to dark mode"}
            aria-pressed={isDark}
            className="
              flex h-9 w-9 items-center justify-center rounded-lg
              border border-slate-200 dark:border-slate-700
              bg-white dark:bg-slate-800
              text-slate-600 dark:text-slate-300
              hover:-translate-y-0.5 transition-transform duration-150
              motion-reduce:transition-none
            "
          >
            {isDark
              ? <Sun size={16} strokeWidth={2.2} />
              : <Moon size={16} strokeWidth={2.2} />
            }
          </button>
        </div>
      </nav>
    </header>
  );
}