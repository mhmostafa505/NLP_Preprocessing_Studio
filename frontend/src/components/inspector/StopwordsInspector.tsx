import { ChipInput } from "../ui/ChipInput";
import { FieldGroup, RangeField, SelectField, ToggleField } from "../ui/Field";
import type { StopwordOptions } from "../../types";
import {
  DOMAIN_OPTIONS,
  STOPWORD_METHOD_OPTIONS,
  type StopwordPatch,
} from "./options";

export function StopwordsInspector({
  value,
  onChange,
}: {
  value: StopwordOptions;
  onChange: (patch: StopwordPatch) => void;
}) {
  const statistical = value.method === "statistical" || value.method === "hybrid";

  return (
    <div>
      <FieldGroup title="Method">
        <SelectField
          label="Stopword method"
          hint="Hybrid unions dictionary, domain, statistical and ML hits."
          value={value.method}
          options={STOPWORD_METHOD_OPTIONS}
          onChange={(method) => onChange({ method })}
        />
        <SelectField
          label="Domain list"
          hint="Used by the domain and hybrid methods."
          value={value.domain}
          options={DOMAIN_OPTIONS}
          onChange={(domain) => onChange({ domain })}
        />
      </FieldGroup>

      <FieldGroup title="Guards">
        <ToggleField
          label="Keep negation words"
          hint="not, no, never · نه، هیچ، بدون"
          checked={value.keep_negations}
          onChange={(keep_negations) => onChange({ keep_negations })}
        />
        <ToggleField
          label="Keep interrogatives"
          hint="why, how · چرا، چگونه"
          checked={value.keep_interrogatives}
          onChange={(keep_interrogatives) => onChange({ keep_interrogatives })}
        />
      </FieldGroup>

      {statistical ? (
        <FieldGroup title="Statistical cut-off">
          <RangeField
            label="IDF threshold"
            hint="Terms below this value are treated as stopwords."
            value={value.idf_threshold}
            min={0}
            max={2}
            step={0.05}
            display={(current) => current.toFixed(2)}
            onChange={(idf_threshold) => onChange({ idf_threshold })}
          />
          <RangeField
            label="Minimum document frequency"
            hint="Share of documents that must contain a term before it is removed."
            value={value.min_frequency}
            min={0}
            max={1}
            step={0.05}
            display={(current) => `${(current * 100).toFixed(0)}%`}
            onChange={(min_frequency) => onChange({ min_frequency })}
          />
        </FieldGroup>
      ) : null}

      <FieldGroup title="Custom list">
        <div className="py-2">
          <ChipInput
            value={value.custom}
            onChange={(custom) => onChange({ custom })}
            placeholder="Add a stopword and press Enter"
            ariaLabel="Custom stopwords"
          />
          <p className="mt-1.5 mb-0 text-[10px] leading-relaxed text-faint">
            Custom terms are removed in addition to the selected method, and the audit shows
            “custom” as their reason.
          </p>
        </div>
      </FieldGroup>
    </div>
  );
}
