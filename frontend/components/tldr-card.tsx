export function TldrCard({
  companyName,
  recommendation,
  businessOverview,
  newsSummary,
}: {
  companyName: string;
  recommendation: string;
  businessOverview: string;
  newsSummary: string;
}) {
  return (
    <section className="card border border-teal-100 bg-teal-50/50">
      <h2 className="section-title">TL;DR</h2>
      <div className="mt-3 space-y-2 text-sm text-slate-800">
        <p>
          <span className="font-semibold">What the company does:</span> {businessOverview.slice(0, 170)}...
        </p>
        <p>
          <span className="font-semibold">What changed recently:</span> {newsSummary.slice(0, 170)}...
        </p>
        <p>
          <span className="font-semibold">Current view:</span> For {companyName}, the model currently says
          <span className="ml-1 rounded-full bg-white px-2 py-0.5 font-semibold text-teal-700">{recommendation}</span>.
        </p>
      </div>
    </section>
  );
}