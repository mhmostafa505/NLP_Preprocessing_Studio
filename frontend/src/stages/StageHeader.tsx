import type { ReactNode } from "react";

import type { StageMeta } from "./meta";

export function StageHeader({
  meta,
  note,
  actions,
}: {
  meta: StageMeta;
  note?: string;
  actions?: ReactNode;
}) {
  return (
    <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
      <div className="min-w-0">
        <div className="mb-1.5 flex items-center gap-2 text-[11px] font-semibold tracking-[0.05em] text-faint uppercase">
          <span className="tnum" style={{ color: meta.color }}>
            Step {meta.index}
          </span>
          <span className="h-px w-6 bg-line-strong" aria-hidden="true" />
          <span>{meta.id === "classifier" ? "Applied demo" : "Preprocessing"}</span>
        </div>
        <h2 className="m-0 text-[20px] font-semibold tracking-[-0.015em] text-text">{meta.name}</h2>
        <p className="mt-1.5 mb-0 max-w-[680px] text-[13.5px] leading-relaxed text-muted">{meta.purpose}</p>
        {note ? <p className="mt-1 mb-0 max-w-[680px] text-[12px] text-faint">{note}</p> : null}
      </div>
      {actions ? <div className="flex w-full flex-wrap items-center gap-2 sm:w-auto">{actions}</div> : null}
    </div>
  );
}
