import { FieldGroup, NumberField, SelectField, ToggleField } from "../ui/Field";
import type { TokenizationOptions } from "../../types";
import {
  SPLIT_ZWNJ_OPTIONS,
  TOKENIZER_OPTIONS,
  type TokenizationPatch,
} from "./options";

export function TokenizationInspector({
  value,
  onChange,
}: {
  value: TokenizationOptions;
  onChange: (patch: TokenizationPatch) => void;
}) {
  return (
    <div>
      <FieldGroup title="Method">
        <SelectField
          label="Tokenizer"
          hint="Auto uses Hazm for Persian and NLTK for English."
          value={value.method}
          options={TOKENIZER_OPTIONS}
          onChange={(method) => onChange({ method })}
        />
        <SelectField
          label="ZWNJ"
          hint="Keep preserves Persian compounds."
          value={value.zwnj}
          options={SPLIT_ZWNJ_OPTIONS}
          onChange={(zwnj) => onChange({ zwnj })}
        />
        <ToggleField
          label="Split sentences"
          checked={value.split_sentences}
          onChange={(split_sentences) => onChange({ split_sentences })}
        />
        <ToggleField
          label="Keep punctuation tokens"
          checked={value.keep_punctuation}
          onChange={(keep_punctuation) => onChange({ keep_punctuation })}
        />
        <NumberField
          label="Minimum token length"
          hint="Applied after tokenization."
          value={value.min_token_length}
          min={1}
          max={10}
          onChange={(min_token_length) => onChange({ min_token_length })}
        />
      </FieldGroup>

      <details className="mt-4" open={value.chunk_size > 0}>
        <summary className="cursor-pointer text-[11px] text-faint hover:text-muted">
          Chunking
        </summary>
        <div className="mt-1">
          <FieldGroup title="Token windows">
            <NumberField
              label="Chunk size"
              hint="0 disables chunking."
              value={value.chunk_size}
              min={0}
              max={512}
              onChange={(chunk_size) => onChange({ chunk_size })}
            />
            <NumberField
              label="Chunk overlap"
              value={value.chunk_overlap}
              min={0}
              max={256}
              onChange={(chunk_overlap) => onChange({ chunk_overlap })}
            />
          </FieldGroup>
        </div>
      </details>
    </div>
  );
}
