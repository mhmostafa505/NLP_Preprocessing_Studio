/* Types mirror the JSON returned by backend/app/api/routes.py. */

export type LanguageMode = "auto" | "fa" | "en";
export type DetectedLanguage = "fa" | "en" | "mixed";
export type Preset = "general" | "sentiment" | "topic" | "ner" | "transformer" | "spam";

export type StageId =
  | "cleaning"
  | "normalization"
  | "tokenization"
  | "stopwords"
  | "morphology"
  | "vectors"
  | "classifier";

export type JsonObject = Record<string, unknown>;

/* -------------------------------------------------------------------------- */
/* Options                                                                     */
/* -------------------------------------------------------------------------- */

export interface CleaningOptions {
  html: boolean;
  unescape_html: boolean;
  remove_scripts: boolean;
  urls: "keep" | "remove" | "placeholder";
  url_placeholder: string;
  emails: "keep" | "remove" | "placeholder";
  email_placeholder: string;
  mentions: "keep" | "remove" | "placeholder";
  mention_placeholder: string;
  hashtags: "keep" | "strip_hash" | "remove";
  emoji: "keep" | "remove" | "label";
  numbers: "keep" | "remove" | "placeholder";
  number_placeholder: string;
  punctuation: "keep" | "normalize" | "remove";
  repeated_punctuation: boolean;
  elongation: boolean;
  invisible: boolean;
  control_chars: boolean;
  pii: boolean;
  retweets: boolean;
  join_broken_lines: boolean;
  collapse_whitespace: boolean;
}

export interface NormalizationOptions {
  unicode_form: "NFC" | "NFD" | "NFKC" | "NFKD";
  arabic_to_persian: boolean;
  map_teh_marbuta: boolean;
  map_alef_variants: boolean;
  map_waw: boolean;
  digits: "keep" | "ascii" | "persian";
  remove_diacritics: boolean;
  remove_tatweel: boolean;
  repeated_chars: boolean;
  zwnj: "keep" | "rules" | "hazm";
  fix_spacing: boolean;
  punctuation_style: "keep" | "persian" | "latin";
  colloquial: boolean;
  lexical_map: Record<string, string>;
  protected_words: string[];
  casefold_en: boolean;
  expand_contractions_en: boolean;
  collapse_whitespace: boolean;
}

export interface TokenizationOptions {
  method: "auto" | "regex" | "hazm" | "nltk" | "whitespace";
  split_sentences: boolean;
  keep_punctuation: boolean;
  min_token_length: number;
  zwnj: "keep" | "split";
  chunk_size: number;
  chunk_overlap: number;
}

export interface StopwordOptions {
  method: "none" | "dictionary" | "domain" | "statistical" | "ml" | "hybrid";
  domain: "general" | "medical" | "legal" | "sports" | "scientific" | "ecommerce";
  keep_negations: boolean;
  keep_interrogatives: boolean;
  custom: string[];
  idf_threshold: number;
  min_frequency: number;
}

export interface MorphologyOptions {
  method: "none" | "stem" | "lemma";
  en_stemmer: "porter" | "snowball" | "lancaster";
  en_lemma_pos: "noun" | "verb" | "adjective" | "adverb";
  fa_backend: "hazm" | "rules";
  protect_terms: string[];
}

export interface VectorizationOptions {
  method: "bow" | "tfidf";
  ngram_min: number;
  ngram_max: number;
  min_df: number;
  max_features: number;
  binary: boolean;
  sublinear_tf: boolean;
  lowercase: boolean;
}

export interface ClassifierOptions {
  classifier: "logistic_regression" | "naive_bayes";
  test_size: number;
  random_state: number;
  cv_folds: number;
  class_weight: "balanced" | "none";
}

