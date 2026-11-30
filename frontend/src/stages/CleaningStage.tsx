import { useState } from "react";

import { DiffText } from "../components/ui/DiffText";
import { EmptyState } from "../components/ui/EmptyState";
import { InfoNote, WarningList } from "../components/ui/Notes";
import { Panel, PanelHead } from "../components/ui/Panel";
import { Segmented } from "../components/ui/Field";
import { Stat, StatGrid } from "../components/ui/Stat";
import type { CleaningSummary, DocumentResult } from "../types";
import { num, pct, titleCase } from "../utils/format";
import { stageDuration, stageSummary } from "./helpers";
import { StageHeader } from "./StageHeader";
import { STAGE_MAP } from "./meta";

export function CleaningStage({ document }: { document: DocumentResult }) {
  const summary = stageSummary<CleaningSummary>(document, "cleaning");
  const [mode, setMode] = useState<"diff" | "after">("diff");

  if (!summary) {
    return (
      <EmptyState
        title="No cleaning data"
        hint="Run the analysis to inspect what cleaning removed from the source text."
      />
    );
  }

  const piiCount = Object.values(summary.counts.pii).reduce((total, value) => total + value, 0);
  const removed = Math.max(0, summary.characters_before - summary.characters_after);
  const changedSteps = Object.entries(summary.steps).filter(([, step]) => step.changed);
  const warnings = document.warnings.filter((warning) => warning.stage === "cleaning");
  const effective = summary.effective_options;
  const noise = [
    { label: "URLs", count: summary.counts.urls },
    { label: "Mentions", count: summary.counts.mentions },
    { label: "Hashtags", count: summary.counts.hashtags },
    { label: "Emoji", count: summary.counts.emoji },
    { label: "Numbers", count: summary.counts.numbers },
    { label: "Emails", count: summary.counts.emails },
    { label: "Invisible", count: summary.counts.invisible },
    { label: "PII", count: piiCount },
  ].filter((item) => item.count > 0);

  return (
    <div className="space-y-4">
      <StageHeader
        meta={STAGE_MAP.cleaning}
        note={`${stageDuration(document, "cleaning").toFixed(2)} ms · ${changedSteps.length} of ${Object.keys(summary.steps).length} steps changed the text`}
        actions={
          <Segmented
            value={mode}
            options={[
              { value: "diff", label: "Diff" },
              { value: "after", label: "Cleaned" },
            ]}
            onChange={setMode}
            label="Cleaning view"
          />
        }
      />

      <StatGrid>
        <Stat label="Characters" value={`${num(summary.characters_before)} → ${num(summary.characters_after)}`} />
        <Stat label="Removed" value={`${num(removed)} ch`} tone={removed > 0 ? "pink" : "default"} />
        <Stat label="Reduction" value={summary.characters_before ? pct(removed / summary.characters_before, 1) : "0%"} tone="pink" />
        <Stat label="Words" value={`${num(summary.words_before)} → ${num(summary.words_after)}`} />
      </StatGrid>

      {noise.length ? (
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-[11px] font-medium text-faint">Noise found</span>
          {noise.map((item) => (
            <span
              key={item.label}
              className="inline-flex items-center gap-1.5 rounded border border-line bg-surface-2 px-2 py-1 text-[12px] text-muted"
            >
              {item.label}
              <span className="tnum font-semibold text-text">{num(item.count)}</span>
            </span>
          ))}
        </div>
      ) : (
        <p className="m-0 text-[12.5px] text-faint">
          No URLs, mentions, hashtags, emoji, numbers, emails, invisible characters or PII were found.
        </p>
      )}

      <Panel>
        <PanelHead
          title="Source → cleaned"
          meta={`${num(summary.characters_before)} → ${num(summary.characters_after)} characters`}
        />
        <div className="p-3.5">
          <DiffText before={document.original} after={document.cleaned} mode={mode} />
        </div>
      </Panel>

      <Panel>
        <PanelHead
          title="Cleaning steps"
          meta={`${changedSteps.length} changed · ${Object.keys(summary.steps).length - changedSteps.length} no-op`}
        />
        <div className="overflow-x-auto">
          <table className="table">
            <caption>Every cleaning step stays visible, including the ones that did not fire.</caption>
            <thead>
              <tr>
                <th scope="col">Step</th>
                <th scope="col">State</th>
                <th scope="col" className="text-right">Before</th>
                <th scope="col" className="text-right">After</th>
                <th scope="col" className="text-right">Δ</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(summary.steps).map(([name, step]) => {
                const delta = step.characters_after - step.characters_before;
                return (
                  <tr key={name} className={step.changed ? undefined : "text-faint"}>
                    <td>{titleCase(name)}</td>
                    <td>
                      <span className={step.changed ? "text-mint-text" : "text-faint"}>
                        {step.changed ? "changed" : "no-op"}
                      </span>
                    </td>
                    <td className="mono text-right">{num(step.characters_before)}</td>
                    <td className="mono text-right">{num(step.characters_after)}</td>
                    <td className={`mono text-right ${delta < 0 ? "text-pink" : delta > 0 ? "text-mint-text" : "text-faint"}`}>
                      {delta > 0 ? "+" : ""}
                      {num(delta)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </Panel>

      <div className="space-y-2">
        {summary.counts.emoji > 0 && effective.emoji !== "keep" ? (
          <InfoNote tone="warn" title="Lost signal">
            {summary.counts.emoji} emoji were {effective.emoji === "label" ? "converted to labels" : "removed"}.
            Emoji often carry sentiment; keep them when the task depends on tone.
          </InfoNote>
        ) : null}
        {summary.counts.numbers > 0 && effective.numbers !== "keep" ? (
          <InfoNote tone="warn" title="Numbers">
            {summary.counts.numbers} numeric spans were {effective.numbers === "remove" ? "deleted" : "replaced with a placeholder"}.
            This is usually right for topic modelling and wrong for prices, dates or IDs.
          </InfoNote>
        ) : null}
        {effective.punctuation === "remove" ? (
          <InfoNote tone="warn" title="Sentence snapshot">
            Punctuation is deleted from the visible text, but sentence splitting still uses the
            pre-deletion snapshot. The tokenization tab reports this explicitly.
          </InfoNote>
        ) : null}
        {piiCount > 0 ? (
          <InfoNote tone="danger" title="PII masked">
            {Object.entries(summary.counts.pii)
              .map(([kind, count]) => `${kind}: ${count}`)
              .join(" · ")}
          </InfoNote>
        ) : null}
        {summary.characters_after === 0 ? (
          <InfoNote tone="danger" title="Everything was removed">
            The cleaned text is empty. Relax the URL, mention or punctuation policy before running
            the later stages.
          </InfoNote>
        ) : null}
        <WarningList warnings={warnings.map((warning) => ({ message: warning.message, stage: warning.stage }))} />
      </div>
    </div>
  );
}
