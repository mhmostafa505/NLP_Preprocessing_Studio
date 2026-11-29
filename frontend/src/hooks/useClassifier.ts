import { useCallback, useRef, useState } from "react";

import { api } from "../api/client";
import type { ClassifyResult, PipelineOptions } from "../types";
import type { RunStatus } from "./useAnalysis";

interface ClassifierState {
  result: ClassifyResult | null;
  status: RunStatus;
  error: string | null;
  signature: string | null;
}

export function classifierSignature(language: "fa" | "en", options: PipelineOptions): string {
  return JSON.stringify([language, options]);
}

export function useClassifier() {
  const [state, setState] = useState<ClassifierState>({
    result: null,
    status: "idle",
    error: null,
    signature: null,
  });
  const requestId = useRef(0);

  const run = useCallback(async (language: "fa" | "en", options: PipelineOptions) => {
    const id = ++requestId.current;
    const signature = classifierSignature(language, options);
    setState((current) => ({ ...current, status: "running", error: null, signature }));

    try {
      const result = await api.classify({ language, options });
      if (id !== requestId.current) return;
      setState({ result, status: "success", error: null, signature });
    } catch (error) {
      if (id !== requestId.current) return;
      setState((current) => ({
        ...current,
        status: "error",
        error: error instanceof Error ? error.message : "Classification failed.",
      }));
    }
  }, []);

  return { ...state, run };
}
