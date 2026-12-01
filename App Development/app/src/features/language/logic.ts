/**
 * Language learning rules.
 *
 * Words are bundled, progress is per-word scheduling shared with the
 * flashcard app, and translation lookups are a bonus that degrades to a
 * message when the free API isn't reachable.
 */

import { isDue, type CardSchedule } from "../../shared/srs";

export type Category = "vocabulary" | "phrases";

export const CATEGORY_LABELS: Record<Category, string> = {
  vocabulary: "Vocabulary",
  phrases: "Phrases",
};

export interface Word {
  id: string;
  term: string;
  translation: string;
  phonetic: string;
  example: string;
  category: Category;
  /** BCP-47 tag for speech synthesis. */
  speechLang: string;
}

export interface Language {
  code: string;
  name: string;
  native: string;
  words: Word[];
}

function word(
  code: string,
  term: string,
  translation: string,
  phonetic: string,
  example: string,
  category: Category = "vocabulary",
): Word {
  const speech: Record<string, string> = { es: "es-ES", hi: "hi-IN", fr: "fr-FR" };
  return {
    id: `${code}:${term}`,
    term,
    translation,
    phonetic,
    example,
    category,
    speechLang: speech[code] ?? "en-US",
  };
}

export const LANGUAGES: Record<string, Language> = {
  es: {
    code: "es",
    name: "Spanish",
    native: "Español",
    words: [
      word("es", "hola", "hello", "OH-lah", "¡Hola! ¿Cómo estás?"),
      word("es", "gracias", "thank you", "GRAH-syas", "Muchas gracias por tu ayuda."),
      word("es", "agua", "water", "AH-gwah", "Un vaso de agua, por favor."),
      word("es", "comida", "food", "koh-MEE-dah", "La comida está deliciosa."),
      word("es", "amigo", "friend", "ah-MEE-goh", "Mi amigo vive en Madrid."),
      word("es", "trabajo", "work", "trah-BAH-hoh", "Voy al trabajo en tren."),
      word("es", "tiempo", "time / weather", "TYEM-poh", "No tengo tiempo hoy."),
      word("es", "aprender", "to learn", "ah-pren-DEHR", "Quiero aprender español."),
      word("es", "¿Dónde está el baño?", "where is the bathroom?", "DON-deh es-TAH el BAH-nyoh", "—¿Dónde está el baño? —Al fondo, a la derecha.", "phrases"),
      word("es", "¿Cuánto cuesta?", "how much is it?", "KWAN-toh KWES-tah", "—¿Cuánto cuesta? —Cinco euros.", "phrases"),
      word("es", "No entiendo", "I don't understand", "noh en-TYEN-doh", "Lo siento, no entiendo. ¿Habla inglés?", "phrases"),
      word("es", "La cuenta, por favor", "the bill, please", "lah KWEN-tah por fah-VOR", "—Una mesa para dos. —Enseguida.", "phrases"),
    ],
  },
  hi: {
    code: "hi",
    name: "Hindi",
    native: "हिन्दी",
    words: [
      word("hi", "नमस्ते", "hello / greetings", "na-mas-TE", "नमस्ते, आप कैसे हैं?"),
      word("hi", "धन्यवाद", "thank you", "dhan-ya-VAAD", "मदद के लिए धन्यवाद।"),
      word("hi", "पानी", "water", "PAA-nee", "एक गिलास पानी दीजिए।"),
      word("hi", "खाना", "food / meal", "KHAA-naa", "खाना बहुत स्वादिष्ट है।"),
      word("hi", "दोस्त", "friend", "DOST", "वह मेरा पुराना दोस्त है।"),
      word("hi", "काम", "work", "KAAM", "मैं कल काम पर जाऊँगा।"),
      word("hi", "समय", "time", "sa-MAY", "मेरे पास समय नहीं है।"),
      word("hi", "सीखना", "to learn", "SEEKH-naa", "मुझे हिन्दी सीखना है।"),
      word("hi", "आप कैसे हैं?", "how are you?", "aap KAI-se hain", "—आप कैसे हैं? —मैं ठीक हूँ, धन्यवाद।", "phrases"),
      word("hi", "यह कितने का है?", "how much is this?", "yah KIT-ne kaa hai", "—यह कितने का है? —दो सौ रुपये।", "phrases"),
      word("hi", "मुझे समझ नहीं आया", "I didn't understand", "MUJ-he sa-MAJH na-heen AA-ya", "माफ़ कीजिए, मुझे समझ नहीं आया।", "phrases"),
      word("hi", "बिल लाइए", "bring the bill", "BIL laa-i-ye", "—कुछ और चाहिए? —नहीं, बिल लाइए।", "phrases"),
    ],
  },
  fr: {
    code: "fr",
    name: "French",
    native: "Français",
    words: [
      word("fr", "bonjour", "hello / good day", "bon-ZHOOR", "Bonjour, comment allez-vous ?"),
      word("fr", "merci", "thank you", "mehr-SEE", "Merci beaucoup pour votre aide."),
      word("fr", "eau", "water", "oh", "Un verre d'eau, s'il vous plaît."),
      word("fr", "nourriture", "food", "noo-ree-TYUR", "La nourriture est délicieuse."),
      word("fr", "ami", "friend", "ah-MEE", "Mon ami habite à Paris."),
      word("fr", "travail", "work", "trah-VYE", "Je vais au travail en train."),
      word("fr", "temps", "time / weather", "tahn", "Je n'ai pas le temps aujourd'hui."),
      word("fr", "apprendre", "to learn", "ah-PRAHN-druh", "Je veux apprendre le français."),
      word("fr", "Où sont les toilettes ?", "where is the bathroom?", "oo son lay twah-LET", "—Où sont les toilettes ? —Au fond à droite.", "phrases"),
      word("fr", "Combien ça coûte ?", "how much does it cost?", "kom-BYAN sah KOOT", "—Combien ça coûte ? —Cinq euros.", "phrases"),
      word("fr", "Je ne comprends pas", "I don't understand", "zhuh nuh kom-PRAHN pah", "Désolé, je ne comprends pas. Parlez plus lentement.", "phrases"),
      word("fr", "L'addition, s'il vous plaît", "the bill, please", "lah-dee-SYON seel voo PLEH", "—Une table pour deux. —Tout de suite.", "phrases"),
    ],
  },
};

