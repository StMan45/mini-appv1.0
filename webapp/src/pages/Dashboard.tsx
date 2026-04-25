type Props = {
  onNavigate: (page: "profile" | "ideas" | "builder" | "links") => void;
};

type DashboardPage = Parameters<Props["onNavigate"]>[0];

const actions: Array<{
  title: string;
  description: string;
  page: DashboardPage;
}> = [
  {
    title: "Заполнить профиль",
    description: "Ниша, ЦА, tone of voice, цели и визуальный стиль.",
    page: "profile"
  },
  {
    title: "Сгенерировать идеи",
    description: "Идеи для Stories, Reels, post и carousel.",
    page: "ideas"
  },
  {
    title: "Собрать сценарий",
    description: "Stories по слайдам или Reels с hook, captions и CTA.",
    page: "builder"
  },
  {
    title: "Сохранить ссылки",
    description: "Личная библиотека полезных сайтов и референсов.",
    page: "links"
  }
];

export default function Dashboard({ onNavigate }: Props) {
  return (
    <section className="grid">
      {actions.map((action) => (
        <button className="card card-button" key={action.title} onClick={() => onNavigate(action.page)}>
          <h2>{action.title}</h2>
          <p>{action.description}</p>
        </button>
      ))}
    </section>
  );
}
