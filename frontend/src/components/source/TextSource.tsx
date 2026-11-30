import { Trash2 } from "lucide-react";

import type { Sample, SamplesPayload } from "../../types";
import { cx } from "../../utils/format";
import { isPersianText } from "../../utils/text";

export function TextSource({
  text,
  onTextChange,
  samples,
  activeSampleId,
  onSample,
  onClear,
  limit,
}: {
  text: string;
  onTextChange: (text: string) => void;
  samples: SamplesPayload;
  activeSampleId: string | null;
  onSample: (sample: Sample) => void;
  onClear: () => void;
  limit: number;
}) {
  const activeSample = samples.samples.find((sample) => sample.id === activeSampleId) ?? null;

  return (
    <>
      <div className="px-3 pt-2.5">
        <textarea
          className={cx("textarea", isPersianText(text) && "fa-text")}
          value={text}
          dir="auto"
          rows={5}
          maxLength={limit}
          placeholder="Type Persian or English text, or pick a bundled sample below."
          aria-label="Source text"
          onChange={(event) => onTextChange(event.target.value)}
        />
      </div>
      <div className="flex flex-wrap items-center gap-2 px-3 py-2">
        <select
          className="select !h-7 !w-auto max-w-[240px] !text-[11px]"
          value={activeSampleId ?? ""}
          aria-label="Bundled sample"
          onChange={(event) => {
            const sample = samples.samples.find((item) => item.id === event.target.value);
            if (sample) onSample(sample);
          }}
        >
          <option value="">Choose a sample…</option>
          {samples.samples.map((sample) => (
            <option key={sample.id} value={sample.id}>
              {sample.language.toUpperCase()} · {sample.title}
            </option>
          ))}
        </select>
        {activeSample ? (
          <span className="min-w-0 flex-1 truncate text-[11px] text-faint" dir="auto">
            {activeSample.description}
          </span>
        ) : (
          <span className="min-w-0 flex-1 truncate text-[11px] text-faint">
            {text ? "Custom text" : "No text"}
          </span>
        )}
        <button
          type="button"
          className="btn btn-ghost !h-7 !px-2 !text-[11px]"
          onClick={onClear}
          disabled={!text}
        >
          <Trash2 size={11} />
          Clear
        </button>
      </div>
      {text ? (
        <div className="border-t border-line px-3 py-1.5 text-[10px] text-faint">
          {isPersianText(text)
            ? "Persian content is typeset with Vazirmatn; numbers stay Latin in the interface."
            : "Sentence boundaries become documents when one text is analyzed."}
        </div>
      ) : null}
    </>
  );
}
