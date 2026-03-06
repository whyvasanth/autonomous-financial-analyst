import type { Fundamentals } from "@/types/report";
import { TermLabel } from "@/components/sections";

function fmtCurrency(value: number | null, currency: string): string {
  if (value === null || Number.isNaN(value)) return "N/A";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0,
  }).format(value);
}

export function FundamentalsTable({ fundamentals }: { fundamentals: Fundamentals }) {
  return (
    <section className="card">
      <h3 className="section-title">Fundamentals</h3>
      <div className="mt-4 overflow-x-auto">
        <table className="w-full text-sm">
          <tbody>
            <tr className="border-b border-slate-100">
              <td className="py-2 font-medium text-slate-600">
                <TermLabel label="Revenue" help="Total money the company made from its core business." />
              </td>
              <td className="py-2 text-right">{fmtCurrency(fundamentals.revenue, fundamentals.currency)}</td>
            </tr>
            <tr className="border-b border-slate-100">
              <td className="py-2 font-medium text-slate-600">
                <TermLabel label="Net Income" help="Profit after all expenses and taxes are paid." />
              </td>
              <td className="py-2 text-right">{fmtCurrency(fundamentals.net_income, fundamentals.currency)}</td>
            </tr>
            <tr className="border-b border-slate-100">
              <td className="py-2 font-medium text-slate-600">
                <TermLabel label="EPS" help="Earnings per share: profit allocated to each share." />
              </td>
              <td className="py-2 text-right">{fundamentals.eps ?? "N/A"}</td>
            </tr>
            <tr>
              <td className="py-2 font-medium text-slate-600">
                <TermLabel label="Period" help="The reporting date these numbers correspond to." />
              </td>
              <td className="py-2 text-right">{fundamentals.period ?? "N/A"}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  );
}