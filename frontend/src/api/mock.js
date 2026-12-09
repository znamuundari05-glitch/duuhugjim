/**
 * Backend-гүй (VITE_MOCK=true) үед ашиглах хуурамч API.
 * client.js-тэй ижил хэлбэртэй хариу ({ data }) буцаана, өгөгдлийг localStorage-д хадгална.
 */

const SONGS = [
  { id: 1, title: "Талын салхи", artist: "Демо хамтлаг", year: 2000, difficulty: "easy", category: "mongol", is_popular: true },
  { id: 2, title: "Хөх тэнгэр", artist: "Туршилт дуучин", year: 2001, difficulty: "easy", category: "mongol", is_popular: true },
  { id: 3, title: "Аавын нутаг", artist: "Демо хамтлаг", year: 2002, difficulty: "easy", category: "mongol", is_popular: false },
  { id: 4, title: "Шөнийн хот", artist: "Сорил", year: 2003, difficulty: "medium", category: "mongol", is_popular: true },
  { id: 5, title: "Хаврын бороо", artist: "Туршилт дуучин", year: 2004, difficulty: "medium", category: "mongol", is_popular: false },
  { id: 6, title: "Мөрөөдөл", artist: "Сорил", year: 2005, difficulty: "medium", category: "mongol", is_popular: false },
  { id: 7, title: "Алтан намар", artist: "Хуурын чуулга", year: 2006, difficulty: "hard", category: "mongol", is_popular: true },
  { id: 8, title: "Уулын цуурай", artist: "Хуурын чуулга", year: 2007, difficulty: "hard", category: "mongol", is_popular: false },
  { id: 9, title: "Хязгааргүй", artist: "Сорил", year: 2008, difficulty: "expert", category: "mongol", is_popular: false },
  { id: 10, title: "Нүүдэлчин", artist: "Демо хамтлаг", year: 2009, difficulty: "expert", category: "mongol", is_popular: false },
  { id: 11, title: "Мартагдсан ая", artist: "Нууцлаг", year: 2010, difficulty: "impossible", category: "mongol", is_popular: false },
  { id: 12, title: "Сүүлчийн од", artist: "Нууцлаг", year: 2011, difficulty: "impossible", category: "mongol", is_popular: false },
  { id: 13, title: "Demo Nights", artist: "Test Band", year: 2012, difficulty: "easy", category: "foreign", is_popular: true },
  { id: 14, title: "Paper Moon", artist: "Sample Crew", year: 2013, difficulty: "medium", category: "foreign", is_popular: false },
  { id: 15, title: "Golden Hour", artist: "Sample Crew", year: 2014, difficulty: "hard", category: "foreign", is_popular: false },
  { id: 16, title: "Sunrise Love", artist: "DEMO BOYS", year: 2015, difficulty: "easy", category: "korean", is_popular: true },
  { id: 17, title: "Neon Heart", artist: "TEST GIRLS", year: 2016, difficulty: "medium", category: "korean", is_popular: false },
  { id: 18, title: "Winter Letter", artist: "DEMO BOYS", year: 2017, difficulty: "hard", category: "korean", is_popular: false },
];
const CLIP_START = 5;

// backend/game/logic.py-тэй ижил дүрэм
const CLIP_DURATIONS = [0.1, 0.5, 2, 8, 15];
const ATTEMPT_POINTS = [1000, 600, 350, 200, 100];
const MULTIPLIER = { easy: 1.0, medium: 1.2, hard: 1.5, expert: 2.0, impossible: 3.0 };

const USERS_KEY = "mock.users";
const SESSIONS_KEY = "mock.sessions";

const read = (key, fallback) => {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
};
const write = (key, value) => localStorage.setItem(key, JSON.stringify(value));

// Сүлжээний хүсэлт шиг бага зэрэг хүлээлгэнэ
const ok = (data) => new Promise((resolve) => setTimeout(() => resolve({ data }), 150));
const fail = (detail, extra = {}) =>
  new Promise((_, reject) => setTimeout(() => reject({ response: { data: { detail, ...extra } } }), 150));

const currentUser = () => read("user", null);
const songById = (id) => SONGS.find((s) => s.id === Number(id));

