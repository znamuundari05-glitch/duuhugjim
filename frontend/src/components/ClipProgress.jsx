/**
 * Оролдлого бүрийн сонсох хугацаа (0.1с, 0.5с, 2с, 8с, 15с)-г алхам хэлбэрээр харуулна.
 * unlocked — хэдэн хэсэг нээгдсэн.
 */
export default function ClipProgress({ durations, unlocked, finished }) {
  return (
    <ol className="steps">
      {durations.map((d, i) => {
        const state = finished || i < unlocked - 1 ? "done" : i === unlocked - 1 ? "current" : "";
        return (
          <li key={d}>
            {i > 0 && <span className="step-line" aria-hidden="true" />}
            <span className={`step num ${state}`}>{d}s</span>
          </li>
        );
      })}
    </ol>
  );
}
