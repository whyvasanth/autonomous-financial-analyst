import type { NewsTopic } from "@/types/report";

export function NewsTopics({ topics }: { topics: NewsTopic[] }) {
  return (
    <section className="card">
      <h3 className="section-title">News Themes</h3>
      <div className="mt-4 grid gap-3 md:grid-cols-2">
        {topics.map((topic) => (
          <article key={topic.topic} className="rounded-xl border border-slate-200 p-3">
            <h4 className="font-semibold text-slate-900">{topic.topic}</h4>
            <p className="mt-1 text-sm text-slate-600">{topic.summary}</p>
            <ul className="mt-2 space-y-1 text-sm text-slate-700">
              {topic.headlines.slice(0, 3).map((headline) => (
                <li key={headline}>� {headline}</li>
              ))}
            </ul>
            {topic.citation_ids.length > 0 && (
              <p className="mt-2 text-xs text-slate-500">Citations: {topic.citation_ids.join(", ")}</p>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}
