import type { Citation, SourcesResponse } from "@/types/report";

function CitationItem({ citation }: { citation: Citation }) {
  return (
    <article className="rounded-xl border border-slate-200 p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{citation.citation_id}</p>
      <h4 className="mt-1 text-sm font-semibold text-slate-900">{citation.source_title}</h4>
      <p className="mt-1 text-xs text-slate-600">Type: {citation.source_type}</p>
      <p className="mt-2 text-sm text-slate-700">{citation.snippet}</p>
      <a
        className="mt-2 inline-block text-xs font-medium text-teal-700 hover:underline"
        href={citation.source_url}
        target="_blank"
        rel="noreferrer"
      >
        Open source
      </a>
    </article>
  );
}

export function SourcesPanel({ sources }: { sources: SourcesResponse }) {
  return (
    <section className="card">
      <h3 className="section-title">Sources & Citations</h3>
      <p className="mt-1 text-sm text-slate-600">{sources.citations.length} citation(s) linked to this memo.</p>
      <div className="mt-4 grid gap-3 md:grid-cols-2">
        {sources.citations.map((citation) => (
          <CitationItem key={citation.citation_id} citation={citation} />
        ))}
      </div>
    </section>
  );
}
