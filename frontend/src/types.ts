export interface ICPFilter {
  industries: string[];
  locations: string[];
  employee_ranges: string[];
  seniorities: string[];
  titles: string[];
  keywords: string[];
  per_page: number;
  max_pages: number;
}

export interface FirmographicRules {
  min_revenue: number | null;
  max_revenue: number | null;
  min_headcount: number | null;
  max_headcount: number | null;
  allowed_industries: string[];
  allowed_locations: string[];
  competitor_domains: string[];
  existing_customer_domains: string[];
  require_reachable_contact: boolean;
}

export interface ScoringWeights {
  firmographic: number;
  reachability: number;
  business_fit: number;
  intent: number;
}

export interface Criteria {
  rules: FirmographicRules;
  weights: ScoringWeights;
  icp_description: string;
  reference_case_study: string;
}

export interface CampaignCreate {
  name: string;
  icp_filter: ICPFilter;
  criteria: Criteria;
}

export type CampaignStatus =
  | "pending"
  | "fetching"
  | "prefiltering"
  | "analyzing"
  | "scoring"
  | "exporting"
  | "complete"
  | "failed";

export interface Campaign {
  id: string;
  name: string;
  status: CampaignStatus;
  error: string | null;
  total_leads: number;
  prefiltered_leads: number;
  analyzed_leads: number;
  qualified_leads: number;
  review_leads: number;
  rejected_leads: number;
  created_at: string | null;
  updated_at: string | null;
}

export interface Contact {
  name: string;
  title: string | null;
  email: string | null;
  phone: string | null;
  linkedin_url: string | null;
  seniority: string | null;
  email_verified: boolean;
}

export type Tier = "qualified" | "review" | "rejected";

export interface Analysis {
  fit_score: number;
  intent_score: number;
  firmographic_score: number;
  reachability_score: number;
  final_score: number;
  tier: Tier;
  business_model: string | null;
  revenue_signal: string | null;
  reasoning: string;
  matched_criteria: string[];
  red_flags: string[];
}

export interface Lead {
  id: string;
  company_name: string;
  domain: string | null;
  website_url: string | null;
  revenue: number | null;
  headcount: number | null;
  industry: string | null;
  location: string | null;
  stage: string;
  prefilter_reason: string | null;
  contacts: Contact[];
  analysis: Analysis | null;
}
