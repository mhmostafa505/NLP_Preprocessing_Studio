import { cx } from "../../utils/format";

export function MetricCard({
  label,
  value,
  sub,
  tone = "mint",
}: {
  label: string;
  value: string;
  sub?: string;
  tone?: "mint" | "sky" | "yellow" | "pink" | "neutral";
}) {
  const toneText: Record<NonNullable<typeof tone>, string> = {
    mint: "text-mint-text",
    sky: "text-sky-text",
    yellow: "text-yellow",
    pink: "text-pink",
    neutral: "text-text",
  };

  return (
    <div className="panel px-3 py-2.5">
      <div className="label mb-1">{label}</div>
      <div className={cx("mono text-[22px] leading-none", toneText[tone])}>{value}</div>
      {sub ? <div className="mt-1.5 text-[11px] leading-snug text-faint">{sub}</div> : null}
    </div>
  );
}
