import { diffWords } from "diff";

export interface DiffSegment {
  value: string;
  added: boolean;
  removed: boolean;
}

export function wordDiff(before: string, after: string): DiffSegment[] {
  if (!before && !after) return [];
  if (!before) return [{ value: after, added: true, removed: false }];
  if (!after) return [{ value: before, added: false, removed: true }];

  return diffWords(before, after).map((part) => ({
    value: part.value,
    added: Boolean(part.added),
    removed: Boolean(part.removed),
  }));
}
