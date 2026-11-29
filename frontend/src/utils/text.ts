const PERSIAN = /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/;

export function isPersianText(text: string): boolean {
  return PERSIAN.test(text);
}

export function directionOf(text: string): "rtl" | "ltr" {
  return isPersianText(text) ? "rtl" : "ltr";
}

export function scriptClass(text: string): string {
  return isPersianText(text) ? "fa-text" : "";
}

export function hasZwnj(text: string): boolean {
  return text.includes("\u200c");
}

/** Render the zero-width non-joiner as a thin visible marker for inspection. */
export function showZwnj(text: string): string {
  return text.replace(/\u200c/g, "\u200c\u00b7");
}

export function countGraphemes(text: string): number {
  if (typeof Intl !== "undefined" && "Segmenter" in Intl) {
    const segmenter = new Intl.Segmenter(undefined, { granularity: "grapheme" });
    return Array.from(segmenter.segment(text)).length;
  }
  return Array.from(text).length;
}

export function detectedLanguageLabel(language: string): string {
  if (language === "fa") return "Persian";
  if (language === "en") return "English";
  if (language === "mixed") return "Mixed";
  return "Unknown";
}
