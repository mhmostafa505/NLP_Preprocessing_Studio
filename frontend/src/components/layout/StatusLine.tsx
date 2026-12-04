import type { AnalysisResult } from "../../types";
import { ms, num } from "../../utils/format";
import { detectedLanguageLabel } from "../../utils/text";

export function StatusLine({
  result,
  running,
  stale,
  error,
}: {
  result: AnalysisResult | null;
  running: boolean;
  stale: boolean;
  error: string | null;
}) {
  const languages = result ? Object.keys(result.stats.languages) : [];
  const warnings = result
    ? result.warnings.length +
      result.documents.reduce((total, document) => total + document.warnings.length, 0)
    : 0;

  return (
    <div
      className="flex flex-wrap items-center gap-x-3 gap-y-1.5 rounded-md border border-line bg-surface px-3 py-2 text-[12px] text-faint"
      aria-live="polite"
    >
      {running ? (
        <span className="flex items-center gap-1.5 text-mint-text">
          <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-mint" />
          Running the pipeline…
        </span>
      ) : null}

      {result ? (
        <>
          <span>
            language{" "}
            <span className="tnum text-muted">
              {languages.length ? languages.map(detectedLanguageLabel).join(" + ") : "—"}
            </span>
          </span>
          <span className="text-line-strong">/</span>
          <span>
            corpus{" "}
            <span className="tnum text-muted">
              {result.corpus.documents} {result.corpus.source === "sentences" ? "sentences" : "texts"}
            </span>
          </span>
          <span className="text-line-strong">/</span>
          <span className="tnum">{ms(result.timings_ms.total)}</span>
          <span className="text-line-strong">/</span>
          <span className="tnum">{num(result.stats.tokens)} tokens</span>
          {warnings > 0 ? (
            <>
              <span className="text-line-strong">/</span>
              <span className="text-yellow">
                <span className="tnum">{warnings}</span> warnings
              </span>
            </>
          ) : null}
          {stale ? (
            <>
              <span className="text-line-strong">/</span>
              <span className="text-yellow">changes not applied</span>
            </>
          ) : null}
        </>
      ) : !running ? (
        <span>No analysis yet. Pick a sample or type text, then press Analyze.</span>
      ) : null}

      {error ? (
        <>
          <span className="text-line-strong">/</span>
          <span className="text-pink">{error}</span>
        </>
      ) : null}
    </div>
  );
}
