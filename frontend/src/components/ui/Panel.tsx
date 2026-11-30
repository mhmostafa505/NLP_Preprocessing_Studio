import type { HTMLAttributes, ReactNode } from "react";

import { cx } from "../../utils/format";

export function Panel({ className, children, ...rest }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cx("panel", className)} {...rest}>
      {children}
    </div>
  );
}

interface PanelHeadProps {
  title: ReactNode;
  meta?: ReactNode;
  actions?: ReactNode;
}

export function PanelHead({ title, meta, actions }: PanelHeadProps) {
  return (
    <div className="panel-head">
      <div className="flex min-w-0 items-center gap-2">
        <span className="label">{title}</span>
        {meta ? <span className="tnum truncate text-[12px] text-faint">{meta}</span> : null}
      </div>
      {actions ? <div className="flex flex-none items-center gap-1.5">{actions}</div> : null}
    </div>
  );
}
