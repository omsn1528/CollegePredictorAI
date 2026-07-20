/**
 * BranchMultiSelect
 *
 * Multi-select branch group picker with:
 *  - Search bar
 *  - Checkbox list
 *  - Clear + Done buttons
 *  - Chips display showing selected groups
 *  - Desktop: inline popover panel
 *  - Mobile: bottom-sheet drawer
 */

import { useState, useRef, useEffect, useCallback } from "react";
import { BookOpen, ChevronDown, Search, X, Check } from "lucide-react";

// ── Helpers ───────────────────────────────────────────────────────────────────

function useClickOutside(ref, handler) {
  useEffect(() => {
    function listener(e) {
      if (ref.current && !ref.current.contains(e.target)) handler();
    }
    document.addEventListener("mousedown", listener);
    document.addEventListener("touchstart", listener);
    return () => {
      document.removeEventListener("mousedown", listener);
      document.removeEventListener("touchstart", listener);
    };
  }, [ref, handler]);
}

// ── Component ─────────────────────────────────────────────────────────────────

/**
 * @param {object}   props
 * @param {Array}    props.groups          — [{value, label}] from /filters branch_groups
 * @param {string[]} props.selected        — array of selected group values
 * @param {Function} props.onChange        — (newSelected: string[]) => void
 */
