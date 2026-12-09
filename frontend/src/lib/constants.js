export const DIFFICULTIES = [
  { key: "easy", label: "Амархан", desc: "Хүн бүрийн мэдэх хитүүд", mult: "×1" },
  { key: "medium", label: "Дундаж", desc: "Олонд танигдсан дуунууд", mult: "×1.2" },
  { key: "hard", label: "Хэцүү", desc: "Нэлээд алдартай дуунууд", mult: "×1.5" },
  { key: "expert", label: "Мэргэжилтэн", desc: "Ховор сонсогддог дуунууд", mult: "×2" },
  { key: "impossible", label: "Боломжгүй", desc: "Хамгийн ховор бүтээлүүд", mult: "×3" },
];

/**
 * "Шинэ хоолой" — ая биш, дууны үгийг хиймэл хоолойгоор уншиж сонсгоно.
 * Зөвхөн Монгол ангилалд гарна, дуунуудыг нь амархан түвшнээс авна.
 */
export const VOICE_TIER = {
  key: "voice",
  label: "Шинэ хоолой",
  desc: "Ая байхгүй — дууны үгийг шүлэг шиг уншина",
  mult: "×1.5",
};

/** Тухайн ангилалд харагдах түвшнүүд. */
export const tiersFor = (category) =>
  category === "mongol" ? [...DIFFICULTIES, VOICE_TIER] : DIFFICULTIES;

export const isVoiceTier = (key) => key === VOICE_TIER.key;

/** Дууны ангилал — navbar-аас сонгоно. key нь backend-ийн Song.Category-тэй таарна. */
export const CATEGORIES = [
  { key: "mongol", label: "Монгол", desc: "Монгол дуунууд" },
  { key: "foreign", label: "Гадаад", desc: "Гадаадын дуунууд" },
  { key: "korean", label: "Солонгос", desc: "Солонгос (K-pop) дуунууд" },
];
export const DEFAULT_CATEGORY = "mongol";
export const isCategory = (key) => CATEGORIES.some((c) => c.key === key);
export const categoryLabel = (key) => CATEGORIES.find((c) => c.key === key)?.label ?? key;

/** Түвшин бүрийн дууны тоглуулах хурд (1 = хэвийн). Тоог өөрчилж хурдыг тохируулна. */
export const PLAYBACK_RATE = { hard: 2 };
export const playbackRate = (key) => PLAYBACK_RATE[key] ?? 1;

/**
 * Түвшин бүрийн дууны эффект (lib/audioEffects.js):
 *   reverse — урвуулж араас нь тоглуулна
 *   slow    — удаашруулна (0.8 = 80% хурд, өнгө нь бас бууна)
 *   bassDb  — bass-ийг хэдэн dB-ээр өсгөх
 *   middle  — дууны дундаас эхлүүлнэ
 */
export const LEVEL_EFFECTS = {
  expert: { reverse: true },
  impossible: { slow: 0.5, bassDb: 10, middle: true },
};
export const levelEffect = (key) => LEVEL_EFFECTS[key] ?? null;

export const difficultyLabel = (key) =>
  [...DIFFICULTIES, VOICE_TIER].find((d) => d.key === key)?.label ?? key;

const SETTINGS_KEY = "ayalguu.settings";
const RECENT_KEY = "ayalguu.recent";

export const DEFAULT_SETTINGS = {
  difficulty: "easy",
  category: DEFAULT_CATEGORY,
  popular_only: false,
  from_start: true,
};

export function loadSettings() {
  try {
    return { ...DEFAULT_SETTINGS, ...JSON.parse(localStorage.getItem(SETTINGS_KEY) || "{}") };
  } catch {
    return DEFAULT_SETTINGS;
  }
}

export function saveSettings(settings) {
  localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
}

/** Саяхан гарсан дуунуудын id (давтагдахгүйн тулд сервэрт дамжуулна). */
export function loadRecent() {
  try {
    return JSON.parse(localStorage.getItem(RECENT_KEY) || "[]");
  } catch {
    return [];
  }
}

export function pushRecent(songId) {
  const recent = [songId, ...loadRecent().filter((id) => id !== songId)].slice(0, 20);
  localStorage.setItem(RECENT_KEY, JSON.stringify(recent));
}
