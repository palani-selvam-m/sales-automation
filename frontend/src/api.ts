import type { Campaign, CampaignCreate, Lead, Tier } from "./types";

const BASE = "/api/v1";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listCampaigns: () => req<Campaign[]>("/campaigns"),

  getCampaign: (id: string) => req<Campaign>(`/campaigns/${id}`),

  createCampaign: (payload: CampaignCreate) =>
    req<Campaign>("/campaigns", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listLeads: (id: string, tier?: Tier) =>
    req<Lead[]>(`/campaigns/${id}/leads${tier ? `?tier=${tier}&limit=500` : "?limit=500"}`),

  triggerExport: (id: string) =>
    req<{ status: string }>(`/campaigns/${id}/export`, { method: "POST" }),

  downloadUrl: (id: string) => `${BASE}/campaigns/${id}/export/download`,
};
