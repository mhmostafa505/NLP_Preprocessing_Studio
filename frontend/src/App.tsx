import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { Button } from "./components/ui/Button";
import { EmptyState } from "./components/ui/EmptyState";
import { InfoNote } from "./components/ui/Notes";
import { DocumentPicker } from "./components/layout/DocumentPicker";
import { Inspector } from "./components/layout/Inspector";
import { SourceCard, type SourceMode } from "./components/source/SourceCard";
import { StageRail } from "./components/layout/StageRail";
import { StageTabs } from "./components/layout/StageTabs";
import { StatusLine } from "./components/layout/StatusLine";
import { TopBar } from "./components/layout/TopBar";
import { Wordmark } from "./components/layout/Wordmark";
import { useBootstrap } from "./hooks/useBootstrap";
import { useAnalysis, analysisSignature, corpusSignature } from "./hooks/useAnalysis";
import { useClassifier, classifierSignature } from "./hooks/useClassifier";
import { useMediaQuery } from "./hooks/useMediaQuery";
import { CleaningStage } from "./stages/CleaningStage";
import { ClassifierStage } from "./stages/ClassifierStage";
import { MorphologyStage } from "./stages/MorphologyStage";
import { NormalizationStage } from "./stages/NormalizationStage";
import { StopwordsStage } from "./stages/StopwordsStage";
import { TokenizationStage } from "./stages/TokenizationStage";
import { VectorsStage } from "./stages/VectorsStage";
import type {
  ClassifierOptions,
  CleaningOptions,
  CorpusDraft,
  LanguageMode,
  MorphologyOptions,
  NormalizationOptions,
  PipelineOptions,
  Preset,
  Sample,
  StageId,
  StopwordOptions,
  TokenizationOptions,
  VectorizationOptions,
} from "./types";
import { newCorpusDraft, toCorpusDocuments } from "./utils/corpus";
import { pct } from "./utils/format";

const STAGE_IDS: StageId[] = [
  "cleaning",
  "normalization",
  "tokenization",
  "stopwords",
  "morphology",
  "vectors",
  "classifier",
];

function stageFromUrl(): StageId {
  const value = new URLSearchParams(window.location.search).get("stage");
  return STAGE_IDS.includes(value as StageId) ? (value as StageId) : "cleaning";
}

