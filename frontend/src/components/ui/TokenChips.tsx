import { useEffect, useState } from "react";

import { cx } from "../../utils/format";
import { isPersianText } from "../../utils/text";

export function TokenChips({
  tokens,
  removed = false,
  max = 140,
  emptyLabel = "No tokens.",
}: {
  tokens: string[];
  removed?: boolean;
  max?: number;
  emptyLabel?: string;
}) {
  const [showAll, setShowAll] = useState(false);

  useEffect(() => {
    setShowAll(false);
  }, [tokens]);

  if (tokens.length === 0) {
    return <p className="m-0 py-2 text-[12px] text-faint">{emptyLabel}</p>;
  }

  const visible = showAll ? tokens : tokens.slice(0, max);

  return (
    <div>
      <div className="flex flex-wrap gap-1.5">
        {visible.map((token, index) => (
          <span
            key={`${token}-${index}`}
            className={cx("chip", removed && "chip-removed", isPersianText(token) && "fa-inline")}
            dir="auto"
            title={removed ? `Removed: ${token}` : token}
          >
            {token}
          </span>
        ))}
      </div>
      {tokens.length > max ? (
        <button
          type="button"
          className="btn btn-ghost mt-2 !h-6 !px-2 !text-[11px]"
          onClick={() => setShowAll((current) => !current)}
        >
          {showAll ? "Show fewer" : `Show all ${tokens.length}`}
        </button>
      ) : null}
    </div>
  );
}
