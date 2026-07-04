import { useState } from "react";
import { api } from "../api";
import { defaultCampaign } from "../defaults";
import type { CampaignCreate } from "../types";

/** Turn a comma/newline separated string into a trimmed list. */
const toList = (s: string): string[] =>
  s
    .split(/[,\n]/)
    .map((x) => x.trim())
    .filter(Boolean);

const fromList = (l: string[]): string => l.join(", ");

const label = "block text-sm font-medium text-ink/70 mb-1";
const input =
  "w-full rounded border border-ink/15 bg-white px-3 py-2 text-sm font-mono focus:border-dial focus:outline-none focus-visible:ring-2 focus-visible:ring-dial/30";
const textInput =
  "w-full rounded border border-ink/15 bg-white px-3 py-2 text-sm font-sans focus:border-dial focus:outline-none focus-visible:ring-2 focus-visible:ring-dial/30";

function Section({
  n,
  title,
  children,
}: {
  n: number;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <fieldset className="space-y-3">
      <legend className="flex items-center gap-2 mb-2">
        <span className="flex h-5 w-5 items-center justify-center rounded-full bg-ink text-paper text-[11px] font-mono">
          {n}
        </span>
        <span className="font-display font-medium text-ink">{title}</span>
      </legend>
      {children}
    </fieldset>
  );
}