export interface PipelineOptions {
  language: LanguageMode;
  preset: Preset;
  top_n: number;
  cleaning: CleaningOptions;
  normalization: NormalizationOptions;
  tokenization: TokenizationOptions;
  stopwords: StopwordOptions;
  morphology: MorphologyOptions;
  vectorization: VectorizationOptions;
  classification: ClassifierOptions;
}

/* -------------------------------------------------------------------------- */
/* Bootstrap payloads                                                          */
/* -------------------------------------------------------------------------- */

export interface Sample {
  id: string;
  title: string;
  language: "fa" | "en" | "mixed";
  kind: string;
  description: string;
  text: string;
  tags: string[];
}

export interface SentenceCase {
  id: string;
  text: string;
  expected: number;
}

export interface DatasetSummary {
  language: "fa" | "en";
  total: number;
  labels: Record<string, number>;
}

export interface OptionsPayload {
  defaults: PipelineOptions;
  presets: { name: Preset; cleaning: CleaningOptions }[];
  choices: Record<string, string[]>;
  limits: { text_characters: number; corpus_documents: number };
  sample_count: number;
  dataset: DatasetSummary[];
}

export interface SamplesPayload {
  samples: Sample[];
  sentence_cases: SentenceCase[];
}

/* -------------------------------------------------------------------------- */
/* Stage summaries                                                             */
/* -------------------------------------------------------------------------- */

export interface StageTrace {
  stage: string;
  duration_ms: number;
  summary: JsonObject;
}

export interface DocumentWarning {
  stage: string;
  message: string;
}

export interface CleaningStep {
  changed: boolean;
  characters_before: number;
  characters_after: number;
}

export interface CleaningSummary {
  characters_before: number;
  characters_after: number;
  words_before: number;
  words_after: number;
  counts: {
    urls: number;
    emails: number;
    mentions: number;
    hashtags: number;
    emoji: number;
    numbers: number;
    invisible: number;
    pii: Record<string, number>;
  };
  steps: Record<string, CleaningStep>;
  effective_options: CleaningOptions;
}

export interface NormalizationRule {
  level: number;
  label: string;
  count: number;
  examples: { before: string; after: string }[];
}

export interface NormalizationSummary {
  characters_before: number;
  characters_after: number;
  utf8_bytes_before: number;
  utf8_bytes_after: number;
  words_before: number;
  words_after: number;
  vocabulary_before: number;
  vocabulary_after: number;
  vocabulary_delta: number;
  vocabulary_reduction: number;
  zwnj_before: number;
  zwnj_after: number;
  idempotent: boolean;
  levels: Record<string, string[]>;
  rules: Record<string, NormalizationRule>;
}

export interface TokenizerComparison {
  method: string;
  used: string;
  count: number;
  unique: number;
  duration_ms: number;
  sample: string[];
  error: string | null;
}

export interface TokenizationSummary {
  characters: number;
  graphemes: number;
  sentences: number;
  tokens: number;
  unique_tokens: number;
  type_token_ratio: number;
  average_token_length: number;
  max_token_length: number;
  zwnj_tokens: number;
  numeric_tokens: number;
  punctuation_characters: number;
  tokens_per_sentence: number;
  chunks: number;
  method: string;
  language: string;
  comparison_truncated: boolean;
  comparison: TokenizerComparison[];
}

export interface StopwordIdfRow {
  term: string;
  df: number;
  idf: number;
  removed: boolean;
}

export interface StopwordAuditRow {
  token: string;
  removed: boolean;
  reasons: string[];
}

export interface StopwordsSummary {
  tokens_before: number;
  tokens_after: number;
  removed_count: number;
  removed_ratio: number;
  unique_before: number;
  unique_after: number;
  top_removed: { term: string; count: number }[];
  reasons: Record<string, number>;
  negation_guarded: number;
  interrogative_guarded: number;
  short_token_fallbacks: number;
  method: string;
  domain: string;
  language: string;
  custom_count: number;
  audit_truncated: boolean;
  audit?: StopwordAuditRow[];
  idf?: StopwordIdfRow[];
  idf_documents?: number;
  idf_source?: string;
  idf_reliable?: boolean;
  ml?: Record<string, unknown>;
}