function sessionData(s) {
  const data = {
    id: s.id,
    difficulty: s.difficulty,
    category: s.category,
    popular_only: s.popular_only,
    from_start: s.from_start,
    clip_start: s.from_start ? 0 : CLIP_START,
    durations: CLIP_DURATIONS,
    max_attempts: CLIP_DURATIONS.length,
    history: s.history,
    status: s.status,
    points: s.points,
  };
  if (s.status !== "playing") {
    const { id, title, artist, year } = songById(s.song_id);
    data.answer = { id, title, artist, year, cover: null };
  }
  return data;
}

const saveSession = (s) => write(SESSIONS_KEY, { ...read(SESSIONS_KEY, {}), [s.id]: s });

// Mock-д и-мэйл үнэхээр явахгүй — кодыг dev_code талбараар буцааж дэлгэц дээр харуулна
const newCode = () => String(Math.floor(Math.random() * 1e6)).padStart(6, "0");
const userByEmail = (users, email) =>
  Object.entries(users).find(([, u]) => u.email === (email || "").trim().toLowerCase());
const loggedIn = (username) => ({ token: `mock-${username}`, user: { id: username, username } });

export const authApi = {
  register: ({ username, email, password }) => {
    if (!username || !email || !password) return fail("Нэр, и-мэйл, нууц үгээ оруулна уу");
    if (password.length < 6) return fail("Нууц үг 6-аас дээш тэмдэгттэй байна");
    email = email.trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return fail("И-мэйл хаяг буруу байна");
    const users = read(USERS_KEY, {});
    if (users[username]) return fail("Энэ нэр бүртгэлтэй байна");
    if (userByEmail(users, email)) return fail("Энэ и-мэйл бүртгэлтэй байна");
    const code = newCode();
    write(USERS_KEY, { ...users, [username]: { email, password, verified: false, code, attempts: 0 } });
    return ok({ email, dev_code: code });
  },
  verify: ({ email, code }) => {
    const users = read(USERS_KEY, {});
    const found = userByEmail(users, email);
    if (!found || found[1].verified) return fail("Баталгаажуулах бүртгэл олдсонгүй");
    const [username, u] = found;
    if (u.attempts >= 5) return fail("Хэт олон буруу оролдлого. Шинэ код авна уу");
    if (String(code).trim() !== u.code) {
      write(USERS_KEY, { ...users, [username]: { ...u, attempts: u.attempts + 1 } });
      return fail("Код буруу байна");
    }
    write(USERS_KEY, { ...users, [username]: { ...u, verified: true, code: null } });
    return ok(loggedIn(username));
  },
  resend: ({ email }) => {
    const users = read(USERS_KEY, {});
    const found = userByEmail(users, email);
    if (!found || found[1].verified) return ok({ detail: "Шинэ код илгээлээ" });
    const code = newCode();
    write(USERS_KEY, { ...users, [found[0]]: { ...found[1], code, attempts: 0 } });
    return ok({ detail: "Шинэ код илгээлээ", dev_code: code });
  },
  login: ({ username, password }) => {
    const users = read(USERS_KEY, {});
    // И-мэйл эсвэл нэвтрэх нэрээр нэвтэрнэ
    if ((username || "").includes("@")) username = userByEmail(users, username)?.[0];
    const raw = users[username];
    // Өмнөх хувилбарт зөвхөн нууц үг хадгалдаг байсан (и-мэйлгүй) — тэднийг баталгаажсан гэж үзнэ
    const u = typeof raw === "string" ? { password: raw, verified: true } : raw;
    if (!u || !password || u.password !== password) return fail("Нэвтрэх нэр эсвэл нууц үг буруу");
    if (!u.verified) return fail("И-мэйлээ баталгаажуулна уу", { needs_verification: true, email: u.email });
    return ok(loggedIn(username));
  },
  me: () => (currentUser() ? ok(currentUser()) : fail("Нэвтрээгүй байна")),
};

