import type { ReactNode } from "react";

export function EmptyState({
  title,
  hint,
  action,
}: {
  title: string;
  hint: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex min-h-[220px] flex-col items-center justify-center gap-2 px-6 text-center">
      <div className="mb-1 flex gap-1" aria-hidden="true">
        <span className="h-1.5 w-6 rounded-full bg-sky/70" />
        <span className="h-1.5 w-6 rounded-full bg-mint/70" />
        <span className="h-1.5 w-6 rounded-full bg-yellow/70" />
        <span className="h-1.5 w-6 rounded-full bg-pink/70" />
      </div>
      <p className="m-0 text-[14px] text-text">{title}</p>
      <p className="m-0 max-w-[340px] text-[12px] leading-relaxed text-faint">{hint}</p>
      {action ? <div className="mt-2">{action}</div> : null}
    </div>
  );
}
