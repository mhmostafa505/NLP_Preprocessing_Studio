import { useState } from "react";

import { EmptyState } from "../components/ui/EmptyState";
import { Segmented } from "../components/ui/Field";
import { InfoNote, WarningList } from "../components/ui/Notes";
import { Panel, PanelHead } from "../components/ui/Panel";
import { Stat, StatGrid } from "../components/ui/Stat";
import type { DocumentResult, MorphologyOptions, MorphologySummary } from "../types";
import { num, pct, plural, titleCase } from "../utils/format";
import { stageDuration, stageSummary } from "./helpers";
import { StageHeader } from "./StageHeader";
import { STAGE_MAP } from "./meta";

export function MorphologyStage({
  document,
  options,
}: {
  document: DocumentResult;
  options: MorphologyOptions;
}) {
  const summary = stageSummary<MorphologySummary>(document, "morphology");
  const [tab, setTab] = useState<"fa" | "en">(summary?.language === "en" ? "en" : "fa");

  if (!summary) {
    return (
      <EmptyState
        title="No morphology data"
        hint="Run the analysis to compare stemmers and lemmatizers token by token."
      />
    );
  }

  const warnings = document.warnings.filter((warning) => warning.stage === "morphology");
  const unchanged = Math.max(0, summary.tokens_after - summary.changed_count);
  const persianRows = summary.persian_comparison ?? [];
  const englishRows = summary.english_comparison ?? [];
  const hasFa = persianRows.length > 0;
  const hasEn = englishRows.length > 0;
  const activeTab = tab === "fa" && !hasFa ? "en" : tab === "en" && !hasEn ? "fa" : tab;

  return (
    <div className="space-y-4">
      <StageHeader
        meta={STAGE_MAP.morphology}
        note={`${stageDuration(document, "morphology").toFixed(2)} ms · ${summary.method} · ${summary.language.toUpperCase()}`}
        actions={
          hasFa && hasEn ? (
            <Segmented
              value={activeTab}
              options={[
                { value: "fa", label: "Persian" },
                { value: "en", label: "English" },
              ]}
              onChange={setTab}
              label="Morphology comparison language"
            />
          ) : null
        }
      />

      <StatGrid>
        <Stat label="Tokens" value={`${num(summary.tokens_before)} → ${num(summary.tokens_after)}`} />
        <Stat label="Changed" value={num(summary.changed_count)} tone="mint" />
        <Stat label="Changed ratio" value={pct(summary.changed_ratio, 1)} />
        <Stat label="Unchanged" value={num(unchanged)} />
        <Stat label="Unique before" value={num(summary.unique_before)} />
        <Stat label="Unique after" value={num(summary.unique_after)} />
        <Stat label="Protected" value={num(summary.protected_count)} tone="sky" />
        <Stat label="Backend" value={summary.language === "fa" ? titleCase(summary.fa_backend) : titleCase(summary.en_stemmer)} />
      </StatGrid>

      <Panel>
        <PanelHead
          title="Changed tokens"
          meta={`${summary.examples.length} ${plural(summary.examples.length, "example")}${summary.audit_truncated ? " · truncated" : ""}`}
        />
        {summary.examples.length === 0 ? (
          <p className="m-0 p-3 text-[12px] text-faint">
            No token changed under this method. Try a different stemmer or switch to lemma.
          </p>
        ) : (
          <div className="max-h-[320px] overflow-auto">
            <table className="table">
              <thead>
                <tr>
                  <th scope="col">Token</th>
                  <th scope="col">Result</th>
                  <th scope="col">Reason</th>
                </tr>
              </thead>
              <tbody>
                {summary.examples.map((row, index) => (
                  <tr key={`${row.token}-${index}`}>
                    <td className="mono" dir="auto">{row.token}</td>
                    <td className="mono text-mint-text" dir="auto">{row.result}</td>
                    <td className="text-[11px] text-muted">{titleCase(row.reason)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <div className="border-t border-line px-3 py-2 text-[11px] text-faint">
          {unchanged} {plural(unchanged, "token")} already in their target form; they are summarised, not listed.
        </div>
      </Panel>

      {activeTab === "fa" && hasFa ? (
        <Panel>
          <PanelHead title="Persian backends" meta={`${persianRows.length} ${plural(persianRows.length, "token")}`} />
          <div className="max-h-[360px] overflow-auto">
            <table className="table">
              <caption>Hazm lemmatizer, Hazm stemmer and the rule-based baseline side by side.</caption>
              <thead>
                <tr>
                  <th scope="col">Token</th>
                  <th scope="col">Hazm lemma</th>
                  <th scope="col">Hazm root</th>
                  <th scope="col">Hazm stem</th>
                  <th scope="col">Rules</th>
                </tr>
              </thead>
              <tbody>
                {persianRows.map((row, index) => (
                  <tr key={`${row.token}-${index}`}>
                    <td className="mono" dir="auto">{row.token}</td>
                    <td className="mono text-mint-text" dir="auto">{row.hazm_lemma || "—"}</td>
                    <td className="mono text-faint" dir="auto">{row.hazm_root || "—"}</td>
                    <td className="mono text-yellow" dir="auto">{row.hazm_stem || "—"}</td>
                    <td className="mono text-sky-text" dir="auto">{row.rules || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      ) : null}

      {activeTab === "en" && hasEn ? (
        <Panel>
          <PanelHead title="English backends" meta={`${englishRows.length} ${plural(englishRows.length, "token")}`} />
          <div className="max-h-[360px] overflow-auto">
            <table className="table">
              <caption>
                WordNet uses part of speech “{summary.comparison_pos ?? options.en_lemma_pos}” for every token in this table.
              </caption>
              <thead>
                <tr>
                  <th scope="col">Token</th>
                  <th scope="col">Porter</th>
                  <th scope="col">Snowball</th>
                  <th scope="col">Lancaster</th>
                  <th scope="col">WordNet</th>
                </tr>
              </thead>
              <tbody>
                {englishRows.map((row, index) => (
                  <tr key={`${row.token}-${index}`}>
                    <td className="mono" dir="auto">{row.token}</td>
                    <td className="mono text-mint-text" dir="auto">{row.porter || "—"}</td>
                    <td className="mono text-sky-text" dir="auto">{row.snowball || "—"}</td>
                    <td className="mono text-yellow" dir="auto">{row.lancaster || "—"}</td>
                    <td className="mono text-pink" dir="auto">{row.wordnet || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      ) : null}

      <Panel>
        <PanelHead title="Protected terms" meta={`${options.protect_terms.length} configured`} />
        <div className="flex flex-wrap gap-1.5 p-3">
          {options.protect_terms.length === 0 ? (
            <p className="m-0 text-[12px] text-faint">No protected terms. Acronyms may be stemmed.</p>
          ) : (
            options.protect_terms.map((term) => (
              <span key={term} className="chip" dir="auto">
                {term}
              </span>
            ))
          )}
        </div>
      </Panel>

      <div className="space-y-2">
        {!hasFa && !hasEn ? (
          <InfoNote tone="info" title="No side-by-side comparison">
            This run produced no Persian or English tokens to compare. Add a sample in either
            language, or switch the morphology method away from “none”.
          </InfoNote>
        ) : null}
        <InfoNote tone="warn" title="Documented failure modes">
          These are observed on the bundled samples, not hypothetical: Porter and Snowball reduce
          <span className="mono mx-1 text-text">studies</span> to
          <span className="mono mx-1 text-text">studi</span>, WordNet maps
          <span className="mono mx-1 text-text">better</span> to
          <span className="mono mx-1 text-text">good</span> only with the right POS, and the Hazm
          stemmer over-stems Persian words such as
          <span className="mono mx-1 text-text">بیمارستان</span> →
          <span className="mono mx-1 text-text">بیمارس</span>. Dictionary gaps remain.
        </InfoNote>
        <WarningList warnings={warnings.map((warning) => ({ message: warning.message, stage: warning.stage }))} />
      </div>
    </div>
  );
}
