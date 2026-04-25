import { FormEvent, useEffect, useState } from "react";
import { BrandProfile, getProfile, saveProfile } from "../api";

const emptyProfile: BrandProfile = {
  brand_name: "",
  niche: "",
  audience: "",
  tone_of_voice: "",
  content_goals: "",
  visual_style: "",
  constraints: ""
};

export default function Profile() {
  const [profile, setProfile] = useState<BrandProfile>(emptyProfile);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getProfile()
      .then(setProfile)
      .catch((error) => setStatus(error.message));
  }, []);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setStatus("");
    try {
      const saved = await saveProfile(profile);
      setProfile(saved);
      setStatus("Профиль сохранен.");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Не удалось сохранить профиль.");
    } finally {
      setLoading(false);
    }
  }

  function update(field: keyof BrandProfile, value: string) {
    setProfile((current) => ({ ...current, [field]: value }));
  }

  return (
    <section className="card">
      <h2>Profile</h2>
      <p>Заполни профиль один раз, чтобы AI генерировал идеи в стиле бренда.</p>

      <form className="form" onSubmit={onSubmit}>
        <label>
          Название бренда
          <input value={profile.brand_name} onChange={(event) => update("brand_name", event.target.value)} />
        </label>
        <label>
          Ниша
          <input value={profile.niche} onChange={(event) => update("niche", event.target.value)} />
        </label>
        <label>
          Целевая аудитория
          <textarea value={profile.audience} onChange={(event) => update("audience", event.target.value)} />
        </label>
        <label>
          Tone of voice
          <input value={profile.tone_of_voice} onChange={(event) => update("tone_of_voice", event.target.value)} />
        </label>
        <label>
          Цели контента
          <input value={profile.content_goals} onChange={(event) => update("content_goals", event.target.value)} />
        </label>
        <label>
          Визуальный стиль
          <input value={profile.visual_style} onChange={(event) => update("visual_style", event.target.value)} />
        </label>
        <label>
          Ограничения
          <textarea value={profile.constraints} onChange={(event) => update("constraints", event.target.value)} />
        </label>

        <button type="submit" disabled={loading}>{loading ? "Сохраняю..." : "Сохранить профиль"}</button>
      </form>

      {status && <p className="status">{status}</p>}
    </section>
  );
}
