import { FieldGroup, NumberField, SelectField, ToggleField } from "../ui/Field";
import type { VectorizationOptions } from "../../types";
import { VECTORIZER_OPTIONS, type VectorizationPatch } from "./options";

export function VectorizationInspector({
  value,
  topN,
  onChange,
  onTopNChange,
}: {
  value: VectorizationOptions;
  topN: number;
  onChange: (patch: VectorizationPatch) => void;
  onTopNChange: (topN: number) => void;
}) {
  return (
    <div>
      <FieldGroup title="Representation">
        <SelectField
          label="Vectorizer"
          value={value.method}
          options={VECTORIZER_OPTIONS}
          onChange={(method) => onChange({ method })}
        />
        <NumberField
          label="Top terms shown"
          hint="Used by tables and the heatmap."
          value={topN}
          min={3}
          max={30}
          onChange={onTopNChange}
        />
      </FieldGroup>

      <FieldGroup title="N-grams">
        <NumberField
          label="Minimum n"
          value={value.ngram_min}
          min={1}
          max={3}
          onChange={(ngram_min) => onChange({ ngram_min })}
        />
        <NumberField
          label="Maximum n"
          value={value.ngram_max}
          min={1}
          max={3}
          onChange={(ngram_max) => onChange({ ngram_max })}
        />
      </FieldGroup>

      <FieldGroup title="Vocabulary limits">
        <NumberField
          label="Minimum document frequency"
          value={value.min_df}
          min={1}
          max={20}
          onChange={(min_df) => onChange({ min_df })}
        />
        <NumberField
          label="Maximum features"
          hint="Vocabulary cap; the server allows 10–50,000."
          value={value.max_features}
          min={10}
          max={50000}
          step={100}
          onChange={(max_features) => onChange({ max_features })}
        />
      </FieldGroup>

      <FieldGroup title="Weighting">
        <ToggleField
          label="Binary counts"
          hint="Presence instead of frequency."
          checked={value.binary}
          onChange={(binary) => onChange({ binary })}
        />
        <ToggleField
          label="Sublinear TF"
          hint="1 + log(tf), for TF-IDF."
          checked={value.sublinear_tf}
          onChange={(sublinear_tf) => onChange({ sublinear_tf })}
        />
        <ToggleField
          label="Lowercase vocabulary"
          checked={value.lowercase}
          onChange={(lowercase) => onChange({ lowercase })}
        />
      </FieldGroup>
    </div>
  );
}
