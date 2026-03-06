import { ReportDashboard } from "@/components/report-dashboard";

export default function ReportPage({ params }: { params: { runId: string } }) {
  return (
    <main className="py-8">
      <ReportDashboard runId={params.runId} />
    </main>
  );
}