export type Progress = Record<string, CardSchedule>;

export function languageCodes(): string[] {
  return Object.keys(LANGUAGES);
}

/** All words for a language, or just one category. */
export function wordsFor(code: string, category?: Category): Word[] {
  const words = LANGUAGES[code]?.words ?? [];
  return category ? words.filter((item) => item.category === category) : words;
}

/** Categories that actually have content, in a stable order. */
export function categoriesFor(code: string): Category[] {
  return (Object.keys(CATEGORY_LABELS) as Category[]).filter(
    (category) => wordsFor(code, category).length > 0,
  );
}

export function wordById(code: string, id: string): Word | undefined {
  return wordsFor(code).find((item) => item.id === id);
}

/** Due cards first, then words never seen. */
export function nextWord(
  code: string,
  progress: Progress,
  now = Date.now(),
  category?: Category,
): Word | null {
  const words = wordsFor(code, category);
  const due = words
    .filter((item) => progress[item.id] && isDue(progress[item.id], now))
    .sort((a, b) => progress[a.id].due - progress[b.id].due);

  if (due.length > 0) return due[0];

  const unseen = words.find((item) => !progress[item.id]);
  return unseen ?? null;
}

export interface LanguageStats {
  total: number;
  seen: number;
  due: number;
  learned: number;
}

export function statsFor(code: string, progress: Progress, now = Date.now()): LanguageStats {
  const words = wordsFor(code);
  const seen = words.filter((item) => progress[item.id]);
  return {
    total: words.length,
    seen: seen.length,
    due: seen.filter((item) => isDue(progress[item.id], now)).length,
    learned: seen.filter((item) => progress[item.id].reps >= 3).length,
  };
}

export function resetLanguage(code: string, progress: Progress): Progress {
  const next: Progress = {};
  for (const [key, value] of Object.entries(progress)) {
    if (!key.startsWith(`${code}:`)) next[key] = value;
  }
  return next;
}

/** MyMemory's free translation endpoint - no key, rate limited. */
export function translateUrl(text: string, code: string): string {
  const pair = `en|${code}`;
  return `https://api.mymemory.translated.net/get?q=${encodeURIComponent(
    text,
  )}&langpair=${encodeURIComponent(pair)}`;
}

export function parseTranslation(payload: unknown): string | null {
  if (!payload || typeof payload !== "object") return null;
  const data = (payload as { responseData?: { translatedText?: unknown } }).responseData;
  const translated = data?.translatedText;
  if (typeof translated !== "string") return null;

  const text = translated.trim();
  if (!text) return null;
  // MyMemory returns warnings such as "MYMEMORY WARNING: ..." inside the text.
  if (/MYMEMORY/i.test(text)) return null;
  return text;
}
