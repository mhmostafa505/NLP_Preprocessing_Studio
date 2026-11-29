import { useMemo } from "react";

import { score, truncate } from "../../utils/format";
import { directionOf } from "../../utils/text";

export interface HeatmapRow {
  label: string;
  weights: number[];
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
    <div className="overflow-x-auto pb-1">
      <div
        className="heatmap"
        style={{ gridTemplateColumns: `minmax(64px, 110px) repeat(${terms.length}, minmax(24px, 1fr))` }}
        role="table"
        aria-label="Document by term weight heatmap"
      >
        <div className="heatmap-corner" role="columnheader">
          doc / term
        </div>
        {terms.map((term) => (
          <div
            key={term}
            className="heatmap-term"
            role="columnheader"
            title={term}
            dir={directionOf(term)}
          >
            <span>{truncate(term, 16)}</span>
          </div>
        ))}
        {rows.map((row, rowIndex) => (
          <div className="contents" key={`${row.label}-${rowIndex}`} role="row">
            <div className="heatmap-label" role="rowheader" dir="auto">
              {truncate(row.label, 22)}
            </div>
            {row.weights.map((weight, columnIndex) => {
              const alpha = weight <= 0 ? 0 : 0.12 + (weight / max) * 0.72;
              return (
                <div
                  key={`${rowIndex}-${columnIndex}`}
                  className="heatmap-cell"
                  role="cell"
                  title={`${row.label} · ${terms[columnIndex]}: ${score(weight)}`}
                  style={{
                    background:
                      weight <= 0
                        ? "var(--heat-zero)"
                        : `rgba(var(--heat-rgb), ${alpha})`,
                  }}
                >
                  <span style={{ color: weight > max * 0.55 ? "var(--heat-ink)" : "transparent" }}>
                    {weight <= 0 ? "" : score(weight, 1).replace("0.", ".")}
                  </span>
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
}
