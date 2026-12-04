import type { ReactNode } from "react";

import { cx } from "../../utils/format";

interface StatProps {
  label: string;
  value: string | number;
  tone?: "default" | "mint" | "sky" | "yellow" | "pink";
  title?: string;
}

const toneClass: Record<NonNullable<StatProps["tone"]>, string> = {
  default: "",
  mint: "text-mint-text",
  sky: "text-sky-text",
  yellow: "text-yellow",
  pink: "text-pink",
};

const toneBorder: Record<NonNullable<StatProps["tone"]>, string> = {
  default: "var(--border)",
  mint: "var(--mint-text)",
  sky: "var(--sky)",
  yellow: "var(--yellow)",
  pink: "var(--pink)",
};

export function Stat({ label, value, tone = "default", title }: StatProps) {
  return (
    <div className="stat" title={title} style={{ borderTopColor: toneBorder[tone] }}>
      <span className="k">{label}</span>
      <span className={cx("v", toneClass[tone])}>{value}</span>
    </div>
  );
}

export function StatGrid({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <div className={cx("grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-4", className)}>
      {children}
    </div>
  );
}
