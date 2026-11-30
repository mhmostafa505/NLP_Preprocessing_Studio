import { CircleHelp, Play, SlidersHorizontal } from "lucide-react";

import type { LanguageMode, Preset } from "../../types";
import { Button } from "../ui/Button";
import { Segmented } from "../ui/Field";
import { PRESET_OPTIONS } from "../inspector/options";
import { ThemeToggle } from "./ThemeToggle";
import { Wordmark } from "./Wordmark";

export function TopBar({
  language,
  preset,
  running,
  stale,
  disabled,
  onLanguage,
  onPreset,
  onOpenOptions,
  onHelp,
  onRun,
}: {
  language: LanguageMode;
  preset: Preset;
  running: boolean;
  stale: boolean;
  disabled: boolean;
  onLanguage: (language: LanguageMode) => void;
  onPreset: (preset: Preset) => void;
  onOpenOptions: () => void;
  onHelp: () => void;
  onRun: () => void;
}) {
  return (
    <header className="flex h-14 flex-none items-center gap-2 border-b border-line bg-surface px-3 md:gap-3 md:px-4">
      <Wordmark />

      <div className="ml-auto flex items-center gap-1.5 md:gap-2">
        <Segmented
          value={language}
          options={[
            { value: "auto", label: "Auto" },
            { value: "fa", label: "FA" },
            { value: "en", label: "EN" },
          ]}
          onChange={onLanguage}
          label="Input language"
        />

        <label className="hidden items-center gap-1.5 lg:flex">
          <span className="label">Preset</span>
          <select
            className="select !w-[142px]"
            value={preset}
            aria-label="Cleaning preset"
            onChange={(event) => onPreset(event.target.value as Preset)}
          >
            {PRESET_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>

        <button
          type="button"
          className="btn btn-ghost !h-8 !px-2"
          aria-label="Open stage options"
          title="Options for the current stage"
          onClick={onOpenOptions}
        >
          <SlidersHorizontal size={14} />
          <span className="hidden lg:inline">Options</span>
        </button>

        <button
          type="button"
          className="btn btn-ghost !h-8 !px-2 hidden lg:inline-flex"
          aria-label="How to use this studio"
          title="How to use this studio"
          onClick={onHelp}
        >
          <CircleHelp size={15} />
          <span className="hidden xl:inline">How to use</span>
        </button>

        <ThemeToggle />

        <Button
          variant="primary"
          icon={<Play size={12} />}
          loading={running}
          disabled={disabled}
          onClick={onRun}
          aria-label={running ? "Running analysis" : "Run analysis"}
          title={
            disabled
              ? "Add some text first"
              : stale
                ? "Options or text changed since the last run"
                : "Run the pipeline"
          }
        >
          {running ? (
            "Running"
          ) : (
            <>
              <span className="sm:hidden">Run</span>
              <span className="hidden sm:inline">Analyze</span>
            </>
          )}
          {stale && !running ? (
            <span
              className="ml-0.5 h-1.5 w-1.5 rounded-full"
              style={{ background: "var(--on-accent)" }}
              aria-label="Unapplied changes"
            />
          ) : null}
        </Button>
      </div>
    </header>
  );
}
