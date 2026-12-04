import { useState } from "react";

import { EmptyState } from "../components/ui/EmptyState";
import { InfoNote, WarningList } from "../components/ui/Notes";
import { Panel, PanelHead } from "../components/ui/Panel";
import { Stat, StatGrid } from "../components/ui/Stat";
import { TokenChips } from "../components/ui/TokenChips";
import type { DocumentResult, StopwordsSummary } from "../types";
import { num, pct, plural, score, titleCase } from "../utils/format";
import { stageDuration, stageSummary } from "./helpers";
import { StageHeader } from "./StageHeader";
import { STAGE_MAP } from "./meta";

export function StopwordsStage({ document }: { document: DocumentResult }) {
  const summary = stageSummary<StopwordsSummary>(document, "stopwords");
  const [showAllAudit, setShowAllAudit] = useState(false);
  const [showAllIdf, setShowAllIdf] = useState(false);

  if (!summary) {
    return (
      <EmptyState
        title="No stopword data"
        hint="Run the analysis to filter tokens and inspect every removal reason."
      />
    );
  }

  const warnings = document.warnings.filter((warning) => warning.stage === "stopwords");
  const audit = summary.audit ?? [];
  const visibleAudit = showAllAudit ? audit : audit.slice(0, 24);
  const idf = summary.idf ?? [];
  const visibleIdf = showAllIdf ? idf : idf.slice(0, 16);
  const reasons = Object.entries(summary.reasons);

  return (
    <div className="space-y-4">
      <StageHeader
        meta={STAGE_MAP.stopwords}
        note={`${stageDuration(document, "stopwords").toFixed(2)} ms · ${summary.method}${summary.method === "domain" ? ` / ${summary.domain}` : ""} · ${summary.language.toUpperCase()}`}
      />

      <StatGrid>
        <Stat label="Tokens before" value={num(summary.tokens_before)} />
        <Stat label="Kept" value={num(summary.tokens_after)} tone="mint" />
        <Stat label="Removed" value={num(summary.removed_count)} tone="pink" />
        <Stat label="Removed ratio" value={pct(summary.removed_ratio, 1)} tone="pink" />
        <Stat label="Unique before" value={num(summary.unique_before)} />
        <Stat label="Unique after" value={num(summary.unique_after)} />
        <Stat label="Custom list" value={num(summary.custom_count)} />
        <Stat label="Short fallbacks" value={num(summary.short_token_fallbacks)} tone={summary.short_token_fallbacks ? "yellow" : "default"} />
      </StatGrid>

      {(summary.negation_guarded > 0 || summary.interrogative_guarded > 0) ? (
        <div className="flex flex-wrap gap-2">
          {summary.negation_guarded > 0 ? (
            <span className="rounded-full border border-yellow/40 bg-yellow-soft px-2.5 py-1 text-[11px] text-yellow">
              Negation guard kept {summary.negation_guarded}
            </span>
          ) : null}
          {summary.interrogative_guarded > 0 ? (
            <span className="rounded-full border border-yellow/40 bg-yellow-soft px-2.5 py-1 text-[11px] text-yellow">
              Interrogative guard kept {summary.interrogative_guarded}
            </span>
          ) : null}
        </div>
      ) : null}

      <div className="grid gap-3 lg:grid-cols-2">
        <Panel>
          <PanelHead
            title="Kept tokens"
            meta={`${document.stopword_tokens.length} ${plural(document.stopword_tokens.length, "token")} · before morphology`}
          />
          <div className="p-3">
            <TokenChips tokens={document.stopword_tokens} emptyLabel="All tokens were removed." />
          </div>
        </Panel>
        <Panel>
          <PanelHead title="Removed tokens" meta={`${document.removed_stopwords.length} ${plural(document.removed_stopwords.length, "token")}`} />
          <div className="p-3">
            <TokenChips
              tokens={document.removed_stopwords}
              removed
              emptyLabel="No token was removed by the current method."
            />
          </div>
        </Panel>
      </div>

      <div className="grid gap-3 lg:grid-cols-2">
        <Panel>
          <PanelHead title="Removal reasons" meta={`${reasons.length} ${plural(reasons.length, "reason type")}`} />
          <div className="p-3">
            {reasons.length === 0 ? (
              <p className="m-0 text-[12px] text-faint">Nothing was removed.</p>
            ) : (
              <table className="table">
                <thead>
                  <tr>
                    <th scope="col">Reason</th>
                    <th scope="col" className="text-right">Count</th>
                  </tr>
                </thead>
                <tbody>
                  {reasons.map(([reason, count]) => (
                    <tr key={reason}>
                      <td>{titleCase(reason)}</td>
                      <td className="mono text-right text-pink">{num(count)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </Panel>

        <Panel>
          <PanelHead title="Most removed terms" meta="top 10" />
          <div className="p-3">
            {summary.top_removed.length === 0 ? (
              <p className="m-0 text-[12px] text-faint">No removed terms to rank.</p>
            ) : (
              <table className="table">
                <thead>
                  <tr>
                    <th scope="col">Term</th>
                    <th scope="col" className="text-right">Occurrences</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.top_removed.map((row) => (
                    <tr key={row.term}>
                      <td className="mono text-pink" dir="auto">{row.term}</td>
                      <td className="mono text-right">{num(row.count)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </Panel>
      </div>

      {audit.length > 0 ? (
        <Panel>
          <PanelHead
            title="Removal audit"
            meta={`${audit.length} ${plural(audit.length, "entry", "entries")}${summary.audit_truncated ? " · truncated by server" : ""}`}
            actions={
              audit.length > 24 ? (
                <button
                  type="button"
                  className="btn btn-ghost !h-6 !px-2 !text-[11px]"
                  onClick={() => setShowAllAudit((current) => !current)}
                >
                  {showAllAudit ? "Show fewer" : `Show all ${audit.length}`}
                </button>
              ) : null
            }
          />
          <div className="max-h-[340px] overflow-auto">
            <table className="table">
              <thead>
                <tr>
                  <th scope="col">Token</th>
                  <th scope="col">Status</th>
                  <th scope="col">Reasons</th>
                </tr>
              </thead>
              <tbody>
                {visibleAudit.map((row, index) => (
                  <tr key={`${row.token}-${index}`}>
                    <td className="mono" dir="auto">{row.token}</td>
                    <td className={row.removed ? "text-pink" : "text-yellow"}>
                      {row.removed ? "removed" : "guarded"}
                    </td>
                    <td className="text-[11px] text-muted">{row.reasons.map(titleCase).join(" · ")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      ) : null}

      {idf.length > 0 ? (
        <Panel>
          <PanelHead
            title="Statistical IDF"
            meta={`${summary.idf_documents ?? 0} documents · ${summary.idf_reliable ? "reliable" : "unreliable"}`}
            actions={
              idf.length > 16 ? (
                <button
                  type="button"
                  className="btn btn-ghost !h-6 !px-2 !text-[11px]"
                  onClick={() => setShowAllIdf((current) => !current)}
                >
                  {showAllIdf ? "Show fewer" : `Show all ${idf.length}`}
                </button>
              ) : null
            }
          />
          <div className="max-h-[320px] overflow-auto">
            <table className="table">
              <caption>
                idf = log(N / df). The configured threshold decides which terms are removed.
              </caption>
              <thead>
                <tr>
                  <th scope="col">Term</th>
                  <th scope="col" className="text-right">DF</th>
                  <th scope="col" className="text-right">IDF</th>
                  <th scope="col">Decision</th>
                </tr>
              </thead>
              <tbody>
                {visibleIdf.map((row) => (
                  <tr key={row.term}>
                    <td className="mono" dir="auto">{row.term}</td>
                    <td className="mono text-right">{num(row.df)}</td>
                    <td className="mono text-right">{score(row.idf, 4)}</td>
                    <td className={row.removed ? "text-pink" : "text-mint-text"}>
                      {row.removed ? "removed" : "kept"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      ) : null}

      {summary.ml ? <MlPanel ml={summary.ml} /> : null}

      {summary.method === "statistical" && summary.idf_reliable === false ? (
        <InfoNote tone="warn" title="Unreliable IDF">
          Fewer than two documents were available, so document frequency cannot be estimated. The
          method falls back rather than inventing a threshold.
        </InfoNote>
      ) : null}

      <WarningList warnings={warnings.map((warning) => ({ message: warning.message, stage: warning.stage }))} />
    </div>
  );
}

function MlPanel({ ml }: { ml: Record<string, unknown> }) {
  const value = (key: string): string => {
    const raw = ml[key];
    if (typeof raw === "number") return Number.isInteger(raw) ? num(raw) : raw.toFixed(4);
    if (typeof raw === "string") return raw;
    return "—";
  };

  return (
    <Panel>
      <PanelHead title="ML stopword model" meta="silver-label classroom demo" />
      <div className="grid gap-2 p-3 sm:grid-cols-2 lg:grid-cols-4">
        <Stat label="CV accuracy" value={value("cv_accuracy")} tone="yellow" />
        <Stat label="Threshold" value={value("threshold")} />
        <Stat label="Training size" value={value("training_size")} />
        <Stat label="Pos / neg" value={`${value("positives")} / ${value("negatives")}`} />
      </div>
      <div className="px-3 pb-3">
        <InfoNote tone="warn" title="Read this before quoting the number">
          {value("protocol")}. {value("note")}
        </InfoNote>
      </div>
    </Panel>
  );
}
