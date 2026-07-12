import { ChevronDown } from "lucide-react";

/**
 * Dropdown — native <select> with custom chrome.
 *
 * Dark mode: uses a solid slate-800 background so the browser's
 * native OS popup inherits color-scheme: dark and shows light text.
 * The `color-scheme` CSS property (set in index.css) is the key fix —
 * it tells Chrome/Edge to render the native popup with dark theme.
 */
export default function Dropdown({
  label,
  id,
  value,
  onChange,
  options = [],
  icon: Icon,
  className = "",
}) {
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      {label && (
        <label
          htmlFor={id}
          className="text-[13px] font-medium text-slate-600 dark:text-slate-300"
        >
          {label}
        </label>
      )}

      <div className="relative">
        {Icon && (
          <Icon
            size={16}
            strokeWidth={2.25}
            className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2
                       text-slate-400 dark:text-slate-400"
          />
        )}

        <select
          id={id}
          value={value}
          onChange={onChange}
          className={[
            // Layout
            "w-full appearance-none rounded-xl border",
            Icon ? "pl-9" : "pl-3.5",
            "py-2.5 pr-9 text-[14px] font-medium",
            // Light mode
            "bg-white border-slate-200 text-slate-700",
            // Dark mode — solid background so native popup inherits color-scheme
            "dark:bg-slate-800 dark:border-slate-600 dark:text-slate-100",
            // Interaction
            "outline-none transition-transform duration-150",
            "focus-visible:-translate-y-0.5 focus-visible:border-brand-400",
            "dark:focus-visible:border-brand-400",
            "motion-reduce:transition-none motion-reduce:focus-visible:translate-y-0",
            "cursor-pointer",
          ].join(" ")}
        >
          {options.map((opt) => (
            <option
              key={opt.value ?? opt}
              value={opt.value ?? opt}
              style={{ backgroundColor: "inherit", color: "inherit" }}
            >
              {opt.label ?? opt}
            </option>
          ))}
        </select>

        <ChevronDown
          size={16}
          className="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2
                     text-slate-400 dark:text-slate-400"
        />
      </div>
    </div>
  );
}
