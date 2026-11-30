import type { StageId } from "../../types";
import { STAGES } from "../../stages/meta";
import { cx } from "../../utils/format";

export function StageStepper({
  active,
  onSelect,
}: {
  active: StageId;
  onSelect: (stage: StageId) => void;
}) {
  return (
    <nav
      className="scroll-area flex flex-none items-center gap-1 overflow-x-auto border-b border-line bg-surface px-3 py-2"
      aria-label="Pipeline stages"
    >
      {STAGES.map((stage) => {
        const isActive = active === stage.id;
        return (
          <div key={stage.id} className="flex flex-none items-center">
            {stage.id === "classifier" ? (
              <span className="mx-1 h-5 w-px flex-none bg-line" aria-hidden="true" />
            ) : null}
            <button
              type="button"
              className={cx(
                "flex flex-none items-center gap-2 rounded-md border px-2.5 py-1.5 text-[12.5px] font-medium transition-colors",
                isActive
                  ? "bg-surface-2 text-text"
                  : "border-transparent text-muted hover:bg-surface-2 hover:text-text",
              )}
              style={isActive ? { borderColor: stage.color } : undefined}
              aria-current={isActive ? "page" : undefined}
              onClick={() => onSelect(stage.id)}
            >
              <span
                className="tnum text-[11px] font-semibold"
                style={{ color: isActive ? stage.color : "var(--faint)" }}
              >
                {stage.index}
              </span>
              <span className="hidden sm:inline">{stage.name}</span>
              <span className="sm:hidden">{stage.short}</span>
            </button>
          </div>
        );
      })}
    </nav>
  );
}
