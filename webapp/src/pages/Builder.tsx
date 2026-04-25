import { FormEvent, useState } from "react";
import { generateReel, generateStory } from "../api";

type Mode = "story" | "reel";

export default function Builder() {
  const [mode, setMode] = useState<Mode>("story");
  const [topic, setTopic] = useState("");
  const [goal, setGoal] = useState("");
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setResult("");
    try {
      const response = mode === "story"
        ? await generateStory(topic, goal)
        : await generateReel(topic, goal);
      setResult(response.result);
    } catch (error) {
      setResult(error instanceof Error ? error.message : "Не удалось собрать сценарий.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h2>Story/Reel Builder</h2>
      <p>Собирает готовую структуру сценария под профиль бренда.</p>

      <div className="segmented">
        <button className={mode === "story" ? "active" : ""} onClick={() => setMode("story")}>Stories</button>
        <button className={mode === "reel" ? "active" : ""} onClick={() => setMode("reel")}>Reels</button>
      </div>

      <form className="form" onSubmit={onSubmit}>
        <label>
          Тема
          <textarea
            value={topic}
            onChange={(event) => setTopic(event.target.value)}
            placeholder="Например: ошибки в оформлении Stories"
          />
        </label>
        <label>
          Цель
          <input
            value={goal}
            onChange={(event) => setGoal(event.target.value)}
            placeholder="запись на консультацию, доверие, продажа"
          />
        </label>
        <button type="submit" disabled={loading}>
          {loading ? "Собираю..." : mode === "story" ? "Собрать Stories" : "Собрать Reels"}
        </button>
      </form>

      {result && <pre className="result">{result}</pre>}
    </section>
  );
}
