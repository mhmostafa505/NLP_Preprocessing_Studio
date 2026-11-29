import { ChipInput } from "../ui/ChipInput";
import { FieldGroup, SelectField } from "../ui/Field";
import type { MorphologyOptions } from "../../types";
import {
  EN_POS_OPTIONS,
  EN_STEMMER_OPTIONS,
  FA_BACKEND_OPTIONS,
  MORPH_METHOD_OPTIONS,
  type MorphologyPatch,
} from "./options";

export function MorphologyInspector({
  value,
  onChange,
}: {
  value: MorphologyOptions;
  onChange: (patch: MorphologyPatch) => void;
}) {
  return (
    <div>
      <FieldGroup title="Method">
        <SelectField
          label="Morphology"
          hint="Stemming is crude but fast; lemmatization uses a dictionary."
          value={value.method}
          options={MORPH_METHOD_OPTIONS}
          onChange={(method) => onChange({ method })}
        />
        <SelectField
          label="English stemmer"
          value={value.en_stemmer}
          options={EN_STEMMER_OPTIONS}
          onChange={(en_stemmer) => onChange({ en_stemmer })}
        />
        <SelectField
          label="English lemma POS"
          hint="WordNet needs a part of speech."
          value={value.en_lemma_pos}
          options={EN_POS_OPTIONS}
          onChange={(en_lemma_pos) => onChange({ en_lemma_pos })}
        />
        <SelectField
          label="Persian backend"
          value={value.fa_backend}
          options={FA_BACKEND_OPTIONS}
          onChange={(fa_backend) => onChange({ fa_backend })}
        />
      </FieldGroup>

      <FieldGroup title="Protected terms">
        <div className="py-2">
          <ChipInput
            value={value.protect_terms}
            onChange={(protect_terms) => onChange({ protect_terms })}
            placeholder="Add an acronym or name"
            ariaLabel="Protected terms"
          />
          <p className="mt-1.5 mb-0 text-[10px] leading-relaxed text-faint">
            Protected terms skip morphology entirely. Keep product names, acronyms and proper nouns
            here.
          </p>
        </div>
      </FieldGroup>
    </div>
  );
}
