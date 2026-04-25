import { useEffect, useState } from "react";
import Dashboard from "./pages/Dashboard";
import Profile from "./pages/Profile";
import Ideas from "./pages/Ideas";
import Builder from "./pages/Builder";
import Links from "./pages/Links";
import { initTelegramApp } from "./telegram";

type Page = "dashboard" | "profile" | "ideas" | "builder" | "links";

const nav: Array<{ id: Page; label: string }> = [
  { id: "dashboard", label: "Dashboard" },
  { id: "profile", label: "Profile" },
  { id: "ideas", label: "Ideas" },
  { id: "builder", label: "Builder" },
  { id: "links", label: "Links" }
];

export default function App() {
  const [page, setPage] = useState<Page>("dashboard");

  useEffect(() => {
    initTelegramApp();
  }, []);

  return (
    <main className="app-shell">
      <header className="hero">
        <p className="eyebrow">SMM Assistant</p>
        <h1>Mini App для контента</h1>
        <p>Профиль бренда, идеи, сценарии и полезные ссылки в одном рабочем кабинете.</p>
      </header>

      <nav className="tabs">
        {nav.map((item) => (
          <button
            key={item.id}
            className={page === item.id ? "active" : ""}
            onClick={() => setPage(item.id)}
          >
            {item.label}
          </button>
        ))}
      </nav>

      {page === "dashboard" && <Dashboard onNavigate={setPage} />}
      {page === "profile" && <Profile />}
      {page === "ideas" && <Ideas />}
      {page === "builder" && <Builder />}
      {page === "links" && <Links />}
    </main>
  );
}
