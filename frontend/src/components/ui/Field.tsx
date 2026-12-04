import { useId, type ReactNode } from "react";

import { cx } from "../../utils/format";

export function Field({
  label,
  hint,
  children,
  htmlFor,
  wide = false,
}: {
  label: string;
  hint?: string;
  children: ReactNode;
  htmlFor?: string;
  wide?: boolean;
}) {
  return (
    <div className={cx("field", wide && "flex-col items-stretch gap-2")}>
      <label className="field-label" htmlFor={htmlFor}>
        {label}
        {hint ? <small>{hint}</small> : null}
      </label>
      <div className={cx("flex items-center gap-2", wide ? "w-full" : "flex-none")}>{children}</div>
    </div>
  );
}

export function SelectField<T extends string>({
  label,
  hint,
  value,
  options,
  onChange,
  wide = true,
}: {
  label: string;
  hint?: string;
  value: T;
  options: readonly { value: T; label: string }[];
  onChange: (value: T) => void;
  wide?: boolean;
}) {
  const id = useId();
  return (
    <Field label={label} hint={hint} htmlFor={id} wide={wide}>
      <select
        id={id}
        className="select"
        value={value}
        onChange={(event) => onChange(event.target.value as T)}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </Field>
  );
}

export function NumberField({
  label,
  hint,
  value,
  onChange,
  min,
  max,
  step = 1,
}: {
  label: string;
  hint?: string;
  value: number;
  onChange: (value: number) => void;
  min?: number;
  max?: number;
  step?: number;
}) {
  const id = useId();
  return (
    <Field label={label} hint={hint} htmlFor={id}>
      <input
        id={id}
        className="input !w-[86px] text-center"
        type="number"
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={(event) => {
          const next = Number(event.target.value);
          if (Number.isFinite(next)) onChange(next);
        }}
      />
    </Field>
  );
}

export function TextField({
  label,
  hint,
  value,
  onChange,
  placeholder,
}: {
  label: string;
  hint?: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
}) {
  const id = useId();
  return (
    <Field label={label} hint={hint} htmlFor={id} wide>
      <input
        id={id}
        className="input"
        value={value}
        placeholder={placeholder}
        dir="auto"
        onChange={(event) => onChange(event.target.value)}
      />
    </Field>
  );
}

export function RangeField({
  label,
  hint,
  value,
  onChange,
  min,
  max,
  step,
  display,
}: {
  label: string;
  hint?: string;
  value: number;
  onChange: (value: number) => void;
  min: number;
  max: number;
  step: number;
  display?: (value: number) => string;
}) {
  const id = useId();
  return (
    <div className="field flex-col items-stretch gap-2">
      <div className="flex items-center justify-between gap-3">
        <label className="field-label" htmlFor={id}>
          {label}
          {hint ? <small>{hint}</small> : null}
        </label>
        <span className="mono text-[12px] text-text">{display ? display(value) : value}</span>
      </div>
      <input
        id={id}
        className="range"
        type="range"
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={(event) => onChange(Number(event.target.value))}
      />
    </div>
  );
}

export function ToggleField({
  label,
  hint,
  checked,
  onChange,
}: {
  label: string;
  hint?: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}) {
  return (
    <div className="field">
      <span className="field-label">
        {label}
        {hint ? <small>{hint}</small> : null}
      </span>
      <button
        type="button"
        className="switch"
        role="switch"
        aria-checked={checked}
        aria-label={label}
        data-on={checked}
        onClick={() => onChange(!checked)}
      />
    </div>
  );
}

export function Segmented<T extends string>({
  value,
  options,
  onChange,
  label,
  className,
}: {
  value: T;
  options: readonly { value: T; label: string }[];
  onChange: (value: T) => void;
  label: string;
  className?: string;
}) {
  return (
    <div className={cx("seg", className)} role="group" aria-label={label}>
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          data-active={option.value === value}
          aria-pressed={option.value === value}
          onClick={() => onChange(option.value)}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}

export function FieldGroup({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="mt-4 first:mt-0">
      <div className="label mb-1.5">{title}</div>
      <div className="border-t border-line">{children}</div>
    </div>
  );
}
