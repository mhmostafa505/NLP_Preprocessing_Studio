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

  return (
    <div
      className="flex min-h-[28px] flex-wrap items-center gap-x-3 gap-y-1 border-b border-line px-4 py-1.5 text-[11px] text-faint"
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
            <span className="mono text-muted">
              {languages.length ? languages.map(detectedLanguageLabel).join(" + ") : "—"}
            </span>
          </span>
          <span className="text-line-strong">/</span>
          <span>
            corpus{" "}
            <span className="mono text-muted">
              {result.corpus.documents} {result.corpus.source === "sentences" ? "sentences" : "texts"}
            </span>
          </span>
          <span className="text-line-strong">/</span>
          <span className="mono">{ms(result.timings_ms.total)}</span>
          <span className="text-line-strong">/</span>
          <span>{num(result.stats.tokens)} tokens</span>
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
