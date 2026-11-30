import type { CorpusDocumentInput, CorpusDraft } from "../types";

let fallbackCounter = 0;

export function newCorpusDraft(text = "", title = ""): CorpusDraft {
  let key: string;
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    key = crypto.randomUUID();
  } else {
    fallbackCounter += 1;
    key = `doc-${Date.now()}-${fallbackCounter}`;
  }
  return { key, title, text };
}

/** Drop blank rows and map the editor model to the API payload. */
export function toCorpusDocuments(drafts: CorpusDraft[]): CorpusDocumentInput[] {
  return drafts
    .filter((draft) => draft.text.trim().length > 0)
    .map((draft) => ({
      id: draft.key,
      title: draft.title.trim() || null,
      text: draft.text,
    }));
}
