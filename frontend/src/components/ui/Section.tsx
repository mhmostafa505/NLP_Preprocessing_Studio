import type { CSSProperties, ReactNode } from "react";

import { cx } from "../../utils/format";

interface SectionProps {
  index: string;
  title: string;
  color?: string;
  actions?: ReactNode;
  children: ReactNode;
  className?: string;
}

export function Section({ index, title, color, actions, children, className }: SectionProps) {
  return (
    <section className={cx("min-w-0", className)}>
      <div className="section-head" style={{ "--stage": color } as CSSProperties}>
        <span className="index">/ {index}</span>
        <span className="label !text-muted">{title}</span>
        <span className="rule" />
        {actions}
      </div>
      {children}
    </section>
  );
}
