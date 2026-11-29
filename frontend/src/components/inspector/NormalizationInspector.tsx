import { FieldGroup, SelectField, ToggleField } from "../ui/Field";
import type { NormalizationOptions } from "../../types";
import {
  DIGIT_OPTIONS,
  PUNCT_STYLE_OPTIONS,
  UNICODE_OPTIONS,
  ZWNJ_OPTIONS,
  type NormalizationPatch,
} from "./options";

export function NormalizationInspector({
  value,
  onChange,
}: {
  value: NormalizationOptions;
  onChange: (patch: NormalizationPatch) => void;
}) {
  return (
    <div>
      <FieldGroup title="Characters">
        <SelectField
          label="Unicode form"
          hint="NFKC is the safe default for text mining."
          value={value.unicode_form}
          options={UNICODE_OPTIONS}
          onChange={(unicode_form) => onChange({ unicode_form })}
        />
        <SelectField
          label="Digits"
          value={value.digits}
          options={DIGIT_OPTIONS}
          onChange={(digits) => onChange({ digits })}
        />
        <SelectField
          label="Punctuation style"
          value={value.punctuation_style}
          options={PUNCT_STYLE_OPTIONS}
          onChange={(punctuation_style) => onChange({ punctuation_style })}
        />
        <ToggleField
          label="Arabic → Persian characters"
          hint="ي، ك and related variants."
          checked={value.arabic_to_persian}
          onChange={(arabic_to_persian) => onChange({ arabic_to_persian })}
        />
        <ToggleField
          label="Remove diacritics"
          hint="Harakat and vowel marks."
          checked={value.remove_diacritics}
          onChange={(remove_diacritics) => onChange({ remove_diacritics })}
        />
        <ToggleField
          label="Remove tatweel"
          hint="The elongation character ـ"
          checked={value.remove_tatweel}
          onChange={(remove_tatweel) => onChange({ remove_tatweel })}
        />
        <ToggleField
          label="Collapse repeated characters"
          checked={value.repeated_chars}
          onChange={(repeated_chars) => onChange({ repeated_chars })}
        />
      </FieldGroup>

      <FieldGroup title="Spacing and ZWNJ">
        <SelectField
          label="ZWNJ policy"
          hint="Rules are transparent; Hazm is stronger but opaque."
          value={value.zwnj}
          options={ZWNJ_OPTIONS}
          onChange={(zwnj) => onChange({ zwnj })}
        />
        <ToggleField
          label="Fix spacing"
          checked={value.fix_spacing}
          onChange={(fix_spacing) => onChange({ fix_spacing })}
        />
        <ToggleField
          label="Collapse whitespace"
          checked={value.collapse_whitespace}
          onChange={(collapse_whitespace) => onChange({ collapse_whitespace })}
        />
      </FieldGroup>

      <FieldGroup title="Words">
        <ToggleField
          label="Colloquial mapping"
          hint="“میرم” → “می‌روم”"
          checked={value.colloquial}
          onChange={(colloquial) => onChange({ colloquial })}
        />
        <ToggleField
          label="Lowercase English"
          checked={value.casefold_en}
          onChange={(casefold_en) => onChange({ casefold_en })}
        />
        <ToggleField
          label="Expand English contractions"
          hint="“don't” → “do not”"
          checked={value.expand_contractions_en}
          onChange={(expand_contractions_en) => onChange({ expand_contractions_en })}
        />
      </FieldGroup>

      <details className="mt-4">
        <summary className="cursor-pointer text-[11px] text-faint hover:text-muted">
          Advanced character maps
        </summary>
        <div className="mt-1">
          <FieldGroup title="Persian variants">
            <ToggleField
              label="Map teh marbuta"
              checked={value.map_teh_marbuta}
              onChange={(map_teh_marbuta) => onChange({ map_teh_marbuta })}
            />
            <ToggleField
              label="Map alef variants"
              checked={value.map_alef_variants}
              onChange={(map_alef_variants) => onChange({ map_alef_variants })}
            />
            <ToggleField label="Map waw variants" checked={value.map_waw} onChange={(map_waw) => onChange({ map_waw })} />
          </FieldGroup>
        </div>
      </details>
    </div>
  );
}
