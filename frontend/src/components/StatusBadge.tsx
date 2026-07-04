import type { CampaignStatus, Tier } from "../types";
import { TIER_COLOR } from "./SignalBars";

const ACTIVE_STATUSES: CampaignStatus[] = ["fetching", "prefiltering", "analyzing", "scoring", "exporting"];

const STATUS_STYLE: Record<CampaignStatus, { dot: string; text: string }> = {
  pending: { dot: "bg-ink/30", text: "text-ink/60" },
  fetching: { dot: "bg-dial", text: "text-dial" },
  prefiltering: { dot: "bg-dial", text: "text-dial" },
  analyzing: { dot: "bg-dial", text: "text-dial" },
  scoring: { dot: "bg-dial", text: "text-dial" },
  exporting: { dot: "bg-signal-mid", text: "text-signal-mid" },
  complete: { dot: "bg-signal-strong", text: "text-signal-strong" },
  failed: { dot: "bg-red-600", text: "text-red-700" },
};

export function StatusBadge({ status }: { status: CampaignStatus }) {
  const style = STATUS_STYLE[status];
  const active = ACTIVE_STATUSES.includes(status);
  return (
    <span className={`inline-flex items-center gap-1.5 text-xs font-medium ${style.text}`}>
      <span
        className={`h-1.5 w-1.5 rounded-full ${style.dot} ${active ? "animate-signal-pulse" : ""}`}
      />
      {status}
    </span>
  );
}

export function TierBadge({ tier }: { tier: Tier }) {
  return (
    <span
      className="inline-flex items-center gap-1 rounded border px-2 py-0.5 text-xs font-semibold uppercase tracking-wide"
      style={{ color: TIER_COLOR[tier], borderColor: `${TIER_COLOR[tier]}55` }}
    >
      {tier}
    </span>
  );
}
