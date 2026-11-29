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
    <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
      <div className="min-w-0">
        <div className="flex items-baseline gap-2">
          <span className="mono text-[11px]" style={{ color: meta.color }}>
            {meta.index}
          </span>
          <h2 className="m-0 text-[17px] font-semibold tracking-[-0.01em] text-text">{meta.name}</h2>
        </div>
        <p className="mt-1 mb-0 max-w-[620px] text-[12px] leading-relaxed text-muted">{meta.purpose}</p>
        {note ? <p className="mt-1.5 mb-0 max-w-[620px] text-[11px] text-faint">{note}</p> : null}
      </div>
      {actions ? <div className="flex w-full flex-wrap items-center gap-2 sm:w-auto">{actions}</div> : null}
    </div>
  );
}
