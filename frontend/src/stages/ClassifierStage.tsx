import { useMemo } from "react";
import { RotateCw } from "lucide-react";

import { Button, Spinner } from "../components/ui/Button";
import { ConfusionMatrix } from "../components/ui/ConfusionMatrix";
import { EmptyState } from "../components/ui/EmptyState";
import { Segmented } from "../components/ui/Field";
import { InfoNote, WarningList } from "../components/ui/Notes";
import { MetricCard } from "../components/ui/MetricCard";
import { Panel, PanelHead } from "../components/ui/Panel";
import { ScoreBar } from "../components/ui/ScoreBar";
import { Stat, StatGrid } from "../components/ui/Stat";
import type { ClassifyResult, ClassifierOptions, FeatureWeight } from "../types";
import { num, pct, plural, score, titleCase } from "../utils/format";
import { StageHeader } from "./StageHeader";
import { STAGE_MAP } from "./meta";
import type { RunStatus } from "../hooks/useAnalysis";

export function ClassifierStage({
  result,
  status,
  error,
  language,
  onLanguage,
  onRun,
  options,
}: {
  result: ClassifyResult | null;
  status: RunStatus;
  error: string | null;
  language: "fa" | "en";
  onLanguage: (language: "fa" | "en") => void;
  onRun: () => void;
  options: ClassifierOptions;
}) {
  const classification = result?.classification ?? null;
  const running = status === "running";

  const coefficients = useMemo(() => {
    if (!classification) return { positive: [] as FeatureWeight[], negative: [] as FeatureWeight[] };
    const labels = classification.labels;
    const positiveLabel = labels.includes("positive") ? "positive" : labels[0];
    const negativeLabel = labels.includes("negative") ? "negative" : labels[labels.length - 1];
    const group = (label: string) =>
      classification.feature_importance
        .filter((feature) => feature.label === label)
        .sort((a, b) => Math.abs(b.weight) - Math.abs(a.weight))
        .slice(0, 8);
    return { positive: group(positiveLabel), negative: group(negativeLabel) };
  }, [classification]);

  const header = (
    <StageHeader
      meta={STAGE_MAP.classifier}
      note="Applied demo · 120 hand-written short texts · trained and evaluated in the backend"
      actions={
        <div className="flex flex-wrap items-center gap-2">
          <Segmented
            value={language}
            options={[
              { value: "en", label: "English" },
              { value: "fa", label: "Persian" },
            ]}
            onChange={onLanguage}
            label="Classifier dataset language"
          />
          <Button
            icon={<RotateCw size={12} />}
            loading={running}
            onClick={onRun}
            disabled={running}
          >
            {running ? "Training…" : "Re-run"}
          </Button>
        </div>
      }
    />
  );

  if (!classification) {
    return (
      <div className="space-y-4">
        {header}
        {error ? (
          <InfoNote tone="danger" title="Classifier failed">
            <p className="m-0 mb-2">{error}</p>
            <Button onClick={onRun}>Try again</Button>
          </InfoNote>
        ) : running ? (
          <div className="panel flex min-h-[260px] flex-col items-center justify-center gap-3">
            <Spinner size={20} />
            <p className="m-0 text-[12px] text-muted">Training on the bundled dataset…</p>
            <p className="m-0 text-[11px] text-faint">
              The first run may wait for the backend warm-up to finish.
            </p>
          </div>
        ) : (
          <EmptyState
            title="Classifier has not run yet"
            hint="The classifier trains a real scikit-learn pipeline on 60 balanced texts for the selected language."
            action={<Button variant="primary" onClick={onRun}>Run classifier</Button>}
          />
        )}
      </div>
    );
  }

  const metrics = classification.metrics;
  const stats = classification.stats;
  const dataset = result?.dataset;
  const languageSummary = dataset?.summary.find((entry) => entry.language === language);

  return (
    <div className="space-y-4">
      {header}

      <Panel>
        <PanelHead
          title="Dataset"
          meta={`${language.toUpperCase()} · ${num(dataset?.items.length ?? stats.documents)} texts`}
        />
        <div className="grid gap-3 p-3 lg:grid-cols-[1.2fr_1fr]">
          <div className="space-y-2">
            <p className="m-0 text-[12px] leading-relaxed text-muted">
              The bundled corpus is hand-written for this project: 60 English and 60 Persian short
              sentiment texts, balanced 30/30. The verdict clauses are deliberately repeated, which
              makes the task easy. Treat every metric here as a classroom demonstration.
            </p>
            <div className="flex flex-wrap gap-1.5">
              {(languageSummary ? Object.entries(languageSummary.labels) : Object.entries(stats.class_distribution)).map(
                ([label, count]) => (
                  <span key={label} className="chip">
                    {label}
                    <span className="text-faint">×{count}</span>
                  </span>
                ),
              )}
            </div>
            <p className="m-0 text-[11px] leading-relaxed text-faint">
              Pipeline: current vectorizer → {modelLabel(stats.classifier)}
              {stats.class_weight === "balanced" ? " with balanced class weights" : ""}. Refit on
              every run; the vectorizer is part of the model, so no test text leaks into training.
            </p>
          </div>
          <StatGrid className="content-start lg:grid-cols-2">
            <Stat label="Train" value={num(stats.train_size)} />
            <Stat label="Test" value={num(stats.test_size)} />
            <Stat label="Vocabulary" value={num(stats.vocabulary_size)} />
            <Stat label="Classes" value={num(classification.labels.length)} />
          </StatGrid>
        </div>
        {dataset ? (
          <details className="border-t border-line px-3 py-2">
            <summary className="cursor-pointer text-[11px] text-faint hover:text-muted">
              Preview the labelled texts
            </summary>
            <div className="mt-2 max-h-[240px] overflow-auto">
              <table className="table">
                <thead>
                  <tr>
                    <th scope="col">Text</th>
                    <th scope="col">Label</th>
                    <th scope="col">Tokens</th>
                  </tr>
                </thead>
                <tbody>
                  {result?.documents.slice(0, 12).map((document) => (
                    <tr key={document.index}>
                      <td className="max-w-[420px]" dir="auto">{document.text}</td>
                      <td className="mono text-mint-text">{document.label ?? "—"}</td>
                      <td className="max-w-[260px] text-[11px] text-faint" dir="auto">
                        {document.tokens.slice(0, 8).join(" ")}
                        {document.tokens.length > 8 ? " …" : ""}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        ) : null}
      </Panel>

      <div className="grid grid-cols-2 gap-2 lg:grid-cols-4">
        <MetricCard label="Test accuracy" value={pct(metrics.test_accuracy, 1)} sub={`${num(stats.test_size)} held-out texts`} />
        <MetricCard label="Macro F1" value={score(metrics.macro_f1, 3)} sub="Unweighted mean over classes" tone="sky" />
        <MetricCard
          label={`${stats.cv.folds}-fold CV`}
          value={pct(stats.cv.mean_accuracy, 1)}
          sub={`± ${pct(stats.cv.std_accuracy, 1)} across folds`}
          tone="yellow"
        />
        <MetricCard label="Train accuracy" value={pct(metrics.train_accuracy, 1)} sub={`${num(stats.train_size)} training texts`} tone="neutral" />
      </div>

      <div className="grid gap-3 xl:grid-cols-2">
        <Panel>
          <PanelHead title="Per-class metrics" meta={`${classification.labels.length} classes`} />
          <div className="p-3">
            <table className="table">
              <thead>
                <tr>
                  <th scope="col">Class</th>
                  <th scope="col" className="text-right">Precision</th>
                  <th scope="col" className="text-right">Recall</th>
                  <th scope="col" className="text-right">F1</th>
                  <th scope="col" className="text-right">Support</th>
                </tr>
              </thead>
              <tbody>
                {classification.per_class.map((row) => (
                  <tr key={row.label}>
                    <td className="mono">{row.label}</td>
                    <td className="mono text-right">{score(row.precision, 3)}</td>
                    <td className="mono text-right">{score(row.recall, 3)}</td>
                    <td className="mono text-right text-mint-text">{score(row.f1, 3)}</td>
                    <td className="mono text-right">{num(row.support)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>

        <Panel>
          <PanelHead title="Confusion matrix" meta={`${stats.test_size} test texts`} />
          <div className="p-3">
            <ConfusionMatrix labels={classification.labels} matrix={classification.confusion_matrix} />
          </div>
        </Panel>
      </div>

      <div className="grid gap-3 xl:grid-cols-2">
        <CoefficientPanel title="Positive coefficients" features={coefficients.positive} tone="mint" />
        <CoefficientPanel title="Negative coefficients" features={coefficients.negative} tone="pink" />
      </div>

      <Panel>
        <PanelHead
          title="Test predictions"
          meta={`${classification.predictions.length} rows · ${options.class_weight === "balanced" ? "balanced weights" : "no class weights"}`}
        />
        <div className="max-h-[320px] overflow-auto">
          <table className="table">
            <thead>
              <tr>
                <th scope="col">#</th>
                <th scope="col">True</th>
                <th scope="col">Predicted</th>
                <th scope="col">Result</th>
                <th scope="col" className="text-right">Confidence</th>
              </tr>
            </thead>
            <tbody>
              {classification.predictions.map((prediction) => (
                <tr key={prediction.index}>
                  <td className="mono text-faint">{prediction.index}</td>
                  <td className="mono">{prediction.true}</td>
                  <td className="mono">{prediction.predicted}</td>
                  <td className={prediction.correct ? "text-mint-text" : "text-pink"}>
                    {prediction.correct ? "correct" : "wrong"}
                  </td>
                  <td className="mono text-right">
                    {prediction.confidence === null ? "—" : pct(prediction.confidence, 1)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      <InfoNote tone="warn" title="Honest reading">
        {stats.note} Cross-validation refits the vectorizer and classifier inside every fold. A
        perfect score on a tiny, repetitive dataset is not evidence of generalisation.
      </InfoNote>

      <WarningList
        warnings={[
          ...classification.warnings,
          ...(result?.warnings ?? []).map((warning) => ({ message: warning, stage: "classifier" })),
        ]}
        title="Classifier warnings"
      />
    </div>
  );
}

function modelLabel(value: string): string {
  if (value === "LogisticRegression") return "logistic regression";
  if (value === "MultinomialNB") return "naive Bayes";
  return titleCase(value);
}

function CoefficientPanel({
  title,
  features,
  tone,
}: {
  title: string;
  features: FeatureWeight[];
  tone: "mint" | "pink";
}) {
  const max = Math.max(0.0001, ...features.map((feature) => Math.abs(feature.weight)));
  return (
    <Panel>
      <PanelHead title={title} meta={`${features.length} ${plural(features.length, "term")}`} />
      <div className="space-y-2 p-3">
        {features.length === 0 ? (
          <p className="m-0 text-[12px] text-faint">No coefficients available for this class.</p>
        ) : (
          features.map((feature) => (
            <div key={`${feature.label}-${feature.term}`} className="grid grid-cols-[minmax(90px,1fr)_1.4fr_56px] items-center gap-2">
              <span className="mono truncate text-left text-[12px] text-text" title={feature.term} dir="auto">
                {feature.term}
              </span>
              <ScoreBar value={Math.abs(feature.weight) / max} tone={tone} />
              <span className="mono text-right text-[11px] text-muted">{score(feature.weight, 3)}</span>
            </div>
          ))
        )}
      </div>
    </Panel>
  );
}
