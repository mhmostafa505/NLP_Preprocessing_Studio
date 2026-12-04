import { useMemo, useState } from "react";
import { Search } from "lucide-react";

import { EmptyState } from "../components/ui/EmptyState";
import { Button } from "../components/ui/Button";
import { Heatmap, type HeatmapRow } from "../components/ui/Heatmap";
import { InfoNote, WarningList } from "../components/ui/Notes";
import { Panel, PanelHead } from "../components/ui/Panel";
import { ScoreBar } from "../components/ui/ScoreBar";
import { Stat, StatGrid } from "../components/ui/Stat";
import { TokenChips } from "../components/ui/TokenChips";
import type { AnalysisResult } from "../types";
import { num, pct, score, titleCase } from "../utils/format";
import { documentLabel } from "./helpers";
import { StageHeader } from "./StageHeader";
import { STAGE_MAP } from "./meta";

export function VectorsStage({
  result,
  query,
  onQueryChange,
  onRun,
  running,
}: {
  result: AnalysisResult;
  query: string;
  onQueryChange: (query: string) => void;
  onRun: () => void;
  running: boolean;
}) {
  const vectorization = result.vectorization;
  const [selected, setSelected] = useState(0);

  const labelFor = (index: number) => {
    const document = result.documents.find((item) => item.index === index);
    return document ? documentLabel(document, result.corpus.source) : `Document ${index + 1}`;
  };

  const heatmap = useMemo(() => {
    if (!vectorization) return { terms: [] as string[], rows: [] as HeatmapRow[] };

    if (vectorization.term_matrix_terms.length && vectorization.term_matrix.length) {
      return {
        terms: vectorization.term_matrix_terms,
        rows: vectorization.term_matrix.map((entry) => ({
          label: labelFor(entry.document),
          weights: entry.weights,
        })),
      };
    }

    // Fallback for an older cached response: the values may be incomplete,
    // but the panel still renders instead of disappearing.
    const terms = vectorization.top_terms.slice(0, 12).map((term) => term.term);
    const rows = vectorization.documents_top_terms.map((entry) => {
      const weights = new Map(entry.terms.map((term) => [term.term, term.weight]));
      return {
        label: labelFor(entry.document),
        weights: terms.map((term) => weights.get(term) ?? 0),
      };
    });
    return { terms, rows };
  }, [vectorization, result.documents, result.corpus.source]);

  if (!vectorization) {
    return (
      <EmptyState
        title="No vector representation"
        hint="Run the analysis with at least one token to build BoW or TF-IDF vectors."
      />
    );
  }

  const maxWeight = Math.max(0.0001, ...vectorization.top_terms.map((term) => term.weight));
  const nonZero = Math.round(
    vectorization.matrix_shape[0] * vectorization.matrix_shape[1] * (1 - vectorization.sparsity),
  );
  const matrix = result.similarity?.stats.matrix_preview ?? [];
  const warnings = [...vectorization.warnings, ...(result.similarity?.warnings ?? [])];
  const isTfidf = vectorization.method === "tfidf";
  const selectedRow =
    vectorization.term_matrix.find((row) => row.document === selected) ??
    vectorization.term_matrix[0] ??
    null;
  const selectedDocument = result.documents.find((document) => document.index === selected);
  const selectedMax = Math.max(0.0001, ...(selectedRow?.weights ?? [0]));
  const documentCount = vectorization.documents;

  return (
    <div className="space-y-4">
      <StageHeader
        meta={STAGE_MAP.vectors}
        note={`${titleCase(vectorization.method)} · ${vectorization.documents} documents · n-grams ${vectorization.ngram_range[0]}–${vectorization.ngram_range[1]} · ${vectorization.corpus_source === "sentences" ? "sentences used as documents" : "input texts used as documents"}`}
      />

      <StatGrid>
        <Stat label="Documents" value={num(vectorization.documents)} tone="sky" />
        <Stat label="Vocabulary" value={num(vectorization.vocabulary_size)} tone="mint" />
        <Stat label="Matrix" value={`${vectorization.matrix_shape[0]} × ${vectorization.matrix_shape[1]}`} />
        <Stat label="Sparsity" value={pct(vectorization.sparsity, 1)} />
        <Stat label="Non-zero cells" value={num(nonZero)} tone="yellow" />
        <Stat label="N-gram range" value={`${vectorization.ngram_range[0]}–${vectorization.ngram_range[1]}`} />
        <Stat label="Weighting" value={titleCase(vectorization.method)} tone="pink" />
        <Stat label="Source" value={vectorization.corpus_source === "sentences" ? "sentences" : "texts"} />
      </StatGrid>

      <Panel>
        <PanelHead
          title="Top terms"
          meta={`${vectorization.top_terms.length} ranked by summed weight${isTfidf ? " · IDF shown" : ""}`}
        />
        <div className="overflow-x-auto">
          <table className="table">
            <caption>
              Terms are ranked by the sum of their weights across all documents. DF counts the
              documents that contain the term.
            </caption>
            <thead>
              <tr>
                <th scope="col">Term</th>
                <th scope="col">Weight</th>
                <th scope="col" className="text-right">DF</th>
                {isTfidf ? <th scope="col" className="text-right">IDF</th> : null}
              </tr>
            </thead>
            <tbody>
              {vectorization.top_terms.slice(0, 12).map((term) => (
                <tr key={term.term}>
                  <td className="mono" dir="auto" title={term.term}>
                    {term.term}
                  </td>
                  <td>
                    <div className="flex items-center gap-2">
                      <ScoreBar value={term.weight / maxWeight} className="min-w-[90px] flex-1" />
                      <span className="mono w-12 flex-none text-right text-[11px] text-muted">
                        {score(term.weight, 3)}
                      </span>
                    </div>
                  </td>
                  <td className="mono text-right">{num(term.df)}</td>
                  {isTfidf ? (
                    <td className="mono text-right">{term.idf === undefined ? "—" : score(term.idf, 3)}</td>
                  ) : null}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {vectorization.weight_note ? (
          <div className="border-t border-line px-3 py-2 text-[11px] text-faint">
            {vectorization.weight_note}
          </div>
        ) : null}
      </Panel>

      <Panel>
        <PanelHead
          title="Document × term weights"
          meta={`${heatmap.rows.length} of ${documentCount} documents · ${heatmap.terms.length} terms`}
        />
        <div className="p-3">
          <Heatmap terms={heatmap.terms} rows={heatmap.rows} />
          {vectorization.term_matrix_truncated ? (
            <p className="mt-2 mb-0 text-[11px] text-faint">
              The matrix preview is limited to the first 20 documents; totals above still use every
              document.
            </p>
          ) : null}
        </div>
      </Panel>

      {selectedRow ? (
        <Panel>
          <PanelHead
            title="One document vector"
            meta={`${selectedDocument ? selectedDocument.tokens.length : 0} kept tokens`}
            actions={
              <select
                className="select !h-7 !w-auto max-w-[240px] !text-[11px]"
                value={selectedRow.document}
                aria-label="Document to inspect as a vector"
                onChange={(event) => setSelected(Number(event.target.value))}
              >
                {vectorization.term_matrix.map((row) => (
                  <option key={row.document} value={row.document}>
                    {labelFor(row.document)}
                  </option>
                ))}
              </select>
            }
          />
          <div className="space-y-2 p-3">
            {heatmap.terms.map((term, index) => {
              const weight = selectedRow.weights[index] ?? 0;
              return (
                <div key={term} className="grid grid-cols-[minmax(90px,190px)_1fr_52px] items-center gap-2">
                  <span className="mono truncate text-[12px] text-text" title={term} dir="auto">
                    {term}
                  </span>
                  <ScoreBar value={weight / selectedMax} tone={weight > 0 ? "mint" : "sky"} />
                  <span className="mono text-right text-[11px] text-muted">{score(weight, 3)}</span>
                </div>
              );
            })}
            <p className="m-0 pt-1 text-[11px] text-faint">
              A zero means the term is absent from this document. TF-IDF rows are L2-normalised, so
              the weights are relative to the document's own length.
            </p>
          </div>
        </Panel>
      ) : null}

      <Panel>
        <PanelHead
          title="Pairwise cosine similarity"
          meta={`${result.similarity?.pairs.length ?? 0} pairs above the cut-off`}
        />
        <div className="p-3">
          {(result.similarity?.pairs.length ?? 0) === 0 ? (
            <p className="m-0 text-[12px] text-faint">
              No document pair shares a feature. Zero-similarity pairs are omitted instead of being
              padded with fake values.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="table">
                <caption>Cosine over {vectorization.method.toUpperCase()} vectors. Shared terms are shown verbatim.</caption>
                <thead>
                  <tr>
                    <th scope="col">Document A</th>
                    <th scope="col">Document B</th>
                    <th scope="col" className="w-[180px]">Score</th>
                    <th scope="col">Shared terms</th>
                  </tr>
                </thead>
                <tbody>
                  {result.similarity?.pairs.map((pair) => {
                    const a = result.documents.find((document) => document.index === pair.document_a);
                    const b = result.documents.find((document) => document.index === pair.document_b);
                    return (
                      <tr key={`${pair.document_a}-${pair.document_b}`}>
                        <td>{a ? documentLabel(a, result.corpus.source) : pair.document_a}</td>
                        <td>{b ? documentLabel(b, result.corpus.source) : pair.document_b}</td>
                        <td>
                          <div className="flex items-center gap-2">
                            <ScoreBar value={pair.score} className="w-[110px]" />
                            <span className="mono text-[11px] text-muted">{score(pair.score)}</span>
                          </div>
                        </td>
                        <td>
                          <span className="flex flex-wrap gap-1">
                            {pair.shared_terms.slice(0, 8).map((term) => (
                              <span key={term} className="mono rounded bg-surface-3 px-1 text-[10px]" dir="auto">
                                {term}
                              </span>
                            ))}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}

          {matrix.length > 0 ? (
            <details className="mt-3">
              <summary className="cursor-pointer text-[11px] text-faint hover:text-muted">
                Similarity matrix preview ({matrix.length} × {matrix[0]?.length ?? 0})
              </summary>
              <div className="mt-2 overflow-x-auto">
                <table className="table w-auto">
                  <caption>
                    Cell (i, j) is the cosine score between document i and document j. The diagonal
                    is 1 because every document is identical to itself.
                  </caption>
                  <thead>
                    <tr>
                      <th scope="col">doc</th>
                      {matrix.map((_, index) => (
                        <th key={index} scope="col" className="text-center">
                          {index + 1}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {matrix.map((row, rowIndex) => (
                      <tr key={rowIndex}>
                        <th scope="row">{rowIndex + 1}</th>
                        {row.map((value, columnIndex) => (
                          <td
                            key={columnIndex}
                            className="mono text-center"
                            style={{
                              background:
                                value > 0
                                  ? `rgba(var(--heat-rgb), ${0.06 + value * 0.35})`
                                  : undefined,
                            }}
                          >
                            {score(value, 2)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
          ) : null}
        </div>
      </Panel>

      <Panel>
        <PanelHead title="Query search" meta={result.search ? `${result.search.stats.matches} matches` : "no query"} />
        <div className="p-3">
          <form
            className="flex flex-wrap gap-2"
            onSubmit={(event) => {
              event.preventDefault();
              onRun();
            }}
          >
            <div className="relative min-w-[200px] flex-1">
              <Search size={13} className="pointer-events-none absolute top-1/2 left-2.5 -translate-y-1/2 text-faint" />
              <input
                className="input !h-8 pl-7"
                value={query}
                dir="auto"
                placeholder="Type a word or phrase, then search"
                aria-label="Search query"
                onChange={(event) => onQueryChange(event.target.value)}
              />
            </div>
            <Button type="submit" loading={running} disabled={!query.trim()}>
              Search
            </Button>
          </form>

          {result.search ? (
            <div className="mt-3 space-y-3">
              <div className="flex flex-wrap items-center gap-2 text-[11px] text-faint">
                <span>Query tokens</span>
                <TokenChips tokens={result.search.tokens} emptyLabel="empty after preprocessing" />
              </div>

              {result.search.results.length === 0 ? (
                <InfoNote tone="warn" title="No lexical match">
                  {result.search.warnings[0] ??
                    "The query shares no features with the current documents. Try a term that appears in the kept tokens above."}
                </InfoNote>
              ) : (
                <div className="overflow-x-auto">
                  <table className="table">
                    <caption>Ranked by cosine similarity against the same vector space.</caption>
                    <thead>
                      <tr>
                        <th scope="col">Rank</th>
                        <th scope="col">Document</th>
                        <th scope="col" className="w-[180px]">Score</th>
                        <th scope="col">Matched terms</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.search.results.map((hit, index) => {
                        const document = result.documents.find((item) => item.index === hit.index);
                        return (
                          <tr key={hit.index}>
                            <td className="mono text-faint">{index + 1}</td>
                            <td>{document ? documentLabel(document, result.corpus.source) : hit.index}</td>
                            <td>
                              <div className="flex items-center gap-2">
                                <ScoreBar value={hit.score} tone="sky" className="w-[110px]" />
                                <span className="mono text-[11px] text-muted">{score(hit.score)}</span>
                              </div>
                            </td>
                            <td>
                              <span className="flex flex-wrap gap-1">
                                {hit.matched_terms.map((term) => (
                                  <span key={term} className="mono rounded bg-sky-soft px-1 text-[10px] text-sky-text" dir="auto">
                                    {term}
                                  </span>
                                ))}
                              </span>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          ) : (
            <p className="mt-2 mb-0 text-[11px] text-faint">
              The query goes through the same cleaning, stopword and morphology chain as the
              documents.
            </p>
          )}
        </div>
      </Panel>

      <InfoNote tone="info" title="What this measures">
        Cosine similarity over BoW/TF-IDF measures shared tokens, not meaning. Two sentences with
        opposite meanings but the same words will score high. This is the classical representation
        the course covers; no embeddings or transformers are used.
      </InfoNote>

      <WarningList warnings={warnings} />
    </div>
  );
}
