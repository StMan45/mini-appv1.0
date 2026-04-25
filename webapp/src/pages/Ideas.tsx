import { FormEvent, useState } from "react";
import { generateIdeas } from "../api";

export default function Ideas() {
  const [topic, setTopic] = useState("");
  const [goal, setGoal] = useState("");
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setResult("");
    try {
      const response = await generateIdeas(topic, goal);
      setResult(response.result);
    } catch (error) {
      setResult(error instanceof Error ? error.message : "Не удалось сгенерировать идеи.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h2>Ideas</h2>
      <p>Генератор идей учитывает сохраненный профиль бренда.</p>

      <form className="form" onSubmit={onSubmit}>
        <label>
          Тема или задача
          <textarea
            value={topic}
            onChange={(event) => setTopic(event.target.value)}
            placeholder="Например: идеи для beauty-эксперта на неделю"
          />
        </label>
        <label>
          Цель
          <input
            value={goal}
            onChange={(event) => setGoal(event.target.value)}
            placeholder="leads, engagement, trust, sales"
          />
        </label>
        <button type="submit" disabled={loading}>{loading ? "Генерирую..." : "Сгенерировать идеи"}</button>
      </form>

      {result && <pre className="result">{result}</pre>}
    </section>
  );
}