export function CampaignForm({
  open,
  onClose,
  onCreated,
}: {
  open: boolean;
  onClose: () => void;
  onCreated: () => void;
}) {
  const [form, setForm] = useState<CampaignCreate>(defaultCampaign);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const setIcp = (patch: Partial<CampaignCreate["icp_filter"]>) =>
    setForm((f) => ({ ...f, icp_filter: { ...f.icp_filter, ...patch } }));
  const setRules = (patch: Partial<CampaignCreate["criteria"]["rules"]>) =>
    setForm((f) => ({
      ...f,
      criteria: { ...f.criteria, rules: { ...f.criteria.rules, ...patch } },
    }));
  const setCriteria = (patch: Partial<CampaignCreate["criteria"]>) =>
    setForm((f) => ({ ...f, criteria: { ...f.criteria, ...patch } }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await api.createCampaign(form);
      setForm(defaultCampaign);
      onCreated();
    } catch (err) {
      setError(String(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <div
        className={`fixed inset-0 z-30 bg-ink/40 transition-opacity duration-300 ${
          open ? "opacity-100" : "pointer-events-none opacity-0"
        }`}
        onClick={onClose}
        aria-hidden="true"
      />
      <aside
        className={`fixed right-0 top-0 z-40 h-full w-full max-w-lg transform bg-paper shadow-xl transition-transform duration-300 ${
          open ? "translate-x-0" : "translate-x-full"
        }`}
        role="dialog"
        aria-modal="true"
        aria-label="New campaign"
      >
        <form onSubmit={submit} className="flex h-full flex-col">
          <div className="flex items-center justify-between border-b border-ink/10 px-6 py-4">
            <h2 className="font-display text-lg font-semibold text-ink">New campaign</h2>
            <button
              type="button"
              onClick={onClose}
              className="rounded p-1 text-ink/50 hover:text-ink focus:outline-none focus-visible:ring-2 focus-visible:ring-dial"
              aria-label="Close"
            >
              ✕
            </button>
          </div>

          <div className="flex-1 overflow-y-auto px-6 py-5 space-y-6">
            <Section n={1} title="Name">
              <input
                className={textInput}
                required
                value={form.name}
                onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                placeholder="Q3 Logistics — South India"
              />
            </Section>

            <Section n={2} title="Sourcing filters">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className={label}>Industries</label>
                  <input
                    className={textInput}
                    value={fromList(form.icp_filter.industries)}
                    onChange={(e) => setIcp({ industries: toList(e.target.value) })}
                    placeholder="logistics, supply chain"
                  />
                </div>
                <div>
                  <label className={label}>Locations</label>
                  <input
                    className={textInput}
                    value={fromList(form.icp_filter.locations)}
                    onChange={(e) => setIcp({ locations: toList(e.target.value) })}
                    placeholder="India, United States"
                  />
                </div>
                <div>
                  <label className={label}>Employee ranges</label>
                  <input
                    className={input}
                    value={fromList(form.icp_filter.employee_ranges)}
                    onChange={(e) => setIcp({ employee_ranges: toList(e.target.value) })}
                    placeholder="51,200"
                  />
                </div>
                <div>
                  <label className={label}>Seniorities</label>
                  <input
                    className={textInput}
                    value={fromList(form.icp_filter.seniorities)}
                    onChange={(e) => setIcp({ seniorities: toList(e.target.value) })}
                    placeholder="director, vp, c_suite"
                  />
                </div>
                <div>
                  <label className={label}>Titles</label>
                  <input
                    className={textInput}
                    value={fromList(form.icp_filter.titles)}
                    onChange={(e) => setIcp({ titles: toList(e.target.value) })}
                    placeholder="Head of Operations"
                  />
                </div>
                <div>
                  <label className={label}>Max pages (25/page)</label>
                  <input
                    type="number"
                    className={input}
                    value={form.icp_filter.max_pages}
                    onChange={(e) => setIcp({ max_pages: Number(e.target.value) })}
                  />
                </div>
              </div>
            </Section>

            <Section n={3} title="Qualification rules">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className={label}>Min revenue</label>
                  <input
                    type="number"
                    className={input}
                    value={form.criteria.rules.min_revenue ?? ""}
                    onChange={(e) =>
                      setRules({ min_revenue: e.target.value ? Number(e.target.value) : null })
                    }
                  />
                </div>
                <div>
                  <label className={label}>Max revenue</label>
                  <input
                    type="number"
                    className={input}
                    value={form.criteria.rules.max_revenue ?? ""}
                    onChange={(e) =>
                      setRules({ max_revenue: e.target.value ? Number(e.target.value) : null })
                    }
                  />
                </div>
                <div>
                  <label className={label}>Min headcount</label>
                  <input
                    type="number"
                    className={input}
                    value={form.criteria.rules.min_headcount ?? ""}
                    onChange={(e) =>
                      setRules({ min_headcount: e.target.value ? Number(e.target.value) : null })
                    }
                  />
                </div>
                <div>
                  <label className={label}>Max headcount</label>
                  <input
                    type="number"
                    className={input}
                    value={form.criteria.rules.max_headcount ?? ""}
                    onChange={(e) =>
                      setRules({ max_headcount: e.target.value ? Number(e.target.value) : null })
                    }
                  />
                </div>
                <div className="col-span-2">
                  <label className={label}>Competitor domains (exclude)</label>
                  <input
                    className={textInput}
                    value={fromList(form.criteria.rules.competitor_domains)}
                    onChange={(e) => setRules({ competitor_domains: toList(e.target.value) })}
                    placeholder="competitor1.com, competitor2.com"
                  />
                </div>
                <div className="col-span-2">
                  <label className={label}>Existing customers (exclude)</label>
                  <input
                    className={textInput}
                    value={fromList(form.criteria.rules.existing_customer_domains)}
                    onChange={(e) =>
                      setRules({ existing_customer_domains: toList(e.target.value) })
                    }
                    placeholder="client1.com, client2.com"
                  />
                </div>
              </div>
              <label className="flex items-center gap-2 text-sm text-ink/70">
                <input
                  type="checkbox"
                  checked={form.criteria.rules.require_reachable_contact}
                  onChange={(e) => setRules({ require_reachable_contact: e.target.checked })}
                />
                Require a reachable decision-maker (email/phone)
              </label>
            </Section>

            <Section n={4} title="AI guidance">
              <div>
                <label className={label}>ICP description</label>
                <textarea
                  className={textInput}
                  rows={3}
                  value={form.criteria.icp_description}
                  onChange={(e) => setCriteria({ icp_description: e.target.value })}
                  placeholder="We sell cloud telephony / bulk messaging to mid-market B2B companies with multi-branch operations that run high outbound call/SMS volumes..."
                />
              </div>
              <div>
                <label className={label}>Reference case study</label>
                <textarea
                  className={textInput}
                  rows={2}
                  value={form.criteria.reference_case_study}
                  onChange={(e) => setCriteria({ reference_case_study: e.target.value })}
                  placeholder="We helped a 300-person logistics firm cut missed-delivery calls 40% with automated SMS + IVR..."
                />
              </div>
            </Section>
          </div>

          <div className="border-t border-ink/10 px-6 py-4">
            {error && <p className="mb-3 text-sm text-red-600">{error}</p>}
            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded bg-dial hover:bg-dial-light text-white font-medium px-5 py-2.5 disabled:opacity-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-dial focus-visible:ring-offset-2"
            >
              {submitting ? "Starting…" : "Launch campaign →"}
            </button>
          </div>
        </form>
      </aside>
    </>
  );
}