export default function BranchMultiSelect({ groups = [], selected = [], onChange }) {
  const [open,   setOpen]   = useState(false);
  const [search, setSearch] = useState("");
  const containerRef = useRef(null);

  const close = useCallback(() => {
    setOpen(false);
    setSearch("");
  }, []);

  useClickOutside(containerRef, close);

  // Filter groups by search query
  const filtered = search.trim()
    ? groups.filter((g) =>
        g.label.toLowerCase().includes(search.trim().toLowerCase())
      )
    : groups;

  function toggle(value) {
    if (selected.includes(value)) {
      onChange(selected.filter((v) => v !== value));
    } else {
      onChange([...selected, value]);
    }
  }

  function clearAll() {
    onChange([]);
  }

  const selectedCount = selected.length;
  const label =
    selectedCount === 0
      ? "All Branches"
      : selectedCount === 1
      ? selected[0]
      : `${selectedCount} branches selected`;

  return (
    <div className="flex flex-col gap-1.5" ref={containerRef}>
      {/* Label */}
      <span className="text-[13px] font-medium text-slate-600 dark:text-slate-300">
        Preferred Branch
      </span>

      {/* Trigger button */}
      <button
        type="button"
        id="branch-select-trigger"
        onClick={() => setOpen((o) => !o)}
        aria-haspopup="listbox"
        aria-expanded={open}
        className={[
          "flex w-full items-center justify-between gap-2 rounded-xl border",
          "bg-white dark:bg-slate-800 px-4 py-3 text-left",
          "text-[14px] font-medium transition-transform duration-150",
          "focus-visible:outline-none focus-visible:-translate-y-0.5",
          "motion-reduce:transition-none",
          open
            ? "border-brand-400 dark:border-brand-400"
            : "border-slate-200 dark:border-slate-600",
        ].join(" ")}
      >
        <span className="flex items-center gap-2 min-w-0">
          <BookOpen
            size={15}
            strokeWidth={2.2}
            className="shrink-0 text-slate-400 dark:text-slate-500"
          />
          <span
            className={[
              "truncate",
              selectedCount === 0
                ? "text-slate-400 dark:text-slate-500"
                : "text-slate-800 dark:text-slate-100",
            ].join(" ")}
          >
            {label}
          </span>
        </span>
        <ChevronDown
          size={15}
          className={[
            "shrink-0 text-slate-400 transition-transform duration-200",
            open ? "rotate-180" : "",
          ].join(" ")}
        />
      </button>

      {/* Chips row — shown when something is selected */}
      {selectedCount > 0 && (
        <div className="flex flex-wrap gap-1.5 pt-0.5">
          {selected.map((v) => (
            <span
              key={v}
              className="inline-flex items-center gap-1 rounded-full
                         bg-brand-100 dark:bg-brand-900/40
                         px-2.5 py-0.5
                         text-[11px] font-semibold
                         text-brand-700 dark:text-brand-300"
            >
              {v}
              <button
                type="button"
                onClick={() => toggle(v)}
                aria-label={`Remove ${v}`}
                className="ml-0.5 rounded-full hover:bg-brand-200
                           dark:hover:bg-brand-800 p-0.5 transition-colors"
              >
                <X size={10} strokeWidth={2.5} />
              </button>
            </span>
          ))}
          <button
            type="button"
            onClick={clearAll}
            className="text-[11px] font-semibold text-rose-500
                       dark:text-rose-400 hover:underline px-1"
          >
            Clear all
          </button>
        </div>
      )}

      {/* Dropdown panel — absolutely positioned on desktop, fixed bottom-sheet on mobile */}
      {open && (
        <>
          {/* Mobile backdrop */}
          <div
            className="fixed inset-0 z-40 bg-black/30 sm:hidden"
            onClick={close}
            aria-hidden
          />

          {/* Panel */}
          <div
            role="listbox"
            aria-multiselectable="true"
            aria-label="Select branch groups"
            className={[
              // Mobile: bottom sheet
              "fixed bottom-0 left-0 right-0 z-50 sm:z-auto",
              "sm:absolute sm:bottom-auto sm:left-0 sm:top-full sm:right-auto",
              "sm:mt-1 sm:w-full sm:min-w-[320px]",
              // Shared
              "flex flex-col",
              "rounded-t-2xl sm:rounded-2xl",
              "border border-slate-200 dark:border-slate-700",
              "bg-white dark:bg-slate-900",
              "shadow-2xl",
              "max-h-[75vh] sm:max-h-80",
              "animate-slide-up sm:animate-none",
            ].join(" ")}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-4 pt-4 pb-3 border-b border-slate-100 dark:border-slate-800">
              <span className="text-[14px] font-bold text-slate-800 dark:text-slate-100">
                Preferred Branches
              </span>
              <div className="flex items-center gap-3">
                {selectedCount > 0 && (
                  <button
                    type="button"
                    onClick={clearAll}
                    className="text-[13px] font-semibold text-rose-500
                               dark:text-rose-400 hover:underline"
                  >
                    Clear
                  </button>
                )}
                <button
                  type="button"
                  onClick={close}
                  className="rounded-lg bg-brand-600 px-4 py-1.5
                             text-[13px] font-bold text-white
                             hover:bg-brand-700 transition-colors"
                >
                  Done
                </button>
              </div>
            </div>

            {/* Search */}
            <div className="px-3 pt-3 pb-2">
              <div className="relative">
                <Search
                  size={14}
                  className="absolute left-3 top-1/2 -translate-y-1/2
                             text-slate-400 dark:text-slate-500 pointer-events-none"
                />
                <input
                  type="text"
                  placeholder="Search..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 dark:border-slate-700
                             bg-slate-50 dark:bg-slate-800
                             pl-8 pr-3 py-2
                             text-[13px] text-slate-800 dark:text-slate-100
                             placeholder:text-slate-400 dark:placeholder:text-slate-500
                             focus:outline-none focus:border-brand-400 dark:focus:border-brand-400
                             transition-colors"
                />
              </div>
            </div>

            {/* Options list */}
            <div className="overflow-y-auto flex-1 px-2 pb-3">
              {filtered.length === 0 ? (
                <p className="py-6 text-center text-[13px] text-slate-400 dark:text-slate-500">
                  No branches match "{search}"
                </p>
              ) : (
                filtered.map((group) => {
                  const isSelected = selected.includes(group.value);
                  return (
                    <button
                      key={group.value}
                      type="button"
                      role="option"
                      aria-selected={isSelected}
                      onClick={() => toggle(group.value)}
                      className={[
                        "flex w-full items-center gap-3 rounded-xl px-3 py-2.5",
                        "text-left text-[13px] transition-colors duration-100",
                        isSelected
                          ? "bg-brand-50 dark:bg-brand-900/30 text-brand-700 dark:text-brand-300 font-semibold"
                          : "text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800",
                      ].join(" ")}
                    >
                      {/* Checkbox circle */}
                      <span
                        className={[
                          "flex h-5 w-5 shrink-0 items-center justify-center rounded-full border-2",
                          "transition-colors duration-100",
                          isSelected
                            ? "border-brand-500 bg-brand-500"
                            : "border-slate-300 dark:border-slate-600",
                        ].join(" ")}
                      >
                        {isSelected && (
                          <Check size={11} strokeWidth={3} className="text-white" />
                        )}
                      </span>
                      {group.label}
                    </button>
                  );
                })
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
