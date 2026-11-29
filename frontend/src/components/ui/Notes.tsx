import type { ReactNode } from "react";

import { cx } from "../../utils/format";

type NoteTone = "neutral" | "info" | "warn" | "danger" | "mint";

const toneClass: Record<NoteTone, string> = {
  neutral: "note",
  info: "note note-info",
  warn: "note note-warn",
  danger: "note note-danger",
  mint: "note note-mint",
};

export function InfoNote({
  children,
  tone = "neutral",
  title,
}: {
  children: ReactNode;
  tone?: NoteTone;
  title?: string;
}) {
  return (
    <div className={toneClass[tone]} role={tone === "warn" || tone === "danger" ? "note" : undefined}>
      {title ? <span className="label mb-1 block !text-current opacity-70">{title}</span> : null}
      {children}
    </div>
  );
}

export type WarningLike = string | { message: string; stage?: string };

export function WarningList({
  warnings,
  title = "Warnings",
}: {
  warnings: WarningLike[];
  title?: string;
}) {
  if (warnings.length === 0) return null;

  return (
    <div className="note note-warn">
      <span className="label mb-1.5 block !text-yellow">
        {title} · {warnings.length}
      </span>
      <ul className="m-0 list-none space-y-1.5 p-0">
        {warnings.map((warning, index) => {
          const message = typeof warning === "string" ? warning : warning.message;
          const stage = typeof warning === "string" ? undefined : warning.stage;
          return (
            <li key={`${index}-${message.slice(0, 24)}`} className="flex gap-2">
              <span className="mt-[7px] h-1 w-1 flex-none rounded-full bg-yellow" />
              <span className="min-w-0">
                {stage ? <span className="mono mr-1.5 text-[10px] uppercase text-yellow/80">{stage}</span> : null}
                {message}
              </span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

export function InlineWarning({ children }: { children: ReactNode }) {
  return <div className={cx("note note-danger")}>{children}</div>;
}
