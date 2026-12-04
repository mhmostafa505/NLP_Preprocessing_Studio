import { useMemo } from "react";

import { score, truncate } from "../../utils/format";
import { directionOf } from "../../utils/text";

export interface HeatmapRow {
  label: string;
  weights: number[];
}

function cellLabel(weight: number): string {
  if (weight <= 0) return "·";
  if (weight < 0.01) return "<.01";
  return weight.toFixed(2).replace(/^0\./, ".");
}

export function Heatmap({ terms, rows }: { terms: string[]; rows: HeatmapRow[] }) {
  const max = useMemo(
    () => Math.max(0.0001, ...rows.flatMap((row) => row.weights)),
    [rows],
  );

  if (terms.length === 0 || rows.length === 0) {
    return <p className="m-0 text-[12px] text-faint">No vocabulary to display.</p>;
  }

  return (
    <div>
      <div className="overflow-x-auto pb-1">
        <div
          className="heatmap"
          style={{
            gridTemplateColumns: `minmax(78px, 132px) repeat(${terms.length}, minmax(38px, 1fr))`,
          }}
          role="table"
          aria-label="Document by term weight heatmap"
        >
          <div className="heatmap-corner" role="columnheader">
            doc ↓ / term →
          </div>
          {terms.map((term) => (
            <div
              key={term}
              className="heatmap-term"
              role="columnheader"
              title={term}
              dir={directionOf(term)}
            >
              <span>{truncate(term, 18)}</span>
            </div>
          ))}
          {rows.map((row, rowIndex) => (
            <div className="contents" key={`${row.label}-${rowIndex}`} role="row">
              <div className="heatmap-label" role="rowheader" title={row.label}>
                {truncate(row.label, 24)}
              </div>
              {row.weights.map((weight, columnIndex) => {
                const alpha = weight <= 0 ? 0 : 0.14 + (weight / max) * 0.7;
                const strong = weight > max * 0.52;
                return (
                  <div
                    key={`${rowIndex}-${columnIndex}`}
                    className="heatmap-cell"
                    role="cell"
                    title={`${row.label} · ${terms[columnIndex]}: ${score(weight, 4)}`}
                    style={{
                      background:
                        weight <= 0 ? "var(--heat-zero)" : `rgba(var(--heat-rgb), ${alpha})`,
                      color: strong ? "var(--heat-ink)" : "var(--muted)",
                    }}
                  >
                    {cellLabel(weight)}
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      </div>
      <div className="mt-2 flex flex-wrap items-center gap-2 text-[10.5px] text-faint">
        <span className="inline-flex items-center gap-1">
          <span
            className="h-2.5 w-20 rounded-full"
            style={{
              background:
                "linear-gradient(90deg, var(--heat-zero), rgba(var(--heat-rgb), 0.85))",
            }}
            aria-hidden="true"
          />
          <span className="mono">0 → {score(max, 2)}</span>
        </span>
        <span>· empty · values are exact matrix weights, not estimates.</span>
      </div>
    </div>
  );
}
