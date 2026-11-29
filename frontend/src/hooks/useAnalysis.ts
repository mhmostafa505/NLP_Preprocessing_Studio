import { useCallback, useRef, useState } from "react";

import { api } from "../api/client";
import type { AnalysisResult, PipelineOptions } from "../types";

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

export function useAnalysis() {
  const [state, setState] = useState<AnalysisState>({
    result: null,
    status: "idle",
    error: null,
    signature: null,
  });
  const requestId = useRef(0);

  const run = useCallback(
    async (text: string, options: PipelineOptions, query: string) => {
      const id = ++requestId.current;
      setState((current) => ({ ...current, status: "running", error: null }));
      const signature = analysisSignature(text, options, query);

      try {
        const result = await api.analyze({
          text,
          options,
          query: query.trim() || null,
          similarity_top_k: 8,
          search_top_k: 5,
          min_score: 0,
          detail: true,
        });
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

  return { ...state, run };
}
