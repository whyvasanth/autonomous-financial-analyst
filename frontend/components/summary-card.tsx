export function SummaryCard({
  title,
  content,
  citationIds,
}: {
  title: string;
  content: string;
  citationIds?: string[];
}) {
  return (
    <section className="card">
      <h3 className="section-title">{title}</h3>
      <p className="mt-3 whitespace-pre-line text-slate-700">{content}</p>
      {citationIds && citationIds.length > 0 && (
        <p className="mt-3 text-xs text-slate-500">Citations: {citationIds.join(", ")}</p>
      )}
    </section>
  );
}
