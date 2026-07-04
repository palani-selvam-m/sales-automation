import type { CampaignCreate } from "./types";

/** Sensible starting values for a new campaign form. */
export const defaultCampaign: CampaignCreate = {
  name: "",
  icp_filter: {
    industries: [],
    locations: [],
    employee_ranges: ["51,200", "201,500"],
    seniorities: ["director", "vp", "c_suite"],
    titles: [],
    keywords: [],
    per_page: 25,
    max_pages: 4,
  },
  criteria: {
    rules: {
      min_revenue: 5_000_000,
      max_revenue: 500_000_000,
      min_headcount: 50,
      max_headcount: 1000,
      allowed_industries: [],
      allowed_locations: [],
      competitor_domains: [],
      existing_customer_domains: [],
      require_reachable_contact: false,
    },
    weights: {
      firmographic: 25,
      reachability: 15,
      business_fit: 40,
      intent: 20,
    },
    icp_description: "",
    reference_case_study: "",
  },
};

export const STATUS_STEPS = [
  "pending",
  "fetching",
  "prefiltering",
  "analyzing",
  "exporting",
  "complete",
] as const;
