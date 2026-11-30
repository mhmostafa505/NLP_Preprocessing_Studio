import type { DocumentResult } from "../../types";
import { documentLabel } from "../../stages/helpers";
import { detectedLanguageLabel } from "../../utils/text";

export function DocumentPicker({
  documents,
  value,
  onChange,
}: {
  documents: DocumentResult[];
  value: number;
  onChange: (index: number) => void;
}) {
  const index = Math.min(value, documents.length - 1);
  const current = documents[index];
  if (!current) return null;

  return (
    <div className="flex flex-wrap items-center gap-2 rounded-[4px] border border-line bg-surface px-3 py-1.5">
      <span className="label">Inspect</span>
      <select
        className="select !h-7 !w-auto max-w-[300px] !text-[11px]"
        value={index}
        aria-label="Document to inspect"
        onChange={(event) => onChange(Number(event.target.value))}
      >
        {documents.map((document, documentIndex) => (
          <option key={document.id ?? documentIndex} value={documentIndex}>
            {documentLabel(document, "texts")} · {document.language.toUpperCase()}
          </option>
        ))}
      </select>
      <span className="text-[10px] text-faint">
        {detectedLanguageLabel(current.language)} · {current.tokens.length} tokens ·{" "}
        {current.sentences.length} sentences
      </span>
    </div>
  );
}
