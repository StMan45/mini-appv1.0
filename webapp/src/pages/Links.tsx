import { FormEvent, useEffect, useState } from "react";
import { deleteLink, listLinks, saveLink, SavedLink } from "../api";

export default function Links() {
  const [links, setLinks] = useState<SavedLink[]>([]);
  const [url, setUrl] = useState("");
  const [description, setDescription] = useState("");
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  async function loadLinks() {
    try {
      setLinks(await listLinks());
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Не удалось загрузить ссылки.");
    }
  }

  useEffect(() => {
    loadLinks();
  }, []);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setStatus("");
    try {
      await saveLink(url, description);
      setUrl("");
      setDescription("");
      await loadLinks();
      setStatus("Ссылка сохранена.");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Не удалось сохранить ссылку.");
    } finally {
      setLoading(false);
    }
  }

  async function onDelete(id: number) {
    await deleteLink(id);
    await loadLinks();
  }

  return (
    <section className="card">
      <h2>Links</h2>
      <p>Сохраняй полезные сайты, референсы, сервисы и статьи.</p>

      <form className="form" onSubmit={onSubmit}>
        <label>
          URL
          <input value={url} onChange={(event) => setUrl(event.target.value)} placeholder="https://example.com" />
        </label>
        <label>
          Краткое описание
          <textarea
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Можно оставить пустым, backend попробует получить описание сам"
          />
        </label>
        <button type="submit" disabled={loading}>{loading ? "Сохраняю..." : "Сохранить ссылку"}</button>
      </form>

      {status && <p className="status">{status}</p>}

      <div className="link-list">
        {links.map((link) => (
          <article className="link-card" key={link.id}>
            <a href={link.url} target="_blank" rel="noreferrer">{link.url}</a>
            <p>{link.description}</p>
            <button className="secondary" onClick={() => onDelete(link.id)}>Удалить</button>
          </article>
        ))}
      </div>
    </section>
  );
}
