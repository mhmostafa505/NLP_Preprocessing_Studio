import { EmptyState } from "../components/ui/EmptyState";
import { InfoNote, WarningList } from "../components/ui/Notes";
import { Panel, PanelHead } from "../components/ui/Panel";
import { Stat, StatGrid } from "../components/ui/Stat";
import { TokenChips } from "../components/ui/TokenChips";
import type { DocumentResult, TokenizationSummary } from "../types";
import { ms, num, pct, titleCase } from "../utils/format";
import { directionOf } from "../utils/text";
import { stageDuration, stageSummary } from "./helpers";
import { StageHeader } from "./StageHeader";
import { STAGE_MAP } from "./meta";

export function TokenizationStage({ document }: { document: DocumentResult }) {
  const summary = stageSummary<TokenizationSummary>(document, "tokenization");

  if (!summary) {
    return (
      <EmptyState
        title="No tokenization data"
        hint="Run the analysis to split the normalized text into sentences and tokens."
      />
    );
  }

  const warnings = document.warnings.filter((warning) => warning.stage === "tokenization");

  return (
    <div className="space-y-4">
      <StageHeader
        meta={STAGE_MAP.tokenization}
        note={`${stageDuration(document, "tokenization").toFixed(2)} ms · method ${summary.method} · ${summary.language.toUpperCase()}`}
      />

      <StatGrid>
        <Stat label="Sentences" value={num(summary.sentences)} tone="sky" />
        <Stat label="Tokens" value={num(summary.tokens)} tone="mint" />
        <Stat label="Unique" value={num(summary.unique_tokens)} />
        <Stat label="Type/token" value={pct(summary.type_token_ratio, 1)} />
        <Stat label="Avg length" value={summary.average_token_length.toFixed(2)} />
        <Stat label="Max length" value={num(summary.max_token_length)} />
        <Stat label="ZWNJ tokens" value={num(summary.zwnj_tokens)} />
        <Stat label="Numeric" value={num(summary.numeric_tokens)} />
        <Stat label="Punctuation" value={num(summary.punctuation_characters)} />
        <Stat label="Tokens/sentence" value={summary.tokens_per_sentence.toFixed(1)} />
        <Stat label="Graphemes" value={num(summary.graphemes)} />
        <Stat label="Chunks" value={num(summary.chunks)} />
      </StatGrid>

      <Panel>
        <PanelHead title="Sentences" meta={`${document.sentences.length} segments`} />
        <div className="divide-y divide-line">
          {document.sentences.length === 0 ? (
            <p className="m-0 p-3 text-[12px] text-faint">No sentences were produced.</p>
          ) : (
            document.sentences.map((sentence, index) => (
              <div key={index} className="flex gap-3 px-3 py-2.5">
                <span className="mono mt-0.5 flex-none text-[10px] text-faint">S{index + 1}</span>
                <p
                  className="m-0 min-w-0 text-[14px] leading-relaxed text-text"
                  dir={directionOf(sentence)}
                >
                  {sentence}
                </p>
              </div>
            ))
          )}
        </div>
      </Panel>

      <Panel>
        <PanelHead
          title="Tokens"
          meta={`${document.tokenization_tokens.length} produced by the tokenizer · before stopwords`}
        />
        <div className="p-3">
          <TokenChips tokens={document.tokenization_tokens} emptyLabel="The tokenizer produced no tokens." />
        </div>
      </Panel>

      <Panel>
        <PanelHead
          title="Tokenizer comparison"
          meta={`active: ${summary.method}${summary.comparison_truncated ? " · table truncated" : ""}`}
        />
        <div className="overflow-x-auto">
          <table className="table">
            <caption>
              The same normalized text through each backend. Duration is measured per call and is
              indicative only.
            </caption>
            <thead>
              <tr>
                <th scope="col">Method</th>
                <th scope="col" className="text-right">Tokens</th>
                <th scope="col" className="text-right">Unique</th>
                <th scope="col" className="text-right">Time</th>
                <th scope="col">Sample</th>
              </tr>
            </thead>
            <tbody>
              {summary.comparison.map((row) => {
                const active = row.method === summary.method || row.used === summary.method;
                return (
                  <tr key={row.method} className={active ? "bg-sky-soft" : undefined}>
                    <td>
                      <span className={active ? "text-sky-text" : "text-text"}>{titleCase(row.method)}</span>
                      {row.error ? <span className="ml-1 text-pink">error</span> : null}
                    </td>
                    <td className="mono text-right">{num(row.count)}</td>
                    <td className="mono text-right">{num(row.unique)}</td>
                    <td className="mono text-right">{ms(row.duration_ms)}</td>
                    <td>
                      {row.error ? (
                        <span className="text-pink">{row.error}</span>
                      ) : (
                        <span className="flex flex-wrap gap-1">
                          {row.sample.slice(0, 6).map((token, index) => (
                            <span key={`${token}-${index}`} className="mono rounded bg-surface-3 px-1 text-[11px]" dir="auto">
                              {token}
                            </span>
                          ))}
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </Panel>

      {document.chunks.length > 0 ? (
        <Panel>
          <PanelHead title="Chunk windows" meta={`${document.chunks.length} windows`} />
          <div className="grid gap-2 p-3 md:grid-cols-2">
            {document.chunks.map((chunk, index) => (
              <div key={index} className="rounded border border-line bg-surface-2 p-2">
                <div className="label mb-1">Chunk {index + 1} · {chunk.length} tokens</div>
                <p className="m-0 break-words text-[12px] text-muted" dir="auto">
                  {chunk.join(" ")}
                </p>
              </div>
            ))}
          </div>
        </Panel>
      ) : null}

      {summary.zwnj_tokens > 0 ? (
        <InfoNote tone="info" title="ZWNJ tokens">
          {summary.zwnj_tokens} token(s) contain a zero-width non-joiner. Keeping it preserves
          Persian word identity; splitting it produces more, smaller tokens.
        </InfoNote>
      ) : null}

      <WarningList warnings={warnings.map((warning) => ({ message: warning.message, stage: warning.stage }))} />
    </div>
  );
}
