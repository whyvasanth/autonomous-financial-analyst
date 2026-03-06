export function RecommendationCard({ recommendation, confidence }: { recommendation: string; confidence: number }) {
  const tone =
    recommendation === "BUY"
      ? "bg-emerald-50 text-emerald-800 border-emerald-200"
      : recommendation === "SELL"
        ? "bg-rose-50 text-rose-800 border-rose-200"
        : "bg-amber-50 text-amber-900 border-amber-200";

  return (
    <section className={`card border ${tone}`}>
      <h3 className="section-title">Recommendation</h3>
      <p className="mt-3 text-3xl font-bold [font-family:var(--font-heading)]">{recommendation}</p>
      <p className="mt-1 text-sm">Confidence: {(confidence * 100).toFixed(0)}%</p>
    </section>
  );
}
