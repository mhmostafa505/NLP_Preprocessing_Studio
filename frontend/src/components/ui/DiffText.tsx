import { useMemo } from "react";

import { wordDiff } from "../../utils/diff";
import { showZwnj } from "../../utils/text";

export function DiffText({
  before,
  after,
  mode = "diff",
  markZwnj = false,
}: {
  before: string;
  after: string;
  mode?: "diff" | "after";
  markZwnj?: boolean;
}) {
  const segments = useMemo(() => {
    if (mode === "after") {
      return [{ value: markZwnj ? showZwnj(after) : after, added: false, removed: false }];
    }
    return wordDiff(before, after);
  }, [before, after, mode, markZwnj]);

  if (!after && !before) {
    return <p className="m-0 text-[12px] text-faint">Nothing to show.</p>;
  }

  return (
    <div className="diff-block" dir="auto">
      {segments.map((segment, index) =>
        segment.removed ? (
          <del key={index} className="diff-del">
            {segment.value}
          </del>
        ) : segment.added ? (
          <ins key={index} className="diff-ins">
            {segment.value}
          </ins>
        ) : (
          <span key={index}>{segment.value}</span>
        ),
      )}
    </div>
  );
}
