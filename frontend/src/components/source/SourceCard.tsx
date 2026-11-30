import { ChevronDown, ChevronUp, SlidersHorizontal } from "lucide-react";

import type { CorpusDraft, Sample, SamplesPayload } from "../../types";
import { cx } from "../../utils/format";
import { detectedLanguageLabel } from "../../utils/text";
import { Segmented } from "../ui/Field";
import { CorpusSource } from "./CorpusSource";
import { TextSource } from "./TextSource";

export type SourceMode = "text" | "corpus";

export function SourceCard({
  mode,
  onMode,
  text,
  onTextChange,
  corpus,
  onCorpusChange,
  onAddCorpusSample,
  onLoadExamples,
  samples,
  activeSampleId,
  onSample,
  onClear,
  limit,
  detectedLanguage,
  collapsed,
  onToggleCollapsed,
  onOpenOptions,
}: {
  mode: SourceMode;
  onMode: (mode: SourceMode) => void;
  text: string;
  onTextChange: (text: string) => void;
  corpus: CorpusDraft[];
  onCorpusChange: (documents: CorpusDraft[]) => void;
  onAddCorpusSample: (sample: Sample) => void;
  onLoadExamples: () => void;
  samples: SamplesPayload;
  activeSampleId: string | null;
  onSample: (sample: Sample) => void;
  onClear: () => void;
  limit: number;
  detectedLanguage: string | null;
  collapsed: boolean;
  onToggleCollapsed: () => void;
  onOpenOptions: () => void;
}) {
  const activeDocuments = corpus.filter((document) => document.text.trim().length > 0);
  const corpusCharacters = activeDocuments.reduce((total, document) => total + document.text.length, 0);
  const overLimit = mode === "text" && text.length > limit;

  return (
    <section className="panel overflow-hidden" aria-label="Source">
      <div className="panel-head !py-2">
        <div className="flex min-w-0 items-center gap-2">
          <Segmented
            value={mode}
            options={[
              { value: "text", label: "Text" },
              { value: "corpus", label: "Corpus" },
            ]}
            onChange={onMode}
            label="Source mode"
          />
          <span className={cx("mono whitespace-nowrap text-[10px]", overLimit ? "text-pink" : "text-faint")}>
            {mode === "text"
              ? `${text.length.toLocaleString("en-US")} / ${limit.toLocaleString("en-US")}`
              : `${activeDocuments.length} doc${activeDocuments.length === 1 ? "" : "s"} · ${corpusCharacters.toLocaleString("en-US")} ch`}
          </span>
          {mode === "text" && detectedLanguage ? (
            <span className="hidden rounded-full border border-line bg-surface-2 px-1.5 py-[1px] text-[10px] text-muted sm:inline">
              {detectedLanguageLabel(detectedLanguage)}
            </span>
          ) : null}
        </div>
        <div className="flex flex-none items-center gap-1">
          <button
            type="button"
            className="btn btn-ghost !h-7 !px-2 !text-[11px] md:hidden"
            onClick={onOpenOptions}
          >
            <SlidersHorizontal size={12} />
            Options
          </button>
          <button
            type="button"
            className="btn btn-ghost btn-icon !h-7 !w-7"
            aria-label={collapsed ? "Expand source text" : "Collapse source text"}
            onClick={onToggleCollapsed}
          >
            {collapsed ? <ChevronDown size={14} /> : <ChevronUp size={14} />}
          </button>
        </div>
      </div>

      {collapsed ? (
        <button
          type="button"
          className="block w-full truncate px-3.5 py-2.5 text-start text-[12px] text-muted hover:bg-surface-2"
          onClick={onToggleCollapsed}
          dir="auto"
        >
          {mode === "text"
            ? text || "Empty text"
            : `${activeDocuments.length} document${activeDocuments.length === 1 ? "" : "s"} · ${corpusCharacters.toLocaleString("en-US")} characters`}
        </button>
      ) : mode === "text" ? (
        <TextSource
          text={text}
          onTextChange={onTextChange}
          samples={samples}
          activeSampleId={activeSampleId}
          onSample={onSample}
          onClear={onClear}
          limit={limit}
        />
      ) : (
        <CorpusSource
          documents={corpus}
          onChange={onCorpusChange}
          samples={samples}
          onAddSample={onAddCorpusSample}
          onLoadExamples={onLoadExamples}
          limit={limit}
        />
      )}
    </section>
  );
}
