import { useEffect, useRef, useState } from "react";
import { songsApi } from "../api/client";
import { SearchIcon } from "./Icons";

/** Дууны нэр эсвэл дуучнаар хайж, жагсаалтаас сонгоно. */
export default function SongSearch({ picked, onPick, disabled, category }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const boxRef = useRef(null);

  useEffect(() => {
    if (!picked) setQuery("");
  }, [picked]);

  useEffect(() => {
    if (!query.trim() || picked) {
      setResults([]);
      return;
    }
    const id = setTimeout(() => {
      songsApi.search(query.trim(), category).then((res) => {
        setResults(res.data);
        setActive(0);
        setOpen(true);
      });
    }, 200);
    return () => clearTimeout(id);
  }, [query, picked, category]);

  useEffect(() => {
    const close = (e) => !boxRef.current?.contains(e.target) && setOpen(false);
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  const choose = (song) => {
    onPick(song);
    setQuery(`${song.artist} — ${song.title}`);
    setOpen(false);
  };

  const onKeyDown = (e) => {
    if (!open || results.length === 0) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActive((a) => (a + 1) % results.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActive((a) => (a - 1 + results.length) % results.length);
    } else if (e.key === "Enter") {
      e.preventDefault();
      choose(results[active]);
    } else if (e.key === "Escape") {
      setOpen(false);
    }
  };

  return (
    <div className="song-search" ref={boxRef}>
      <span className="search-icon"><SearchIcon /></span>
      <input
        value={query}
        disabled={disabled}
        placeholder="Дууны нэр эсвэл дуучнаар хайх..."
        onChange={(e) => {
          setQuery(e.target.value);
          if (picked) onPick(null);
        }}
        onFocus={() => results.length && setOpen(true)}
        onKeyDown={onKeyDown}
      />
      {picked && (
        <button className="clear" type="button" onClick={() => onPick(null)} aria-label="Арилгах">×</button>
      )}
      {open && results.length > 0 && (
        <ul className="search-results">
          {results.map((s, i) => (
            <li
              key={s.id}
              className={i === active ? "active" : ""}
              onMouseEnter={() => setActive(i)}
              onMouseDown={() => choose(s)}
            >
              <strong>{s.title}</strong>
              <span>{s.artist}</span>
            </li>
          ))}
        </ul>
      )}
      {open && query.trim() && results.length === 0 && (
        <ul className="search-results"><li className="none">Олдсонгүй</li></ul>
      )}
    </div>
  );
}
