import { X } from "lucide-react";

import { Button } from "../ui/Button";

export function GettingStarted({
  onOpenGuide,
  onDismiss,
}: {
  onOpenGuide: () => void;
  onDismiss: () => void;
}) {
  return (
    <section className="panel flex flex-wrap items-start gap-3 p-3.5" aria-label="Getting started">
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="rounded-full bg-mint-soft px-2 py-0.5 text-[10px] font-semibold tracking-[0.04em] text-mint-text uppercase">
            Start here
          </span>
          <h2 className="m-0 text-[14px] font-semibold text-text">Three steps to your first result</h2>
        </div>
        <ol className="mt-2 mb-0 flex list-none flex-wrap gap-x-5 gap-y-1 p-0 text-[12.5px] text-muted">
          <li>
            <span className="font-semibold text-text">1.</span> Choose a sample or paste your own text.
          </li>
          <li>
            <span className="font-semibold text-text">2.</span> Press the mint{" "}
            <span className="font-semibold text-text">run</span> button.
          </li>
          <li>
            <span className="font-semibold text-text">3.</span> Read each stage in the bar above.
          </li>
        </ol>
        <p className="mt-1.5 mb-0 text-[12px] text-faint">
          Open <span className="font-medium text-muted">Options</span> to change how the current stage works.
          A dot on the run button means your changes are not applied yet.
        </p>
      </div>
      <div className="flex flex-none items-center gap-1">
        <Button className="!h-8" onClick={onOpenGuide}>
          How to use
        </Button>
        <button
          type="button"
          className="btn btn-ghost btn-icon !h-8 !w-8"
          aria-label="Dismiss getting started"
          title="Dismiss"
          onClick={onDismiss}
        >
          <X size={14} />
        </button>
      </div>
    </section>
  );
}
