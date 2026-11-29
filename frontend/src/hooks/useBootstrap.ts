import { useCallback, useEffect, useRef, useState } from "react";

import { api } from "../api/client";
import type { OptionsPayload, SamplesPayload } from "../types";

interface BootstrapState {
  options: OptionsPayload | null;
  samples: SamplesPayload | null;
  loading: boolean;
  error: string | null;
}

export function useBootstrap() {
  const [state, setState] = useState<BootstrapState>({
    options: null,
    samples: null,
    loading: true,
    error: null,
  });
  const started = useRef(false);

  const load = useCallback(async () => {
    setState((current) => ({ ...current, loading: true, error: null }));
    try {
      const [options, samples] = await Promise.all([api.options(), api.samples()]);
      setState({ options, samples, loading: false, error: null });
    } catch (error) {
      setState((current) => ({
        ...current,
        loading: false,
        error: error instanceof Error ? error.message : "Failed to load the application.",
      }));
    }
  }, []);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    void load();
  }, [load]);

  return { ...state, reload: load };
}
