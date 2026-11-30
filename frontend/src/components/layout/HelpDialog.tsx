import { useEffect } from "react";
import { X } from "lucide-react";

import { STAGES } from "../../stages/meta";

const STEPS = [
  {
    title: "Choose a source",
    body: "Keep Text selected, then pick a bundled sample from the dropdown or paste your own Persian or English text. Switch to Corpus to add several titled documents; Load examples fills in three.",
  },
  {
    title: "Press the run button",
    body: "The first sample runs automatically. Press the mint Analyze button (labeled Run on narrow screens) after you change the text or the options. A small dot on the button means the visible result does not match your current settings.",
  },
  {
    title: "Read the stages in order",
    body: "The numbered bar above the page moves through the pipeline. Each stage shows what changed, what was removed, and which choices caused it. Start at 01 and move right.",
  },
  {
    title: "Open Options when you want a different result",
    body: "The sliders button opens the settings for the current stage. Change them, then press Apply & analyze inside the panel. The reset icon in that panel restores the defaults.",
  },
  {
    title: "Use Vectors and the Classifier last",
    body: "Vectors compares documents by shared words; it is lexical, not semantic search. The Classifier is a small classroom demo trained on the bundled dataset, not a real benchmark.",
  },
];

export function HelpDialog({ onClose }: { onClose: () => void }) {
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-labelledby="help-title"
    >
      <button
        type="button"
        className="absolute inset-0 bg-black/65"
        aria-label="Close the guide"
        onClick={onClose}
      />
      <div className="relative flex max-h-[90vh] w-full max-w-[660px] flex-col overflow-hidden rounded-lg border border-line bg-surface shadow-2xl">
        <div className="flex flex-none items-start justify-between gap-3 border-b border-line px-4 py-3 sm:px-5">
          <div>
            <div className="text-[11px] font-semibold tracking-[0.05em] text-faint uppercase">
              2-minute guide
            </div>
            <h2 id="help-title" className="m-0 mt-0.5 text-[19px] font-semibold text-text">
              How to use the studio
            </h2>
          </div>
          <button
            type="button"
            className="btn btn-ghost btn-icon !h-8 !w-8"
            aria-label="Close the guide"
            onClick={onClose}
          >
            <X size={16} />
          </button>
        </div>

        <div className="scroll-area min-h-0 flex-1 px-4 py-4 text-[13px] leading-relaxed text-muted sm:px-5">
          <ol className="m-0 space-y-3 p-0 list-none">
            {STEPS.map((step, index) => (
              <li key={step.title} className="flex gap-3">
                <span className="mt-0.5 flex h-5 w-5 flex-none items-center justify-center rounded-full bg-mint-soft text-[11px] font-semibold text-mint-text">
                  {index + 1}
                </span>
                <div>
                  <div className="font-semibold text-text">{step.title}</div>
                  <p className="m-0 mt-0.5">{step.body}</p>
                </div>
              </li>
            ))}
          </ol>

          <h3 className="mt-5 mb-2 text-[13px] font-semibold text-text">What the seven screens show</h3>
          <div className="grid gap-1.5 sm:grid-cols-2">
            {STAGES.map((stage) => (
              <div key={stage.id} className="rounded border border-line bg-surface-2 px-2.5 py-2">
                <div className="flex items-center gap-1.5">
                  <span className="tnum text-[10px] font-semibold" style={{ color: stage.color }}>
                    {stage.index}
                  </span>
                  <span className="text-[12px] font-semibold text-text">{stage.name}</span>
                </div>
                <p className="m-0 mt-0.5 text-[11.5px] leading-snug text-faint">{stage.purpose}</p>
              </div>
            ))}
          </div>

          <h3 className="mt-5 mb-1.5 text-[13px] font-semibold text-text">Good to know</h3>
          <ul className="m-0 space-y-1.5 pl-4">
            <li>Corpus mode: use the Inspect picker above a stage to choose which document it shows. Vectors always compares every document.</li>
            <li>The source editor collapses after a run in corpus mode, and on phones; click its header to reopen it.</li>
            <li>The sun and moon button switches theme. The choice is remembered in this browser.</li>
            <li>Warnings are part of the result, not errors. They explain what a choice may have lost.</li>
          </ul>
        </div>

        <div className="flex flex-none justify-end border-t border-line px-4 py-2.5 sm:px-5">
          <button type="button" className="btn btn-primary" onClick={onClose}>
            Got it
          </button>
        </div>
      </div>
    </div>
  );
}
