export function ConfusionMatrix({
  labels,
  matrix,
}: {
  labels: string[];
  matrix: number[][];
}) {
  const max = Math.max(1, ...matrix.flat());

  return (
    <div className="overflow-x-auto">
      <table className="table w-auto">
        <caption>
          Rows are the true label, columns the predicted label. Colour intensity is relative to the
          largest cell.
        </caption>
        <thead>
          <tr>
            <th scope="col">true ↓ / pred →</th>
            {labels.map((label) => (
              <th key={label} scope="col">
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, rowIndex) => (
            <tr key={labels[rowIndex] ?? rowIndex}>
              <th scope="row">{labels[rowIndex] ?? rowIndex}</th>
              {row.map((value, columnIndex) => {
                const alpha = value === 0 ? 0 : 0.14 + (value / max) * 0.55;
                const correct = rowIndex === columnIndex;
                return (
                  <td
                    key={`${rowIndex}-${columnIndex}`}
                    className="mono text-center"
                    style={{
                      background:
                        value === 0
                          ? "var(--heat-zero)"
                          : correct
                            ? `rgba(var(--heat-rgb), ${alpha})`
                            : `rgba(var(--error-rgb), ${alpha})`,
                      color: value / max > 0.45 ? "var(--heat-ink)" : undefined,
                    }}
                  >
                    {value}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
