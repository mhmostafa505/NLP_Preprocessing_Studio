import { cx } from "../../utils/format";

export function ScoreBar({
  value,
  tone = "mint",
  className,
}: {
  value: number;
  tone?: "mint" | "sky" | "yellow" | "pink";
  className?: string;
}) {
  const width = Math.max(0, Math.min(1, value)) * 100;
  return (
    <div className={cx("bar-track", className)} aria-hidden="true">
      <div
        className="bar-fill"
        style={{
          width: `${width}%`,
          background:
            tone === "mint"
              ? "var(--mint-text)"
              : tone === "sky"
                ? "var(--sky)"
                : tone === "yellow"
                  ? "var(--yellow)"
                  : "var(--pink)",
        }}
      />
    </div>
  );
}
