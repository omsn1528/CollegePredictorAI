import { forwardRef } from "react";

const VARIANTS = {
  primary:
    "bg-gradient-to-r from-brand-500 to-violet-500 text-white " +
    "shadow-glass hover:shadow-glass-dark dark:shadow-glass-dark",
  secondary: "glass text-slate-700 dark:text-slate-100",
  outline:
    "border border-slate-300 bg-transparent text-slate-700 " +
    "dark:border-white/15 dark:text-slate-100",
};

const SIZES = {
  md: "rounded-xl px-5 py-2.5 text-sm",
  lg: "rounded-2xl px-8 py-4 text-[15px]",
};

/**
 * Reusable Button.
 *
 * Only `transform` is ever transitioned (never `transition-all`), so
 * hover/active/disabled states can't accidentally animate box-shadow
 * or color. `motion-reduce:*` resets neutralize the lift for users with
 * the OS reduced-motion preference on.
 */
const Button = forwardRef(function Button(
  {
    children,
    variant = "primary",
    size = "md",
    icon: Icon,
    iconPosition = "left",
    fullWidth = false,
    className = "",
    ...props
  },
  ref
) {
  const iconSize = size === "lg" ? 20 : 16;

  return (
    <button
      ref={ref}
      className={[
        "inline-flex items-center justify-center gap-2 font-display font-semibold",
        "transition-transform duration-200 hover:-translate-y-0.5 active:translate-y-0",
        "motion-reduce:transition-none motion-reduce:hover:translate-y-0",
        "disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0",
        "focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2",
        "focus-visible:outline-brand-500",
        VARIANTS[variant],
        SIZES[size],
        fullWidth ? "w-full" : "",
        className,
      ].join(" ")}
      {...props}
    >
      {Icon && iconPosition === "left" && (
        <Icon size={iconSize} strokeWidth={2.25} />
      )}
      {children}
      {Icon && iconPosition === "right" && (
        <Icon size={iconSize} strokeWidth={2.25} />
      )}
    </button>
  );
});

export default Button;
