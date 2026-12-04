import { CircleHelp, RotateCcw, X } from "lucide-react";

import type {
  ClassifierOptions,
  CleaningOptions,
  MorphologyOptions,
  NormalizationOptions,
  PipelineOptions,
  Preset,
  StageId,
  StopwordOptions,
  TokenizationOptions,
  VectorizationOptions,
} from "../../types";
import { Button } from "../ui/Button";
import { CleaningInspector } from "../inspector/CleaningInspector";
import { ClassifierInspector } from "../inspector/ClassifierInspector";
import { MorphologyInspector } from "../inspector/MorphologyInspector";
import { NormalizationInspector } from "../inspector/NormalizationInspector";
import { StopwordsInspector } from "../inspector/StopwordsInspector";
import { TokenizationInspector } from "../inspector/TokenizationInspector";
import { VectorizationInspector } from "../inspector/VectorizationInspector";
import { STAGE_MAP } from "../../stages/meta";

interface InspectorProps {
  stage: StageId;
  options: PipelineOptions;
  running: boolean;
  disabled: boolean;
  onCleaning: (patch: Partial<CleaningOptions>) => void;
  onNormalization: (patch: Partial<NormalizationOptions>) => void;
  onTokenization: (patch: Partial<TokenizationOptions>) => void;
  onStopwords: (patch: Partial<StopwordOptions>) => void;
  onMorphology: (patch: Partial<MorphologyOptions>) => void;
  onVectorization: (patch: Partial<VectorizationOptions>) => void;
  onClassification: (patch: Partial<ClassifierOptions>) => void;
  onTopN: (topN: number) => void;
  onPreset: (preset: Preset) => void;
  onReset: () => void;
  onRun: () => void;
  onHelp: () => void;
  onClose?: () => void;
}

export function Inspector({
  stage,
  options,
  running,
  disabled,
  onCleaning,
  onNormalization,
  onTokenization,
  onStopwords,
  onMorphology,
  onVectorization,
  onClassification,
  onTopN,
  onPreset,
  onReset,
  onRun,
  onHelp,
  onClose,
}: InspectorProps) {
  const meta = STAGE_MAP[stage];
  const isClassifier = stage === "classifier";

  return (
    <aside className="flex h-full min-h-0 flex-col bg-surface" aria-label="Stage options">
      <div className="flex items-start justify-between gap-2 border-b border-line px-3.5 py-3">
        <div className="min-w-0">
          <div className="label">Stage options</div>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="tnum text-[11px]" style={{ color: meta.color }}>
              {meta.index}
            </span>
            <span className="truncate text-[13px] font-medium text-text">{meta.name}</span>
          </div>
        </div>
        <div className="flex flex-none items-center gap-1">
          <button
            type="button"
            className="btn btn-ghost btn-icon"
            aria-label="Reset all options to defaults"
            title="Reset all options to defaults"
            onClick={onReset}
          >
            <RotateCcw size={13} />
          </button>
          {onClose ? (
            <button
              type="button"
              className="btn btn-ghost btn-icon"
              aria-label="Close options"
              onClick={onClose}
            >
              <X size={14} />
            </button>
          ) : null}
        </div>
      </div>

      <div className="scroll-area min-h-0 flex-1 px-3.5 py-2">
        {stage === "cleaning" ? (
          <CleaningInspector
            value={options.cleaning}
            preset={options.preset}
            onPreset={onPreset}
            onChange={onCleaning}
          />
        ) : null}
        {stage === "normalization" ? (
          <NormalizationInspector value={options.normalization} onChange={onNormalization} />
        ) : null}
        {stage === "tokenization" ? (
          <TokenizationInspector value={options.tokenization} onChange={onTokenization} />
        ) : null}
        {stage === "stopwords" ? (
          <StopwordsInspector value={options.stopwords} onChange={onStopwords} />
        ) : null}
        {stage === "morphology" ? (
          <MorphologyInspector value={options.morphology} onChange={onMorphology} />
        ) : null}
        {stage === "vectors" ? (
          <VectorizationInspector
            value={options.vectorization}
            topN={options.top_n}
            onChange={onVectorization}
            onTopNChange={onTopN}
          />
        ) : null}
        {stage === "classifier" ? (
          <ClassifierInspector value={options.classification} onChange={onClassification} />
        ) : null}
      </div>

      <div className="border-t border-line p-3">
        <Button variant="primary" className="w-full" loading={running} disabled={disabled} onClick={onRun}>
          {isClassifier ? (running ? "Training…" : "Train & evaluate") : running ? "Analyzing…" : "Apply & analyze"}
        </Button>
        <p className="mt-2 mb-0 text-center text-[11px] leading-relaxed text-faint">
          {disabled
            ? "Add some text or pick a sample to enable the run."
            : isClassifier
              ? "Runs the bundled dataset through the full pipeline."
              : "Changes apply on the next run; the current result stays visible."}
        </p>
        <button
          type="button"
          className="mx-auto mt-2 flex items-center gap-1.5 text-[11px] text-faint hover:text-text"
          onClick={onHelp}
        >
          <CircleHelp size={12} />
          How to use this studio
        </button>
      </div>
    </aside>
  );
}
