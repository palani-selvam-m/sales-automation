import { useEffect, useState } from "react";
import { api } from "../api";
import type { Campaign, Lead, Tier } from "../types";
import { SignalBars } from "./SignalBars";
import { StatusBadge, TierBadge } from "./StatusBadge";

const TIERS: { key: Tier | "all"; label: string }[] = [
  { key: "all", label: "All" },
  { key: "qualified", label: "Qualified" },
  { key: "review", label: "Review" },
  { key: "rejected", label: "Rejected" },
];

function BucketBar({ label, value }: { label: string; value: number }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-xs text-ink/50">{label}</span>
      <SignalBars value={value} size="sm" />
    </div>
  );
}

function LeadRow({ lead }: { lead: Lead }) {
  const [open, setOpen] = useState(false);
  const a = lead.analysis;
  const contact = lead.contacts.find((c) => c.email || c.phone) ?? lead.contacts[0];
  return (
    <>
      <tr className="border-t border-ink/5 hover:bg-ink/[0.02]">
        <td className="px-4 py-2.5">
          <div className="font-display font-medium text-ink">{lead.company_name}</div>
          <div className="text-xs font-mono text-ink/40">{lead.domain}</div>
        </td>
        <td className="px-4 py-2.5 text-sm">
          {contact ? (
            <div>
              <div className="text-ink/80">{contact.name}</div>
              <div className="text-xs text-ink/40">{contact.title}</div>
            </div>
          ) : (
            <span className="text-ink/20">—</span>
          )}
        </td>
        <td className="px-4 py-2.5 text-xs font-mono text-ink/50">{contact?.email ?? "—"}</td>
        <td className="px-4 py-2.5">{a && <TierBadge tier={a.tier} />}</td>
        <td className="px-4 py-2.5">{a ? <SignalBars value={a.final_score} tier={a.tier} /> : "—"}</td>
        <td className="px-4 py-2.5 text-right">
          {a && (
            <button
              onClick={() => setOpen((o) => !o)}
              className="text-dial text-xs hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-dial rounded"
            >
              {open ? "Hide" : "Why? ▾"}
            </button>
          )}
        </td>
      </tr>
      {open && a && (
        <tr className="bg-ink/[0.02]">
          <td colSpan={6} className="px-6 py-4 text-sm">
            <div className="grid grid-cols-4 gap-4 mb-4 rounded border border-ink/10 bg-white p-3">
              <BucketBar label="Firmographic" value={a.firmographic_score} />
              <BucketBar label="Reachability" value={a.reachability_score} />
              <BucketBar label="Fit" value={a.fit_score} />
              <BucketBar label="Intent" value={a.intent_score} />
            </div>
            <p className="text-ink/80 mb-3 leading-relaxed">{a.reasoning}</p>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <div className="text-xs font-semibold text-signal-strong mb-1">
                  ✓ Matched criteria
                </div>
                <ul className="list-disc list-inside text-xs text-ink/60 space-y-0.5">
                  {a.matched_criteria.length ? (
                    a.matched_criteria.map((m, i) => <li key={i}>{m}</li>)
                  ) : (
                    <li className="text-ink/25 list-none">none</li>
                  )}
                </ul>
              </div>
              <div>
                <div className="text-xs font-semibold text-red-700 mb-1">⚑ Red flags</div>
                <ul className="list-disc list-inside text-xs text-ink/60 space-y-0.5">
                  {a.red_flags.length ? (
                    a.red_flags.map((m, i) => <li key={i}>{m}</li>)
                  ) : (
                    <li className="text-ink/25 list-none">none</li>
                  )}
                </ul>
              </div>
            </div>
            {a.business_model && (
              <div className="mt-3 text-xs font-mono text-ink/40">Model: {a.business_model}</div>
            )}
          </td>
        </tr>
      )}
    </>
  );
}

export function CampaignDetail({
  campaign,
  onBack,
}: {
  campaign: Campaign;
  onBack: () => void;
}) {
  const [tier, setTier] = useState<Tier | "all">("all");
  const [leads, setLeads] = useState<Lead[]>([]);
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);

  async function load() {
    setLoading(true);
    try {
      setLeads(await api.listLeads(campaign.id, tier === "all" ? undefined : tier));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tier, campaign.id, campaign.analyzed_leads]);

  async function exportExcel() {
    setExporting(true);
    try {
      await api.triggerExport(campaign.id);
      // Give the worker a moment, then open the download.
      setTimeout(() => window.open(api.downloadUrl(campaign.id), "_blank"), 1500);
    } finally {
      setExporting(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <button
            onClick={onBack}
            className="text-dial text-sm hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-dial rounded"
          >
            ← All campaigns
          </button>
          <h2 className="font-display text-xl font-semibold text-ink flex items-center gap-3">
            {campaign.name} <StatusBadge status={campaign.status} />
          </h2>
          <p className="text-sm text-ink/50 font-mono">
            {campaign.total_leads} pulled · {campaign.prefiltered_leads} passed rules ·{" "}
            <span className="text-signal-strong font-medium">
              {campaign.qualified_leads} qualified
            </span>{" "}
            · {campaign.review_leads} review
          </p>
        </div>
        <button
          onClick={exportExcel}
          disabled={exporting || campaign.qualified_leads + campaign.review_leads === 0}
          className="bg-dial hover:bg-dial-light text-white text-sm font-medium px-4 py-2 rounded disabled:opacity-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-dial focus-visible:ring-offset-2"
        >
          {exporting ? "Building…" : "Export to Excel"}
        </button>
      </div>

      {campaign.error && (
        <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded p-3">
          {campaign.error}
        </div>
      )}

      <div className="flex gap-1 border-b border-ink/10">
        {TIERS.map((t) => (
          <button
            key={t.key}
            onClick={() => setTier(t.key)}
            className={`px-3 py-2 text-sm font-medium border-b-2 -mb-px transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-dial rounded-t ${
              tier === t.key
                ? "border-dial text-dial"
                : "border-transparent text-ink/50 hover:text-ink/80"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-ink/10 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-ink/[0.04] text-ink/50 text-left">
            <tr>
              <th className="px-4 py-2.5 font-medium">Company</th>
              <th className="px-4 py-2.5 font-medium">Contact</th>
              <th className="px-4 py-2.5 font-medium">Email</th>
              <th className="px-4 py-2.5 font-medium">Tier</th>
              <th className="px-4 py-2.5 font-medium">Signal</th>
              <th className="px-4 py-2.5"></th>
            </tr>
          </thead>
          <tbody>
            {leads.map((l) => (
              <LeadRow key={l.id} lead={l} />
            ))}
          </tbody>
        </table>
        {loading && <p className="p-4 text-sm text-ink/40">Loading…</p>}
        {!loading && leads.length === 0 && (
          <p className="p-4 text-sm text-ink/40">
            No leads in this tier yet. Analysis may still be running.
          </p>
        )}
      </div>
    </div>
  );
}
