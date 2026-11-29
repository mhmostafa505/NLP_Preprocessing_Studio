import type {
  CleaningOptions,
  ClassifierOptions,
  MorphologyOptions,
  NormalizationOptions,
  StopwordOptions,
  TokenizationOptions,
  VectorizationOptions,
} from "../../types";

export const PRESET_OPTIONS = [
  { value: "general", label: "General" },
  { value: "sentiment", label: "Sentiment" },
  { value: "topic", label: "Topic modelling" },
  { value: "ner", label: "Named entities" },
  { value: "transformer", label: "Transformer input" },
  { value: "spam", label: "Spam detection" },
] as const;

export const REPLACEMENT_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "remove", label: "Remove" },
  { value: "placeholder", label: "Placeholder" },
] as const;

export const HASHTAG_OPTIONS = [
  { value: "keep", label: "Keep #tag" },
  { value: "strip_hash", label: "Strip # only" },
  { value: "remove", label: "Remove tag" },
] as const;

export const EMOJI_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "remove", label: "Remove" },
  { value: "label", label: "Text label" },
] as const;

export const NUMBER_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "remove", label: "Remove" },
  { value: "placeholder", label: "Placeholder" },
] as const;

export const PUNCTUATION_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "normalize", label: "Normalize" },
  { value: "remove", label: "Remove" },
] as const;

export const UNICODE_OPTIONS = [
  { value: "NFC", label: "NFC" },
  { value: "NFD", label: "NFD" },
  { value: "NFKC", label: "NFKC" },
  { value: "NFKD", label: "NFKD" },
] as const;

export const DIGIT_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "ascii", label: "Latin digits" },
  { value: "persian", label: "Persian digits" },
] as const;

export const ZWNJ_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "rules", label: "Rule-based" },
  { value: "hazm", label: "Hazm" },
] as const;

export const PUNCT_STYLE_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "persian", label: "Persian" },
  { value: "latin", label: "Latin" },
] as const;

export const TOKENIZER_OPTIONS = [
  { value: "auto", label: "Auto by language" },
  { value: "regex", label: "Regex" },
  { value: "hazm", label: "Hazm" },
  { value: "nltk", label: "NLTK" },
  { value: "whitespace", label: "Whitespace" },
] as const;

export const SPLIT_ZWNJ_OPTIONS = [
  { value: "keep", label: "Keep" },
  { value: "split", label: "Split" },
] as const;

export const STOPWORD_METHOD_OPTIONS = [
  { value: "none", label: "None" },
  { value: "dictionary", label: "Dictionary" },
  { value: "domain", label: "Domain list" },
  { value: "statistical", label: "Statistical IDF" },
  { value: "ml", label: "ML classifier" },
  { value: "hybrid", label: "Hybrid union" },
] as const;

export const DOMAIN_OPTIONS = [
  { value: "general", label: "General" },
  { value: "medical", label: "Medical" },
  { value: "legal", label: "Legal" },
  { value: "sports", label: "Sports" },
  { value: "scientific", label: "Scientific" },
  { value: "ecommerce", label: "E-commerce" },
] as const;

export const MORPH_METHOD_OPTIONS = [
  { value: "none", label: "None" },
  { value: "stem", label: "Stemming" },
  { value: "lemma", label: "Lemmatization" },
] as const;

export const EN_STEMMER_OPTIONS = [
  { value: "porter", label: "Porter" },
  { value: "snowball", label: "Snowball" },
  { value: "lancaster", label: "Lancaster" },
] as const;

export const EN_POS_OPTIONS = [
  { value: "noun", label: "Noun" },
  { value: "verb", label: "Verb" },
  { value: "adjective", label: "Adjective" },
  { value: "adverb", label: "Adverb" },
] as const;

export const FA_BACKEND_OPTIONS = [
  { value: "hazm", label: "Hazm" },
  { value: "rules", label: "Rules baseline" },
] as const;

export const VECTORIZER_OPTIONS = [
  { value: "bow", label: "Bag of words" },
  { value: "tfidf", label: "TF-IDF" },
] as const;

export const CLASSIFIER_OPTIONS = [
  { value: "logistic_regression", label: "Logistic regression" },
  { value: "naive_bayes", label: "Naive Bayes" },
] as const;

export const CLASS_WEIGHT_OPTIONS = [
  { value: "balanced", label: "Balanced" },
  { value: "none", label: "None" },
] as const;

export type CleaningPatch = Partial<CleaningOptions>;
export type NormalizationPatch = Partial<NormalizationOptions>;
export type TokenizationPatch = Partial<TokenizationOptions>;
export type StopwordPatch = Partial<StopwordOptions>;
export type MorphologyPatch = Partial<MorphologyOptions>;
export type VectorizationPatch = Partial<VectorizationOptions>;
export type ClassifierPatch = Partial<ClassifierOptions>;
