import type { StageId } from "../../types";
import { STAGES } from "../../stages/meta";

export function StageTabs({
  active,
  onSelect,
}: {
  active: StageId;
  onSelect: (stage: StageId) => void;
}) {
  return (
    <div className="scroll-area flex flex-none gap-1 overflow-x-auto border-b border-line bg-surface px-2 py-1.5 md:hidden">
      {STAGES.map((stage) => (
        <button
          key={stage.id}
          type="button"
          className="flex flex-none items-center gap-1.5 rounded border px-2 py-1 text-[11px]"
          style={{
            borderColor: active === stage.id ? stage.color : "var(--border)",
            background: active === stage.id ? "var(--surface-2)" : "transparent",
            color: active === stage.id ? "var(--text)" : "var(--muted)",
          }}
          aria-current={active === stage.id ? "page" : undefined}
          onClick={() => onSelect(stage.id)}
        >
          <span className="mono text-[9px]" style={{ color: stage.color }}>
            {stage.index}
          </span>
          {stage.short}
        </button>
      ))}
    </div>
  );
}