export interface MorphologyExample {
  token: string;
  result: string;
  reason: string;
}

export interface PersianComparison {
  token: string;
  hazm_lemma: string;
  hazm_root: string;
  hazm_stem: string;
  rules: string;
}

export interface EnglishComparison {
  token: string;
  porter: string;
  snowball: string;
  lancaster: string;
  wordnet: string;
}

export interface MorphologySummary {
  method: string;
  language: string;
  fa_backend: string;
  en_stemmer: string;
  en_lemma_pos: string;
  tokens_before: number;
  tokens_after: number;
  changed_count: number;
  changed_ratio: number;
  unique_before: number;
  unique_after: number;
  protected_count: number;
  processed: { fa: number; en: number; other: number };
  examples: MorphologyExample[];
  audit_truncated: boolean;
  /** Present only when Persian tokens were processed. */
  persian_comparison?: PersianComparison[];
  /** Present only when English tokens were processed. */
  english_comparison?: EnglishComparison[];
  comparison_pos?: string;
}

/* -------------------------------------------------------------------------- */
/* Documents and analysis                                                      */
/* -------------------------------------------------------------------------- */

export interface TextMetrics {
  characters: number;
  characters_no_whitespace: number;
  utf8_bytes: number;
  graphemes: number;
  lines: number;
  words: number;
  unique_words: number;
  type_token_ratio: number;
}

export interface TokenMetrics {
  count: number;
  unique: number;
  type_token_ratio: number;
  average_length: number;
}

export interface DocumentResult {
  index: number;
  label: string | null;
  language: DetectedLanguage;
  original: string;
  cleaned: string;
  normalized: string;
  sentence_source_used: boolean;
  sentences: string[];
  tokens: string[];
  /** Raw tokenizer output, before stopword filtering. */
  tokenization_tokens: string[];
  /** Tokens that survived the stopword stage, before morphology. */
  stopword_tokens: string[];
  removed_stopwords: string[];
  chunks: string[][];
  top_terms: { term: string; count: number }[];
  metrics: {
    original: TextMetrics;
    cleaned: TextMetrics;
    normalized: TextMetrics;
    tokens: TokenMetrics;
  };
  stages: StageTrace[];
  warnings: DocumentWarning[];
  id?: string | null;
  title?: string | null;
}

export interface CorpusInfo {
  source: "sentences" | "texts";
  documents: number;
  labels: string[] | null;
  note: string;
}

export interface VectorTopTerm {
  term: string;
  weight: number;
  df: number;
  /** Present for TF-IDF, absent for raw BoW. */
  idf?: number;
}

export interface VectorTermMatrixRow {
  document: number;
  weights: number[];
}

export interface VectorizationInfo {
  method: "bow" | "tfidf";
  documents: number;
  vocabulary_size: number;
  matrix_shape: [number, number];
  sparsity: number;
  ngram_range: [number, number];
  top_terms: VectorTopTerm[];
  documents_top_terms: { document: number; terms: { term: string; weight: number }[] }[];
  documents_top_terms_truncated: boolean;
  /** Exact weights for the displayed global terms (heatmap source). */
  term_matrix_terms: string[];
  term_matrix: VectorTermMatrixRow[];
  term_matrix_truncated: boolean;
  weight_note: string | null;
  options: JsonObject | null;
  warnings: string[];
  corpus_source: "sentences" | "texts";
}

export interface SimilarityPair {
  document_a: number;
  document_b: number;
  score: number;
  shared_terms: string[];
}

export interface SimilarityInfo {
  pairs: SimilarityPair[];
  stats: {
    documents: number;
    vocabulary_size: number;
    method: string;
    top_k: number;
    min_score: number;
    pairs_considered: number;
    pairs_returned: number;
    max_score: number;
    matrix_preview: number[][];
    matrix_preview_truncated: boolean;
    [key: string]: unknown;
  };
  warnings: string[];
}

