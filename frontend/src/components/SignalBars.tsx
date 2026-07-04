import type { Tier } from "../types";

/** Shared tier -> color mapping. A score is a signal strength: this is the one
 *  visual motif reused across tier badges, lead scores, and bucket breakdowns. */
export const TIER_COLOR: Record<Tier, string> = {
  qualified: "#1B8A5A",
  review: "#C97A2B",
  rejected: "#9AA3B2",
};

const BAR_HEIGHTS = [5, 8, 11, 14];

function tierFromValue(value: number): Tier {
  if (value >= 75) return "qualified";
  if (value >= 50) return "review";
  return "rejected";
}

function barsLit(value: number): number {
  if (value <= 0) return 0;
  return Math.max(1, Math.min(4, Math.ceil(value / 25)));
}

/** A 0-100 score rendered as signal-strength bars, colored by tier. */
export function SignalBars({
  value,
  tier,
  showValue = true,
  size = "md",
}: {
  value: number;
  tier?: Tier;
  showValue?: boolean;
  size?: "sm" | "md";
}) {
  const resolvedTier = tier ?? tierFromValue(value);
  const color = TIER_COLOR[resolvedTier];
  const lit = barsLit(value);
  const scale = size === "sm" ? 0.7 : 1;

  return (
    <div className="inline-flex items-center gap-1.5">
      <div className="flex items-end gap-[2px]" aria-hidden="true">
        {BAR_HEIGHTS.map((h, i) => (
          <span
            key={i}
            className="w-[3px] rounded-sm transition-colors"
            style={{
              height: h * scale,
              backgroundColor: i < lit ? color : "#E4E0D5",
            }}
          />
        ))}
      </div>
      {showValue && (
        <span className="font-mono font-tabular text-xs text-ink/70">{Math.round(value)}</span>
      )}
    </div>
  );
}

/** A compact, fully-lit signal icon paired with a count — for category totals
 *  (e.g. "14 qualified") rather than a 0-100 score. */
export function SignalDot({ tier, count }: { tier: Tier; count: number }) {
  const color = TIER_COLOR[tier];
  return (
    <div className="inline-flex items-center gap-1.5">
      <div className="flex items-end gap-[2px]" aria-hidden="true">
        {BAR_HEIGHTS.map((h, i) => (
          <span
            key={i}
            className="w-[3px] rounded-sm"
            style={{ height: h * 0.7, backgroundColor: count > 0 ? color : "#E4E0D5" }}
          />
        ))}
      </div>
      <span className="font-mono font-tabular text-sm text-ink">{count}</span>
    </div>
  );
}
