import { useState } from "react";
import { X } from "lucide-react";

import { directionOf } from "../../utils/text";

export function ChipInput({
  value,
  onChange,
  placeholder = "Add a word…",
  ariaLabel,
}: {
  value: string[];
  onChange: (value: string[]) => void;
  placeholder?: string;
  ariaLabel: string;
}) {
  const [draft, setDraft] = useState("");

  const commit = () => {
    const term = draft.trim();
    if (!term) return;
    if (!value.includes(term)) onChange([...value, term]);
    setDraft("");
  };

  return (
    <div className="w-full">
      <div className="flex flex-wrap gap-1.5">
        {value.map((term) => (
          <span key={term} className="chip" dir={directionOf(term)}>
            {term}
            <button
              type="button"
              className="text-faint hover:text-pink"
              aria-label={`Remove ${term}`}
              onClick={() => onChange(value.filter((item) => item !== term))}
            >
              <X size={11} />
            </button>
          </span>
        ))}
      </div>
      <input
        className="input mt-1.5"
        value={draft}
        placeholder={placeholder}
        aria-label={ariaLabel}
        dir="auto"
        onChange={(event) => setDraft(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter" || event.key === ",") {
            event.preventDefault();
            commit();
          }
          if (event.key === "Backspace" && !draft && value.length > 0) {
            onChange(value.slice(0, -1));
          }
        }}
        onBlur={commit}
      />
    </div>
  );
}
