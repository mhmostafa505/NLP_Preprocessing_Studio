import type { DocumentResult, StageTrace } from "../types";

export function stageTrace(document: DocumentResult, stage: string): StageTrace | null {
  return document.stages.find((trace) => trace.stage === stage) ?? null;
}

export function stageSummary<T>(document: DocumentResult, stage: string): T | null {
  const trace = stageTrace(document, stage);
  return trace ? (trace.summary as T) : null;
}

export function stageDuration(document: DocumentResult, stage: string): number {
  return stageTrace(document, stage)?.duration_ms ?? 0;
}

export function documentLabel(
  document: { index: number; title?: string | null; id?: string | null },
  source: "sentences" | "texts",
): string {
  if (document.title) return document.title;
  if (document.id) return document.id;
  return source === "sentences" ? `Sentence ${document.index + 1}` : `Document ${document.index + 1}`;
}
