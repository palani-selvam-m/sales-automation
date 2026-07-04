import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import { CampaignDetail } from "./components/CampaignDetail";
import { CampaignForm } from "./components/CampaignForm";
import { CampaignList } from "./components/CampaignList";
import type { Campaign } from "./types";

export default function App() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      setCampaigns(await api.listCampaigns());
      setError(null);
    } catch (e) {
      setError(String(e));
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const selected = campaigns.find((c) => c.id === selectedId) ?? null;

  return (
    <div className="min-h-screen">
      <header className="border-b border-ink/10 bg-paper">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="flex items-end gap-[2px] text-dial" aria-hidden="true">
              <span className="w-[3px] h-2 bg-current rounded-sm" />
              <span className="w-[3px] h-3 bg-current rounded-sm" />
              <span className="w-[3px] h-4 bg-current rounded-sm" />
              <span className="w-[3px] h-5 bg-current rounded-sm" />
            </span>
            <div>
              <h1 className="font-display text-lg font-semibold text-ink tracking-tight">
                Lead Console
              </h1>
              <p className="text-xs text-ink/50">Apollo + web-search sourcing, AI-qualified</p>
            </div>
          </div>
          {!selected && (
            <button
              onClick={() => setDrawerOpen(true)}
              className="bg-dial hover:bg-dial-light text-white px-4 py-2 rounded text-sm font-medium focus:outline-none focus-visible:ring-2 focus-visible:ring-dial focus-visible:ring-offset-2"
            >
              + New campaign
            </button>
          )}
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-6 space-y-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded p-3">
            Cannot reach API: {error}
          </div>
        )}

        {selected ? (
          <CampaignDetail campaign={selected} onBack={() => setSelectedId(null)} />
        ) : (
          <CampaignList campaigns={campaigns} onSelect={setSelectedId} />
        )}
      </main>

      <CampaignForm
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        onCreated={() => {
          setDrawerOpen(false);
          refresh();
        }}
      />
    </div>
  );
}
