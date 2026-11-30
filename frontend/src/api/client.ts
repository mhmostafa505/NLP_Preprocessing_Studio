import type {
  AnalysisResult,
  AnalyzeRequest,
  ClassifyRequest,
  ClassifyResult,
  CorpusRequest,
  OptionsPayload,
  SamplesPayload,
} from "../types";

const BASE = "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${BASE}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers ?? {}),
      },
    });
  } catch {
    throw new Error("Cannot reach the API. Start the backend with `python run.py` and try again.");
  }

  if (!response.ok) {
    let message = `Request failed with status ${response.status}.`;
    try {
      const body = await response.json();
      if (typeof body?.detail === "string") message = body.detail;
      else if (Array.isArray(body?.detail)) {
        message = body.detail
          .map((item: { msg?: string; loc?: string[] }) =>
            [item.loc?.join("."), item.msg].filter(Boolean).join(": "),
          )
          .join("; ");
      }
    } catch {
      /* keep the status message */
    }
    throw new Error(message);
  }

  return (await response.json()) as T;
}

export const api = {
  options: () => request<OptionsPayload>("/options"),
  samples: () => request<SamplesPayload>("/samples"),
  analyze: (body: AnalyzeRequest) =>
    request<AnalysisResult>("/analyze", { method: "POST", body: JSON.stringify(body) }),
  corpus: (body: CorpusRequest) =>
    request<AnalysisResult>("/corpus", { method: "POST", body: JSON.stringify(body) }),
  classify: (body: ClassifyRequest) =>
    request<ClassifyResult>("/classify", { method: "POST", body: JSON.stringify(body) }),
};
