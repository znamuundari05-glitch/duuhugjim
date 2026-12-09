import { useState } from "react";

export default function GuessInput({ onGuess, disabled }) {
  const [text, setText] = useState("");

  const submit = (e) => {
    e.preventDefault();
    if (!text.trim()) return;
    onGuess(text.trim());
    setText("");
  };

  return (
    <form className="guess-form" onSubmit={submit}>
      <input
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder={disabled ? "Та зөв таасан!" : "Дууны нэрийг бичнэ үү..."}
        disabled={disabled}
        autoFocus
      />
      <button disabled={disabled}>Таах</button>
    </form>
  );
}