export const songsApi = {
  search: (q, category) => {
    const needle = q.toLowerCase();
    return ok(
      SONGS.filter(
        (s) =>
          (!category || s.category === category) &&
          (s.title.toLowerCase().includes(needle) || s.artist.toLowerCase().includes(needle))
      )
        .slice(0, 10)
        .map(({ id, title, artist }) => ({ id, title, artist }))
    );
  },
  stats: () => {
    const by_difficulty = {};
    const by_category = {};
    SONGS.forEach((s) => {
      by_difficulty[s.difficulty] = (by_difficulty[s.difficulty] || 0) + 1;
      by_category[s.category] = (by_category[s.category] || 0) + 1;
    });
    return ok({
      total: SONGS.length,
      popular: SONGS.filter((s) => s.is_popular).length,
      by_difficulty,
      by_category,
    });
  },
};

export const soloApi = {
  start: ({ difficulty = "easy", category = "mongol", popular_only = false, from_start = true, exclude = [] }) => {
    let pool = SONGS.filter(
      (s) => s.difficulty === difficulty && s.category === category && (!popular_only || s.is_popular)
    );
    if (pool.length === 0) return fail("Энэ ангилалд энэ түвшний дуу алга байна");
    const fresh = pool.filter((s) => !exclude.includes(s.id));
    if (fresh.length) pool = fresh;
    const song = pool[Math.floor(Math.random() * pool.length)];
    const session = {
      id: crypto.randomUUID(),
      user: currentUser()?.username ?? null,
      song_id: song.id,
      difficulty,
      category,
      popular_only,
      from_start,
      history: [],
      status: "playing",
      points: 0,
      finished_at: null,
    };
    saveSession(session);
    return ok(sessionData(session));
  },
  get: (id) => {
    const s = read(SESSIONS_KEY, {})[id];
    return s ? ok(sessionData(s)) : fail("Олдсонгүй");
  },
  guess: (id, songId) => guess(id, { song_id: songId }),
  skip: (id) => guess(id, { skip: true }),
  audioUrl: (id) => {
    const s = read(SESSIONS_KEY, {})[id];
    return `/mock/songs/demo_${s?.song_id}.wav`;
  },
  leaderboard: ({ period = "all", difficulty } = {}) => {
    const since = period === "today" ? new Date().setHours(0, 0, 0, 0) : period === "week" ? Date.now() - 7 * 864e5 : 0;
    const rows = {};
    Object.values(read(SESSIONS_KEY, {}))
      .filter((s) => s.user && s.status !== "playing" && s.finished_at >= since && (!difficulty || s.difficulty === difficulty))
      .forEach((s) => {
        const r = (rows[s.user] ??= { username: s.user, score: 0, games: 0, wins: 0 });
        r.score += s.points;
        r.games += 1;
        r.wins += s.status === "won" ? 1 : 0;
      });
    return ok(Object.values(rows).sort((a, b) => b.score - a.score));
  },
};

function guess(id, { skip, song_id }) {
  const s = read(SESSIONS_KEY, {})[id];
  if (!s) return fail("Олдсонгүй");
  if (s.status !== "playing") return ok(sessionData(s));

  const attempt = s.history.length;
  if (skip) {
    s.history.push({ type: "skip" });
  } else {
    const picked = songById(song_id);
    if (!picked) return fail("Жагсаалтаас дуугаа сонгоно уу");
    const answer = songById(s.song_id);
    const correct = picked.id === answer.id || (picked.title === answer.title && picked.artist === answer.artist);
    s.history.push({ type: "guess", text: `${picked.artist} - ${picked.title}`, correct });
    if (correct) {
      s.status = "won";
      s.points = Math.trunc(ATTEMPT_POINTS[attempt] * (MULTIPLIER[s.difficulty] ?? 1));
    }
  }
  if (s.status === "playing" && s.history.length >= CLIP_DURATIONS.length) s.status = "lost";
  if (s.status !== "playing") s.finished_at = Date.now();
  saveSession(s);
  return ok(sessionData(s));
}

// Олон хүнтэй горим backend (WebSocket) шаарддаг тул mock-д байхгүй
const noRooms = () => fail("Найзуудтайгаа тоглох горим одоогоор идэвхгүй");
export const gameApi = { listRooms: noRooms, createRoom: noRooms, getRoom: noRooms, joinRoom: noRooms };