export default function App() {
  const bootstrap = useBootstrap();
  const analysis = useAnalysis();
  const classifier = useClassifier();
  const isMobile = useMediaQuery("(max-width: 767px)");

  const [options, setOptions] = useState<PipelineOptions | null>(null);
  const [text, setText] = useState("");
  const [query, setQuery] = useState("");
  const [activeSampleId, setActiveSampleId] = useState<string | null>(null);
  const [sourceMode, setSourceMode] = useState<SourceMode>("text");
  const [corpus, setCorpus] = useState<CorpusDraft[]>(() => [newCorpusDraft()]);
  const [selectedDoc, setSelectedDoc] = useState(0);
  const [stage, setStage] = useState<StageId>(stageFromUrl);
  const [collapsed, setCollapsed] = useState(false);
  const [optionsOpen, setOptionsOpen] = useState(false);
  const [classifyLanguage, setClassifyLanguage] = useState<"fa" | "en">("en");
  const initialized = useRef(false);

  useEffect(() => {
    if (!bootstrap.options || !bootstrap.samples || initialized.current) return;
    initialized.current = true;
    const defaults = bootstrap.options.defaults;
    const sample =
      bootstrap.samples.samples.find((item) => item.language === "fa") ??
      bootstrap.samples.samples[0] ??
      null;
    const initialText = sample?.text ?? "";
    setOptions(defaults);
    setText(initialText);
    setActiveSampleId(sample?.id ?? null);
    void analysis.run(initialText, defaults, "");
  }, [bootstrap.options, bootstrap.samples, analysis.run]);

  const languageMode = options?.language ?? null;

  useEffect(() => {
    if (!languageMode) return;
    if (languageMode === "fa" || languageMode === "en") {
      setClassifyLanguage(languageMode);
      return;
    }
    const detected = analysis.result?.documents[0]?.language;
    if (detected === "fa" || detected === "en") setClassifyLanguage(detected);
  }, [languageMode, analysis.result]);

  const corpusInputs = useMemo(() => toCorpusDocuments(corpus), [corpus]);

  const currentSignature = useMemo(
    () =>
      options
        ? sourceMode === "text"
          ? analysisSignature(text, options, query)
          : corpusSignature(corpus, options, query)
        : null,
    [sourceMode, text, corpus, options, query],
  );
  const stale = Boolean(
    analysis.result && currentSignature && currentSignature !== analysis.signature,
  );

  const classifierAutoSignature = useMemo(
    () => (options ? classifierSignature(classifyLanguage, options) : null),
    [classifyLanguage, options],
  );

  useEffect(() => {
    if (stage !== "classifier" || !options || !classifierAutoSignature) return;
    if (classifier.status === "running" || classifier.signature === classifierAutoSignature) return;
    void classifier.run(classifyLanguage, options);
  }, [
    stage,
    options,
    classifyLanguage,
    classifierAutoSignature,
    classifier.status,
    classifier.signature,
    classifier.run,
  ]);

  useEffect(() => {
    if (analysis.status !== "success" || analysis.signature !== currentSignature) return;
    if (isMobile || sourceMode === "corpus") {
      setCollapsed(true);
    }
  }, [
    analysis.status,
    analysis.result,
    analysis.signature,
    currentSignature,
    isMobile,
    sourceMode,
  ]);

  useEffect(() => {
    if (!optionsOpen) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setOptionsOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [optionsOpen]);

  const handleCleaning = useCallback((patch: Partial<CleaningOptions>) => {
    setOptions((current) =>
      current ? { ...current, cleaning: { ...current.cleaning, ...patch } } : current,
    );
  }, []);

  const handleNormalization = useCallback((patch: Partial<NormalizationOptions>) => {
    setOptions((current) =>
      current ? { ...current, normalization: { ...current.normalization, ...patch } } : current,
    );
  }, []);

  const handleTokenization = useCallback((patch: Partial<TokenizationOptions>) => {
    setOptions((current) =>
      current ? { ...current, tokenization: { ...current.tokenization, ...patch } } : current,
    );
  }, []);

  const handleStopwords = useCallback((patch: Partial<StopwordOptions>) => {
    setOptions((current) =>
      current ? { ...current, stopwords: { ...current.stopwords, ...patch } } : current,
    );
  }, []);

  const handleMorphology = useCallback((patch: Partial<MorphologyOptions>) => {
    setOptions((current) =>
      current ? { ...current, morphology: { ...current.morphology, ...patch } } : current,
    );
  }, []);

  const handleVectorization = useCallback((patch: Partial<VectorizationOptions>) => {
    setOptions((current) =>
      current ? { ...current, vectorization: { ...current.vectorization, ...patch } } : current,
    );
  }, []);

  const handleClassification = useCallback((patch: Partial<ClassifierOptions>) => {
    setOptions((current) =>
      current ? { ...current, classification: { ...current.classification, ...patch } } : current,
    );
  }, []);

  const handleTopN = useCallback((top_n: number) => {
    setOptions((current) => (current ? { ...current, top_n } : current));
  }, []);

  const handleLanguage = useCallback((language: LanguageMode) => {
    setOptions((current) => (current ? { ...current, language } : current));
  }, []);

  const handlePreset = useCallback(
    (preset: Preset) => {
      if (!options) return;
      const definition = bootstrap.options?.presets.find((item) => item.name === preset);
      setOptions({
        ...options,
        preset,
        cleaning: definition ? { ...definition.cleaning } : options.cleaning,
      });
    },
    [options, bootstrap.options],
  );

  const handleReset = useCallback(() => {
    if (bootstrap.options) setOptions(bootstrap.options.defaults);
  }, [bootstrap.options]);

  const handleRun = useCallback(() => {
    if (!options) return;
    setOptionsOpen(false);
    if (stage === "classifier") {
      void classifier.run(classifyLanguage, options);
    } else if (sourceMode === "text" && text.trim().length > 0) {
      void analysis.run(text, options, query);
    } else if (sourceMode === "corpus" && corpusInputs.length > 0) {
      setSelectedDoc(0);
      void analysis.runCorpus(corpus, options, query);
    }
  }, [
    options,
    stage,
    classifyLanguage,
    classifier,
    sourceMode,
    corpusInputs.length,
    corpus,
    analysis,
    text,
    query,
  ]);

  const handleSample = useCallback(
    (sample: Sample) => {
      setText(sample.text);
      setActiveSampleId(sample.id);
      setCollapsed(false);
      if (options) void analysis.run(sample.text, options, query);
    },
    [options, analysis, query],
  );

  const handleTextChange = useCallback((value: string) => {
    setText(value);
    setActiveSampleId(null);
    setCollapsed(false);
  }, []);

  const handleClear = useCallback(() => {
    setText("");
    setActiveSampleId(null);
    setCollapsed(false);
  }, []);

  const handleSourceMode = useCallback((mode: SourceMode) => {
    setSourceMode(mode);
    setSelectedDoc(0);
    setCollapsed(false);
  }, []);

  const handleCorpusChange = useCallback((documents: CorpusDraft[]) => {
    setCorpus(documents);
  }, []);

  const handleAddCorpusSample = useCallback((sample: Sample) => {
    setCorpus((current) => {
      const base = current.filter(
        (document) => document.text.trim().length > 0 || document.title.trim().length > 0,
      );
      return [...base, newCorpusDraft(sample.text, sample.title)];
    });
  }, []);

  const handleLoadExamples = useCallback(() => {
    const available = bootstrap.samples?.samples ?? [];
    const examples = ["en-review", "fa-tweet-messy", "mixed-tech"]
      .map((id) => available.find((sample) => sample.id === id))
      .filter((sample): sample is Sample => Boolean(sample));
    if (!examples.length) return;
    setCorpus((current) => {
      const base = current.filter(
        (document) => document.text.trim().length > 0 || document.title.trim().length > 0,
      );
      return [...base, ...examples.map((sample) => newCorpusDraft(sample.text, sample.title))];
    });
  }, [bootstrap.samples]);

  const handleStage = useCallback((next: StageId) => {
    setStage(next);
    setOptionsOpen(false);
    const url = new URL(window.location.href);
    url.searchParams.set("stage", next);
    window.history.replaceState({}, "", url);
  }, []);

  const metrics = useMemo<Record<StageId, string>>(() => {
    const result = analysis.result;
    const document = result?.documents.length
      ? result.documents[Math.min(selectedDoc, result.documents.length - 1)]
      : null;
    const summary = (name: string): Record<string, any> | null =>
      (document?.stages.find((trace) => trace.stage === name)?.summary as Record<string, any>) ??
      null;

    const ruleCount = Object.keys(summary("normalization")?.rules ?? {}).length;
    const termCount = result?.vectorization?.vocabulary_size ?? 0;

    return {
      cleaning: document ? `${document.metrics.cleaned.characters} ch` : "—",
      normalization: summary("normalization")
        ? `${ruleCount} rule${ruleCount === 1 ? "" : "s"}`
        : "—",
      tokenization: result ? `${result.stats.tokens_before_stopwords} tok` : "—",
      stopwords: summary("stopwords") ? `${summary("stopwords")?.removed_count ?? 0} cut` : "—",
      morphology: summary("morphology") ? `${summary("morphology")?.changed_count ?? 0} chg` : "—",
      vectors: result?.vectorization ? `${termCount} term${termCount === 1 ? "" : "s"}` : "—",
      classifier: classifier.result?.classification
        ? pct(classifier.result.classification.metrics.test_accuracy, 0)
        : "demo",
    };
  }, [analysis.result, selectedDoc, classifier.result]);

  const warningCount = analysis.result
    ? analysis.result.warnings.length +
      analysis.result.documents.reduce((total, document) => total + document.warnings.length, 0)
    : 0;

  const running = stage === "classifier" ? classifier.status === "running" : analysis.status === "running";
  const canRun =
    stage === "classifier" ||
    (sourceMode === "text" ? text.trim().length > 0 : corpusInputs.length > 0);

  if (bootstrap.error) {
    return <BootScreen error={bootstrap.error} onRetry={bootstrap.reload} />;
  }
  if (!options || !bootstrap.samples || bootstrap.loading) {
    return <BootScreen error={null} onRetry={bootstrap.reload} />;
  }

  const documents = analysis.result?.documents ?? [];
  const document = documents.length
    ? documents[Math.min(selectedDoc, documents.length - 1)]
    : null;

  const renderStage = () => {
    if (stage === "classifier") {
      return (
        <ClassifierStage
          result={classifier.result}
          status={classifier.status}
          error={classifier.error}
          language={classifyLanguage}
          options={options.classification}
          onLanguage={setClassifyLanguage}
          onRun={() => void classifier.run(classifyLanguage, options)}
        />
      );
    }

    if (stage === "vectors") {
      if (!analysis.result) {
        return (
          <EmptyState
            title="No analysis yet"
            hint={
              sourceMode === "corpus"
                ? "Run the pipeline to build vectors from the documents in your corpus."
                : "Run the pipeline to build vectors from the sentences of your text."
            }
            action={<Button variant="primary" disabled={!canRun} onClick={handleRun}>Run analysis</Button>}
          />
        );
      }
      return (
        <VectorsStage
          result={analysis.result}
          query={query}
          onQueryChange={setQuery}
          onRun={handleRun}
          running={analysis.status === "running"}
        />
      );
    }

    if (!document) {
      return (
        <EmptyState
          title="Nothing to inspect"
          hint={
            sourceMode === "corpus"
              ? "Add at least one document, then run the pipeline."
              : "Type some text or choose a bundled sample, then run the pipeline."
          }
          action={<Button variant="primary" disabled={!canRun} onClick={handleRun}>Run analysis</Button>}
        />
      );
    }

    switch (stage) {
      case "cleaning":
        return <CleaningStage document={document} />;
      case "normalization":
        return <NormalizationStage document={document} />;
      case "tokenization":
        return <TokenizationStage document={document} />;
      case "stopwords":
        return <StopwordsStage document={document} />;
      case "morphology":
        return <MorphologyStage document={document} options={options.morphology} />;
      default:
        return null;
    }
  };

  const renderInspector = (onClose?: () => void) => (
    <Inspector
      stage={stage}
      options={options}
      running={running}
      disabled={!canRun}
      onCleaning={handleCleaning}
      onNormalization={handleNormalization}
      onTokenization={handleTokenization}
      onStopwords={handleStopwords}
      onMorphology={handleMorphology}
      onVectorization={handleVectorization}
      onClassification={handleClassification}
      onTopN={handleTopN}
      onReset={handleReset}
      onRun={handleRun}
      onClose={onClose}
    />
  );

  return (
    <div className="flex h-full min-h-0 flex-col">
      <TopBar
        language={options.language}
        preset={options.preset}
        running={running}
        stale={stale}
        disabled={!canRun}
        onLanguage={handleLanguage}
        onPreset={handlePreset}
        onRun={handleRun}
      />

      <StageTabs active={stage} onSelect={handleStage} />

      <div className="flex min-h-0 flex-1">
        <StageRail
          active={stage}
          metrics={metrics}
          result={analysis.result}
          warnings={warningCount}
          onSelect={handleStage}
        />

        <main className="flex min-w-0 flex-1 flex-col">
          <div className="scroll-area min-h-0 flex-1">
            <div className="mx-auto w-full max-w-[1080px] space-y-3 p-3 md:p-4">
              <SourceCard
                mode={sourceMode}
                onMode={handleSourceMode}
                text={text}
                onTextChange={handleTextChange}
                corpus={corpus}
                onCorpusChange={handleCorpusChange}
                onAddCorpusSample={handleAddCorpusSample}
                onLoadExamples={handleLoadExamples}
                samples={bootstrap.samples}
                activeSampleId={activeSampleId}
                onSample={handleSample}
                onClear={handleClear}
                limit={bootstrap.options?.limits.text_characters ?? 20000}
                detectedLanguage={sourceMode === "text" ? (document?.language ?? null) : null}
                collapsed={collapsed}
                onToggleCollapsed={() => setCollapsed((current) => !current)}
                onOpenOptions={() => setOptionsOpen(true)}
              />

              <StatusLine
                result={analysis.result}
                running={analysis.status === "running"}
                stale={stale}
                error={analysis.error}
              />

              {sourceMode === "corpus" &&
              analysis.result?.corpus.source === "texts" &&
              documents.length > 1 &&
              stage !== "vectors" &&
              stage !== "classifier" ? (
                <DocumentPicker
                  documents={documents}
                  value={selectedDoc}
                  onChange={setSelectedDoc}
                />
              ) : null}

              {analysis.error ? (
                <InfoNote tone="danger" title="Run failed">
                  {analysis.error}
                </InfoNote>
              ) : null}

              <div key={stage} className="fade-in">
                {renderStage()}
              </div>
            </div>
          </div>
        </main>

        <div className="hidden w-[300px] flex-none border-l border-line md:block">
          {renderInspector()}
        </div>
      </div>

      {optionsOpen ? (
        <div className="fixed inset-0 z-40 md:hidden" role="dialog" aria-modal="true" aria-label="Stage options">
          <button
            type="button"
            className="absolute inset-0 bg-black/60"
            aria-label="Close options"
            onClick={() => setOptionsOpen(false)}
          />
          <div className="absolute inset-y-0 right-0 w-[min(340px,92vw)] border-l border-line shadow-2xl">
            {renderInspector(() => setOptionsOpen(false))}
          </div>
        </div>
      ) : null}
    </div>
  );
}

function BootScreen({ error, onRetry }: { error: string | null; onRetry: () => void }) {
  return (
    <div className="flex h-full items-center justify-center p-6">
      <div className="w-full max-w-[380px] space-y-4">
        <Wordmark />
        <div className="panel p-4">
          {error ? (
            <>
              <div className="label mb-1 text-pink">Startup error</div>
              <p className="m-0 text-[12px] leading-relaxed text-muted">{error}</p>
              <Button className="mt-3" onClick={onRetry}>
                Retry
              </Button>
            </>
          ) : (
            <div className="flex items-center gap-3">
              <span className="spinner" style={{ width: 16, height: 16 }} aria-hidden="true" />
              <div>
                <div className="text-[12px] text-text">Loading the studio…</div>
                <div className="text-[11px] text-faint">
                  The backend warms up Hazm and NLTK on first start.
                </div>
              </div>
            </div>
          )}
        </div>
        <div className="flex gap-1" aria-hidden="true">
          <span className="h-[3px] flex-1 rounded-full bg-sky/70" />
          <span className="h-[3px] flex-1 rounded-full bg-mint/70" />
          <span className="h-[3px] flex-1 rounded-full bg-yellow/70" />
          <span className="h-[3px] flex-1 rounded-full bg-pink/70" />
        </div>
      </div>
    </div>
  );
}
