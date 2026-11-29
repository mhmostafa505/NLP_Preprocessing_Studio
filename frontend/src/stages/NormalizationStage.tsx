import { useMemo, useState } from "react";

import { DiffText } from "../components/ui/DiffText";
import { EmptyState } from "../components/ui/EmptyState";
import { Segmented } from "../components/ui/Field";
import { InfoNote, WarningList } from "../components/ui/Notes";
import { Panel, PanelHead } from "../components/ui/Panel";
import { Stat, StatGrid } from "../components/ui/Stat";
import type { DocumentResult, NormalizationRule, NormalizationSummary } from "../types";
import { num, pct, plural } from "../utils/format";
import { stageDuration, stageSummary } from "./helpers";
import { StageHeader } from "./StageHeader";
import { STAGE_MAP } from "./meta";

const LEVELS: Record<string, string> = {
  "1": "Characters",
  "2": "Spacing & ZWNJ",
  "3": "Words",
  "4": "Format",
};

export function NormalizationStage({ document }: { document: DocumentResult }) {
  const summary = stageSummary<NormalizationSummary>(document, "normalization");
  const [mode, setMode] = useState<"diff" | "after">("diff");
  const [markZwnj, setMarkZwnj] = useState(false);

  const rulesByLevel = useMemo(() => {
    if (!summary) return [];
    return Object.keys(LEVELS).map((level) => ({
      level,
      label: LEVELS[level],
      rules: Object.values(summary.rules).filter((rule) => String(rule.level) === level),
    }));
  }, [summary]);

  if (!summary) {
    return (
      <EmptyState
        title="No normalization data"
        hint="Run the analysis to see the Unicode, spacing and lexical rules that fired."
      />
    );
  }

  const ruleCount = Object.values(summary.rules).reduce((total, rule) => total + rule.count, 0);
  const warnings = document.warnings.filter((warning) => warning.stage === "normalization");

  return (
    <div className="space-y-4">
      <StageHeader
        meta={STAGE_MAP.normalization}
        note={`${stageDuration(document, "normalization").toFixed(2)} ms · ${ruleCount} rule ${plural(ruleCount, "application")} across ${Object.keys(summary.rules).length} ${plural(Object.keys(summary.rules).length, "rule")}`}
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              className="btn btn-ghost !h-7 !text-[11px]"
              aria-pressed={markZwnj}
              onClick={() => setMarkZwnj((current) => !current)}
            >
              {markZwnj ? "Hide ZWNJ" : "Show ZWNJ"}
            </button>
            <Segmented
              value={mode}
              options={[
                { value: "diff", label: "Diff" },
                { value: "after", label: "Normalized" },
              ]}
              onChange={setMode}
              label="Normalization view"
            />
          </div>
        }
      />

      <StatGrid>
        <Stat label="Characters" value={`${num(summary.characters_before)} → ${num(summary.characters_after)}`} />
        <Stat label="Vocabulary" value={`${num(summary.vocabulary_before)} → ${num(summary.vocabulary_after)}`} />
        <Stat label="Vocab Δ" value={`${summary.vocabulary_delta > 0 ? "+" : ""}${num(summary.vocabulary_delta)}`} tone={summary.vocabulary_delta < 0 ? "mint" : "default"} />
        <Stat label="Reduction" value={pct(summary.vocabulary_reduction, 1)} tone="mint" />
        <Stat label="ZWNJ before" value={num(summary.zwnj_before)} tone="sky" />
        <Stat label="ZWNJ after" value={num(summary.zwnj_after)} tone="sky" />
        <Stat label="UTF-8 bytes" value={`${num(summary.utf8_bytes_before)} → ${num(summary.utf8_bytes_after)}`} />
        <Stat label="Rules" value={num(Object.keys(summary.rules).length)} />
      </StatGrid>

      <div className="flex flex-wrap items-center gap-2">
        <span className="label">Idempotence</span>
        <span
          className={`rounded-full border px-2 py-0.5 text-[11px] ${
            summary.idempotent
              ? "border-mint-text/40 bg-mint-soft text-mint-text"
              : "border-yellow/40 bg-yellow-soft text-yellow"
          }`}
        >
          {summary.idempotent ? "stable" : "unstable"}
        </span>
        <span className="text-[11px] text-faint">
          {summary.idempotent
            ? "Running normalization a second time produces the same text."
            : "A second pass would change the text again; inspect the rule list."}
        </span>
      </div>

      <Panel>
        <PanelHead title="Normalized text" meta={markZwnj ? "ZWNJ shown as ·" : "diff view"} />
        <div className="p-3.5">
          <DiffText
            before={document.cleaned}
            after={document.normalized}
            mode={mode}
            markZwnj={markZwnj}
          />
        </div>
      </Panel>

      <div className="grid gap-3 lg:grid-cols-2">
        {rulesByLevel.map((group) => (
          <Panel key={group.level}>
            <PanelHead
              title={`Level ${group.level} · ${group.label}`}
              meta={`${group.rules.length} ${plural(group.rules.length, "rule")}`}
            />
            <div className="space-y-2 p-3">
              {group.rules.length === 0 ? (
                <p className="m-0 text-[12px] text-faint">No rule from this level fired.</p>
              ) : (
                group.rules.map((rule) => <RuleCard key={rule.label} rule={rule} />)
              )}
            </div>
          </Panel>
        ))}
      </div>

      {Object.keys(summary.levels).length === 0 ? (
        <InfoNote tone="info" title="Already normal">
          No normalization rule changed this text. That is a valid outcome, not a failure.
        </InfoNote>
      ) : null}

      <WarningList warnings={warnings.map((warning) => ({ message: warning.message, stage: warning.stage }))} />
    </div>
  );
}

function RuleCard({ rule }: { rule: NormalizationRule }) {
  return (
    <div className="rounded border border-line bg-surface-2 p-2.5">
      <div className="flex items-center justify-between gap-2">
        <span className="mono text-[11px] text-text">{rule.label}</span>
        <span className="mono text-[10px] text-faint">×{rule.count}</span>
      </div>
      {rule.examples.length > 0 ? (
        <div className="mt-1.5 space-y-1">
          {rule.examples.slice(0, 3).map((example, index) => (
            <div key={index} className="flex flex-wrap items-center gap-1.5 text-[11px]">
              <span className="mono rounded bg-pink-soft px-1 text-pink" dir="auto">
                {example.before || "∅"}
              </span>
              <span className="text-faint">→</span>
              <span className="mono rounded bg-mint-soft px-1 text-mint-text" dir="auto">
                {example.after || "∅"}
              </span>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}