export interface SearchHit {
  index: number;
  score: number;
  matched_terms: string[];
}

export interface SearchInfo {
  query: string;
  tokens: string[];
  results: SearchHit[];
  stats: {
    documents: number;
    vocabulary_size: number;
    method: string;
    query_length: number;
    top_k: number;
    min_score: number;
    matches: number;
    [key: string]: unknown;
  };
  warnings: string[];
}

export interface ClassificationMetrics {
  test_accuracy: number;
  macro_precision: number;
  macro_recall: number;
  macro_f1: number;
  weighted_f1: number;
  train_accuracy: number;
}

export interface PerClassMetric {
  label: string;
  precision: number;
  recall: number;
  f1: number;
  support: number;
}

export interface Prediction {
  index: number;
  true: string;
  predicted: string;
  correct: boolean;
  confidence: number | null;
}

export interface FeatureWeight {
  label: string;
  term: string;
  weight: number;
}

export interface ClassificationStats {
  documents: number;
  train_size: number;
  test_size: number;
  classes: string[];
  class_distribution: Record<string, number>;
  classifier: string;
  class_weight: string;
  vocabulary_size: number;
  split: { test_size: number; random_state: number; stratified: boolean };
  cv: { folds: number; mean_accuracy: number; std_accuracy: number; scores: number[] };
  note: string;
  [key: string]: unknown;
}

export interface ClassificationInfo {
  labels: string[];
  metrics: ClassificationMetrics;
  per_class: PerClassMetric[];
  confusion_matrix: number[][];
  predictions: Prediction[];
  feature_importance: FeatureWeight[];
  stats: ClassificationStats;
  warnings: string[];
}

export interface AnalysisStats {
  documents: number;
  corpus_documents: number;
  corpus_source: "sentences" | "texts";
  characters: number;
  sentences: number;
  tokens_before_stopwords: number;
  tokens: number;
  languages: Record<string, number>;
  query: string | null;
  has_labels: boolean;
  stages: string[];
  [key: string]: unknown;
}

export interface AnalysisResult {
  documents: DocumentResult[];
  corpus: CorpusInfo;
  stats: AnalysisStats;
  timings_ms: Record<string, number>;
  warnings: string[];
  vectorization: VectorizationInfo | null;
  similarity: SimilarityInfo | null;
  search: SearchInfo | null;
  classification: ClassificationInfo | null;
}

export interface ClassifyResult {
  dataset: {
    language: "fa" | "en";
    summary: DatasetSummary[];
    items: { text: string; label: string; language: "fa" | "en" }[];
  };
  classification: ClassificationInfo | null;
  documents: {
    index: number;
    text: string;
    label: string | null;
    language: DetectedLanguage;
    tokens: string[];
  }[];
  stats: AnalysisStats;
  warnings: string[];
  timings_ms: Record<string, number>;
}

/* -------------------------------------------------------------------------- */
/* Requests                                                                    */
/* -------------------------------------------------------------------------- */

export interface AnalyzeRequest {
  text: string;
  options: PipelineOptions;
  query?: string | null;
  similarity_top_k?: number;
  search_top_k?: number;
  min_score?: number;
  detail?: boolean;
}

export interface ClassifyRequest {
  language: "fa" | "en";
  options: PipelineOptions;
}

export interface CorpusDocumentInput {
  id?: string | null;
  title?: string | null;
  text: string;
  label?: string | null;
}

export interface CorpusRequest {
  documents: CorpusDocumentInput[];
  options: PipelineOptions;
  query?: string | null;
  similarity_top_k?: number;
  search_top_k?: number;
  min_score?: number;
  detail?: boolean;
}

/** A corpus row as edited in the interface, before it is sent to the API. */
export interface CorpusDraft {
  key: string;
  title: string;
  text: string;
}
