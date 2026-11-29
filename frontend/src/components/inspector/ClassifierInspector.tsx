import { FieldGroup, NumberField, RangeField, SelectField } from "../ui/Field";
import type { ClassifierOptions } from "../../types";
import {
  CLASSIFIER_OPTIONS,
  CLASS_WEIGHT_OPTIONS,
  type ClassifierPatch,
} from "./options";

export function ClassifierInspector({
  value,
  onChange,
}: {
  value: ClassifierOptions;
  onChange: (patch: ClassifierPatch) => void;
}) {
  return (
    <div>
      <FieldGroup title="Model">
        <SelectField
          label="Classifier"
          value={value.classifier}
          options={CLASSIFIER_OPTIONS}
          onChange={(classifier) => onChange({ classifier })}
        />
        <SelectField
          label="Class weight"
          hint="Balanced compensates for uneven classes."
          value={value.class_weight}
          options={CLASS_WEIGHT_OPTIONS}
          onChange={(class_weight) => onChange({ class_weight })}
        />
      </FieldGroup>

      <FieldGroup title="Evaluation">
        <RangeField
          label="Test split"
          value={value.test_size}
          min={0.1}
          max={0.5}
          step={0.05}
          display={(current) => `${Math.round(current * 100)}%`}
          onChange={(test_size) => onChange({ test_size })}
        />
        <NumberField
          label="CV folds"
          value={value.cv_folds}
          min={2}
          max={10}
          onChange={(cv_folds) => onChange({ cv_folds })}
        />
        <NumberField
          label="Random state"
          hint="Keeps the split reproducible."
          value={value.random_state}
          min={0}
          max={9999}
          onChange={(random_state) => onChange({ random_state })}
        />
      </FieldGroup>

      <p className="mt-3 mb-0 text-[10px] leading-relaxed text-faint">
        The classifier is refitted inside every cross-validation fold. The bundled dataset is a
        teaching aid, not a benchmark.
      </p>
    </div>
  );
}
