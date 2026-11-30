import { Library, Plus, Trash2 } from "lucide-react";

import type { CorpusDraft, Sample, SamplesPayload } from "../../types";
import { cx } from "../../utils/format";
import { isPersianText } from "../../utils/text";
import { newCorpusDraft } from "../../utils/corpus";

const MAX_UI_DOCUMENTS = 20;

export function CorpusSource({
  documents,
  onChange,
  samples,
  onAddSample,
  onLoadExamples,
  limit,
}: {
  documents: CorpusDraft[];
  onChange: (documents: CorpusDraft[]) => void;
  samples: SamplesPayload;
  onAddSample: (sample: Sample) => void;
  onLoadExamples: () => void;
  limit: number;
}) {
  const update = (key: string, patch: Partial<CorpusDraft>) => {
    onChange(documents.map((document) => (document.key === key ? { ...document, ...patch } : document)));
  };

  const remove = (key: string) => {
    const next = documents.filter((document) => document.key !== key);
    onChange(next.length ? next : [newCorpusDraft()]);
  };

  return (
    <>
      <div className="scroll-area max-h-[360px] space-y-2 px-3 py-2.5">
        {documents.map((document, index) => (
          <div key={document.key} className="rounded-[4px] border border-line bg-surface-2 p-2">
            <div className="flex items-center gap-1.5">
              <span className="mono w-5 flex-none text-[10px] text-faint">
                {String(index + 1).padStart(2, "0")}
              </span>
              <input
                className="input !h-7 !text-[11px]"
                value={document.title}
                placeholder={`Document ${index + 1} title (optional)`}
                aria-label={`Document ${index + 1} title`}
                onChange={(event) => update(document.key, { title: event.target.value })}
              />
              <span className="mono w-12 flex-none text-right text-[10px] text-faint">
                {document.text.length.toLocaleString("en-US")}
              </span>
              <button
                type="button"
                className="btn btn-ghost btn-icon !h-7 !w-7 flex-none"
                aria-label={`Remove document ${index + 1}`}
                title="Remove document"
                disabled={documents.length === 1}
                onClick={() => remove(document.key)}
              >
                <Trash2 size={12} />
              </button>
            </div>
            <textarea
              className={cx("textarea mt-1.5 !text-[12px]", isPersianText(document.text) && "fa-text")}
              value={document.text}
              dir="auto"
              rows={3}
              maxLength={limit}
              placeholder="Paste one document here…"
              aria-label={`Document ${index + 1} text`}
              onChange={(event) => update(document.key, { text: event.target.value })}
            />
          </div>
        ))}
      </div>

      <div className="flex flex-wrap items-center gap-2 px-3 py-2">
        <select
          className="select !h-7 !w-auto max-w-[220px] !text-[11px]"
          value=""
          aria-label="Add a bundled sample as a document"
          onChange={(event) => {
            const sample = samples.samples.find((item) => item.id === event.target.value);
            if (sample) onAddSample(sample);
          }}
        >
          <option value="">Add a bundled sample…</option>
          {samples.samples.map((sample) => (
            <option key={sample.id} value={sample.id}>
              {sample.language.toUpperCase()} · {sample.title}
            </option>
          ))}
        </select>
        <button
          type="button"
          className="btn btn-ghost !h-7 !px-2 !text-[11px]"
          onClick={onLoadExamples}
          disabled={documents.length > MAX_UI_DOCUMENTS - 3}
          title={
            documents.length > MAX_UI_DOCUMENTS - 3
              ? `Loading examples needs room for three more documents (limit ${MAX_UI_DOCUMENTS})`
              : "Append three bundled documents"
          }
        >
          <Library size={11} />
          Load examples
        </button>
        <button
          type="button"
          className="btn btn-ghost !h-7 !px-2 !text-[11px]"
          onClick={() => onChange([...documents, newCorpusDraft()])}
          disabled={documents.length >= MAX_UI_DOCUMENTS}
          title={documents.length >= MAX_UI_DOCUMENTS ? `The interface is capped at ${MAX_UI_DOCUMENTS} documents` : "Add a blank document"}
        >
          <Plus size={11} />
          Add document
        </button>
        <button
          type="button"
          className="btn btn-ghost !h-7 !px-2 !text-[11px]"
          onClick={() => onChange([newCorpusDraft()])}
          disabled={documents.length === 1 && !documents[0]?.text && !documents[0]?.title}
        >
          <Trash2 size={11} />
          Clear all
        </button>
        <span className="mono ml-auto text-[10px] text-faint">
          {documents.length}/{MAX_UI_DOCUMENTS}
        </span>
      </div>
      <div className="border-t border-line px-3 py-1.5 text-[10px] text-faint">
        Each row is one document; blank rows are ignored. The Vectors stage compares all documents.
      </div>
    </>
  );
}
