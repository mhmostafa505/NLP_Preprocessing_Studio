import type { CSSProperties } from "react";

import type { AnalysisResult, StageId } from "../../types";
import { ms, num } from "../../utils/format";
import { COURSE_STAGES, STAGE_MAP } from "../../stages/meta";
import type { StageMeta } from "../../stages/meta";

export function StageRail({
  active,
  metrics,
  result,
  warnings,
  onSelect,
}: {
  active: StageId;
  metrics: Record<StageId, string>;
  result: AnalysisResult | null;
  warnings: number;
  onSelect: (stage: StageId) => void;
}) {
  return (
    <nav
      className="hidden h-full w-[224px] flex-none flex-col border-r border-line bg-surface md:flex"
      aria-label="Pipeline stages"
    >
      <div className="px-3.5 pt-3 pb-1.5">
        <span className="label">Pipeline</span>
      </div>

      <div className="scroll-area min-h-0 flex-1">
        {COURSE_STAGES.map((stage) => (
          <RailItem
            key={stage.id}
            stage={stage}
            active={active === stage.id}
            metric={metrics[stage.id]}
            onSelect={onSelect}
          />
        ))}

        <div className="mx-3 my-2 border-t border-line" />
        <div className="px-3.5 pb-1">
          <span className="label">Applied demo</span>
        </div>
        <RailItem
          stage={STAGE_MAP.classifier}
          active={active === "classifier"}
          metric={metrics.classifier}
          onSelect={onSelect}
        />
      </div>

      <div className="border-t border-line px-3.5 py-2.5">
        <div className="label mb-1.5">Last run</div>
        <div className="grid grid-cols-3 gap-2">
          <Ledger label="time" value={result ? ms(result.timings_ms.total) : "—"} />
          <Ledger label="tokens" value={result ? num(result.stats.tokens) : "—"} />
          <Ledger label="warns" value={result ? num(warnings) : "—"} />
        </div>
        <div className="mt-1.5 truncate text-[10px] text-faint">
          {result
            ? result.corpus.source === "sentences"
              ? `${result.corpus.documents} sentences as documents`
              : `${result.corpus.documents} documents`
            : "no run yet"}
        </div>
      </div>
    </nav>
  );
}

function RailItem({
  stage,
  active,
  metric,
  onSelect,
}: {
  stage: StageMeta;
  active: boolean;
  metric: string;
  onSelect: (stage: StageId) => void;
}) {
  return (
    <button
      type="button"
      className="rail-item"
      style={{ "--stage": stage.color } as CSSProperties}
      data-active={active}
      aria-current={active ? "page" : undefined}
      onClick={() => onSelect(stage.id)}
    >
      <span className="dot" aria-hidden="true" />
      <span className="num">{stage.index}</span>
      <span className="truncate text-[12px]">{stage.name}</span>
      <span className="metric">{metric}</span>
    </button>
  );
}

function Ledger({ label, value }: { label: string; value: string }) {
  return (
    <div className="min-w-0">
      <div className="label !text-[9px]">{label}</div>
      <div className="mono truncate text-[11px] text-text">{value}</div>
    </div>
  );
}
