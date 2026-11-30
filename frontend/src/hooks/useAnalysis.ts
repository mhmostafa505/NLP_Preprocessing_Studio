import { useCallback, useRef, useState } from "react";

import { api } from "../api/client";
import type { AnalysisResult, CorpusDraft, PipelineOptions } from "../types";
import { toCorpusDocuments } from "../utils/corpus";

export type RunStatus = "idle" | "running" | "success" | "error";

interface AnalysisState {
  result: AnalysisResult | null;
  status: RunStatus;
  error: string | null;
  signature: string | null;
}

export function analysisSignature(
  text: string,
  options: PipelineOptions,
  query: string,
): string {
  return JSON.stringify([text, options, query.trim()]);
}

export function corpusSignature(
  documents: CorpusDraft[],
  options: PipelineOptions,
  query: string,
): string {
  return JSON.stringify([toCorpusDocuments(documents), options, query.trim()]);
}

export function useAnalysis() {
  const [state, setState] = useState<AnalysisState>({
    result: null,
    status: "idle",
    error: null,
    signature: null,
  });
  const requestId = useRef(0);

  const execute = useCallback(
    async (signature: string, request: () => Promise<AnalysisResult>) => {
      const id = ++requestId.current;
      setState((current) => ({ ...current, status: "running", error: null }));

      try {
        const result = await request();
        if (id !== requestId.current) return;
        setState({ result, status: "success", error: null, signature });
      } catch (error) {
        if (id !== requestId.current) return;
        setState((current) => ({
          ...current,
          status: "error",
          error: error instanceof Error ? error.message : "Analysis failed.",
        }));
      }
    },
    [],
  );

  const run = useCallback(
    (text: string, options: PipelineOptions, query: string) =>
      execute(analysisSignature(text, options, query), () =>
        api.analyze({
          text,
          options,
          query: query.trim() || null,
          similarity_top_k: 8,
          search_top_k: 5,
          min_score: 0,
          detail: true,
        }),
      ),
    [execute],
  );

  const runCorpus = useCallback(
    (documents: CorpusDraft[], options: PipelineOptions, query: string) =>
      execute(corpusSignature(documents, options, query), () =>
        api.corpus({
          documents: toCorpusDocuments(documents),
          options,
          query: query.trim() || null,
          similarity_top_k: 8,
          search_top_k: 5,
          min_score: 0,
          detail: true,
        }),
      ),
    [execute],
  );

  return { ...state, run, runCorpus };
}
