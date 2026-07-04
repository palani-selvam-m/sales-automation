import type { Campaign } from "../types";
import { SignalDot } from "./SignalBars";
import { StatusBadge } from "./StatusBadge";

function Progress({ c }: { c: Campaign }) {
  if (c.total_leads === 0) return <span className="text-ink/30 text-xs">—</span>;
  const pct = Math.round((c.analyzed_leads / c.total_leads) * 100);
  return (
    <div className="w-32">
      <div className="h-1.5 bg-ink/10 rounded overflow-hidden">
        <div className="h-full bg-dial" style={{ width: `${pct}%` }} />
      </div>
      <span className="text-[11px] font-mono text-ink/50">
        {c.analyzed_leads}/{c.total_leads} analyzed
      </span>
    </div>
  );
}

export function CampaignList({
  campaigns,
  onSelect,
}: {
  campaigns: Campaign[];
  onSelect: (id: string) => void;
}) {
  if (campaigns.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-ink/20 bg-white/40 p-10 text-center">
        <p className="font-display text-lg text-ink/70">No campaigns yet</p>
        <p className="mt-1 text-sm text-ink/50">
          Launch one to start sourcing and qualifying leads.
        </p>
      </div>
    );
  }
  return (
    <div className="bg-white rounded-lg shadow-sm border border-ink/10 overflow-hidden">
      <table className="w-full text-sm">
        <thead className="bg-ink/[0.04] text-ink/50 text-left">
          <tr>
            <th className="px-4 py-2.5 font-medium">Campaign</th>
            <th className="px-4 py-2.5 font-medium">Status</th>
            <th className="px-4 py-2.5 font-medium">Progress</th>
            <th className="px-4 py-2.5 font-medium text-center">Qualified</th>
            <th className="px-4 py-2.5 font-medium text-center">Review</th>
            <th className="px-4 py-2.5 font-medium text-center">Rejected</th>
            <th className="px-4 py-2.5"></th>
          </tr>
        </thead>
        <tbody>
          {campaigns.map((c) => (
            <tr key={c.id} className="border-t border-ink/5 hover:bg-ink/[0.02]">
              <td className="px-4 py-3 font-display font-medium text-ink">{c.name}</td>
              <td className="px-4 py-3">
                <StatusBadge status={c.status} />
              </td>
              <td className="px-4 py-3">
                <Progress c={c} />
              </td>
              <td className="px-4 py-3 text-center">
                <div className="flex justify-center">
                  <SignalDot tier="qualified" count={c.qualified_leads} />
                </div>
              </td>
              <td className="px-4 py-3 text-center">
                <div className="flex justify-center">
                  <SignalDot tier="review" count={c.review_leads} />
                </div>
              </td>
              <td className="px-4 py-3 text-center">
                <div className="flex justify-center">
                  <SignalDot tier="rejected" count={c.rejected_leads} />
                </div>
              </td>
              <td className="px-4 py-3 text-right">
                <button
                  onClick={() => onSelect(c.id)}
                  className="text-dial hover:text-dial-light font-medium focus:outline-none focus-visible:ring-2 focus-visible:ring-dial focus-visible:ring-offset-1 rounded"
                >
                  View leads →
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
