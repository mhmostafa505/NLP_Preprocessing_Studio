import {
  FieldGroup,
  SelectField,
  ToggleField,
} from "../ui/Field";
import type { CleaningOptions, Preset } from "../../types";
import {
  EMOJI_OPTIONS,
  HASHTAG_OPTIONS,
  NUMBER_OPTIONS,
  PRESET_OPTIONS,
  PUNCTUATION_OPTIONS,
  REPLACEMENT_OPTIONS,
  type CleaningPatch,
} from "./options";

export function CleaningInspector({
  value,
  preset,
  onPreset,
  onChange,
}: {
  value: CleaningOptions;
  preset: Preset;
  onPreset: (preset: Preset) => void;
  onChange: (patch: CleaningPatch) => void;
}) {
  return (
    <div>
      <FieldGroup title="Task preset">
        <SelectField
          label="Preset"
          hint="Fills the cleaning policy, then individual controls can override it."
          value={preset}
          options={PRESET_OPTIONS}
          onChange={onPreset}
        />
      </FieldGroup>

      <FieldGroup title="Replacement policy">
        <SelectField
          label="URLs"
          hint="Remove links, keep them, or mark their position."
          value={value.urls}
          options={REPLACEMENT_OPTIONS}
          onChange={(urls) => onChange({ urls })}
        />
        <SelectField
          label="Emails"
          value={value.emails}
          options={REPLACEMENT_OPTIONS}
          onChange={(emails) => onChange({ emails })}
        />
        <SelectField
          label="Mentions"
          value={value.mentions}
          options={REPLACEMENT_OPTIONS}
          onChange={(mentions) => onChange({ mentions })}
        />
        <SelectField
          label="Hashtags"
          value={value.hashtags}
          options={HASHTAG_OPTIONS}
          onChange={(hashtags) => onChange({ hashtags })}
        />
        <SelectField
          label="Emoji"
          hint="Emoji can carry sentiment."
          value={value.emoji}
          options={EMOJI_OPTIONS}
          onChange={(emoji) => onChange({ emoji })}
        />
        <SelectField
          label="Numbers"
          value={value.numbers}
          options={NUMBER_OPTIONS}
          onChange={(numbers) => onChange({ numbers })}
        />
        <SelectField
          label="Punctuation"
          hint="Remove is destructive; sentences are snapshotted first."
          value={value.punctuation}
          options={PUNCTUATION_OPTIONS}
          onChange={(punctuation) => onChange({ punctuation })}
        />
      </FieldGroup>

      <FieldGroup title="Cleanup rules">
        <ToggleField
          label="Collapse repeated punctuation"
          hint="“!!!” becomes “!”"
          checked={value.repeated_punctuation}
          onChange={(repeated_punctuation) => onChange({ repeated_punctuation })}
        />
        <ToggleField
          label="Reduce elongation"
          hint="“sooooo” becomes “soo”"
          checked={value.elongation}
          onChange={(elongation) => onChange({ elongation })}
        />
        <ToggleField
          label="Collapse whitespace"
          checked={value.collapse_whitespace}
          onChange={(collapse_whitespace) => onChange({ collapse_whitespace })}
        />
        <ToggleField
          label="Remove invisible characters"
          hint="Zero-width spaces, BOM, soft hyphens."
          checked={value.invisible}
          onChange={(invisible) => onChange({ invisible })}
        />
      </FieldGroup>

      <details className="mt-4">
        <summary className="cursor-pointer text-[11px] text-faint hover:text-muted">
          Advanced cleaning
        </summary>
        <div className="mt-1">
          <FieldGroup title="Markup">
            <ToggleField label="Strip HTML tags" checked={value.html} onChange={(html) => onChange({ html })} />
            <ToggleField
              label="Decode HTML entities"
              checked={value.unescape_html}
              onChange={(unescape_html) => onChange({ unescape_html })}
            />
            <ToggleField
              label="Remove script/style blocks"
              checked={value.remove_scripts}
              onChange={(remove_scripts) => onChange({ remove_scripts })}
            />
            <ToggleField
              label="Remove retweet prefixes"
              checked={value.retweets}
              onChange={(retweets) => onChange({ retweets })}
            />
          </FieldGroup>
          <FieldGroup title="Privacy and layout">
            <ToggleField
              label="Mask PII"
              hint="Emails, phone numbers, national IDs."
              checked={value.pii}
              onChange={(pii) => onChange({ pii })}
            />
            <ToggleField
              label="Remove control characters"
              checked={value.control_chars}
              onChange={(control_chars) => onChange({ control_chars })}
            />
            <ToggleField
              label="Join broken lines"
              checked={value.join_broken_lines}
              onChange={(join_broken_lines) => onChange({ join_broken_lines })}
            />
          </FieldGroup>
        </div>
      </details>
    </div>
  );
}
