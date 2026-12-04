import type { StageId } from "../types";

export interface StageMeta {
  id: StageId;
  index: string;
  name: string;
  short: string;
  purpose: string;
  color: string;
}

export const STAGES: StageMeta[] = [
  {
    id: "cleaning",
    index: "01",
    name: "Cleaning",
    short: "Clean",
    purpose: "Remove noise while keeping a record of what was deleted.",
    color: "var(--sky)",
  },
  {
    id: "normalization",
    index: "02",
    name: "Normalization",
    short: "Normalize",
    purpose: "Unify characters, digits, spacing and word forms before segmentation.",
    color: "var(--mint-text)",
  },
  {
    id: "tokenization",
    index: "03",
    name: "Tokenization",
    short: "Tokenize",
    purpose: "Split sentences and words, then compare tokenizer behaviour.",
    color: "var(--yellow)",
  },
  {
    id: "stopwords",
    index: "04",
    name: "Stopwords",
    short: "Stopwords",
    purpose: "Filter low-information words with visible reasons and guards.",
    color: "var(--pink)",
  },
  {
    id: "morphology",
    index: "05",
    name: "Morphology",
    short: "Morphology",
    purpose: "Compare stemming and lemmatization for Persian and English.",
    color: "var(--sky)",
  },
  {
    id: "vectors",
    index: "06",
    name: "Vectors & Search",
    short: "Vectors",
    purpose: "Represent documents as BoW or TF-IDF and compare them lexically.",
    color: "var(--mint-text)",
  },
  {
    id: "classifier",
    index: "07",
    name: "Classifier",
    short: "Classifier",
    purpose: "Train a small sentiment classifier on the bundled classroom dataset.",
    color: "var(--yellow)",
  },
];

export const STAGE_MAP = Object.fromEntries(STAGES.map((stage) => [stage.id, stage])) as Record<
  StageId,
  StageMeta
>;

export const COURSE_STAGES = STAGES.filter((stage) => stage.id !== "classifier");
