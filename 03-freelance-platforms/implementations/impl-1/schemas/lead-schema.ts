/**
 * lead-schema.ts — TypeScript type definitions for the Freelance Lead Monitor
 *
 * Import these types in scripts/ for type safety.
 * These mirror the Google Sheets column schemas exactly.
 */

// ---------------------------------------------------------------------------
// Core job types
// ---------------------------------------------------------------------------

export type Platform = "upwork" | "freelancer" | "guru" | "pph" | "unknown";

export type BudgetAssessment = "low" | "fair" | "good" | "excellent" | "unknown";

export type JobStatus =
  | "new"
  | "reviewed"
  | "applied"
  | "skipped"
  | "hired"
  | "declined";

export type ProposalStatus =
  | "pending_review"
  | "approved"
  | "edited"
  | "submitted"
  | "skipped"
  | "withdrawn";

export type ProposalOutcome = "hired" | "declined" | "no_response" | "";

// ---------------------------------------------------------------------------
// Raw RSS job (before dedup and scoring)
// ---------------------------------------------------------------------------

export interface RawJob {
  /** Stable unique ID: platform_base64url(link) */
  job_id: string;
  platform: Platform;
  title: string;
  url: string;
  description: string;
  budget: string;
  category: string;
  published_at: string; // ISO 8601
  fetched_at: string; // ISO 8601
}

// ---------------------------------------------------------------------------
// Scored job (after AI scoring)
// ---------------------------------------------------------------------------

export interface ScoredJob extends RawJob {
  score: number; // 1-10
  score_rationale: string;
  key_skills: string; // comma-separated
  budget_assessment: BudgetAssessment;
  red_flags: string; // comma-separated
  scored_at: string; // ISO 8601
}

// ---------------------------------------------------------------------------
// jobs_seen tab row
// ---------------------------------------------------------------------------

export interface SeenJobRow {
  job_id: string;
  platform: Platform;
  seen_at: string; // ISO 8601
}

// ---------------------------------------------------------------------------
// jobs_log tab row
// ---------------------------------------------------------------------------

export interface JobLogRow {
  job_id: string;
  platform: Platform;
  title: string;
  url: string;
  budget: string;
  score: number;
  score_rationale: string;
  key_skills: string;
  budget_assessment: BudgetAssessment;
  red_flags: string;
  published_at: string;
  scored_at: string;
  status: JobStatus;
}

// ---------------------------------------------------------------------------
// proposals tab row
// ---------------------------------------------------------------------------

export interface ProposalRow {
  job_id: string;
  platform: Platform;
  title: string;
  url: string;
  budget: string;
  score: number;
  score_rationale: string;
  proposal_text: string;
  hook_question: string;
  estimated_hours: number;
  suggested_rate: string;
  status: ProposalStatus;
  generated_at: string; // ISO 8601

  // Filled in manually after submission
  submitted_at?: string; // ISO 8601
  client_viewed?: boolean;
  client_replied?: boolean;
  outcome?: ProposalOutcome;
  notes?: string;
}

// ---------------------------------------------------------------------------
// Pipeline result (full object flowing through n8n)
// ---------------------------------------------------------------------------

export interface PipelineResult extends ScoredJob {
  // Proposal data (only present if score >= threshold)
  proposal_text?: string;
  hook_question?: string;
  estimated_hours?: number;
  suggested_rate?: string;
  proposal_status?: ProposalStatus;
  proposal_generated_at?: string;
}

// ---------------------------------------------------------------------------
// n8n Config node output
// ---------------------------------------------------------------------------

export interface WorkflowConfig {
  SHEET_ID: string;
  SHEET_SEEN_TAB: string;
  SHEET_LOG_TAB: string;
  SHEET_PROPOSALS_TAB: string;
  SCORE_THRESHOLD: number;
  MAX_JOBS_PER_RUN: number;
  TELEGRAM_CHAT_ID: string;
}

// ---------------------------------------------------------------------------
// Telegram callback data
// ---------------------------------------------------------------------------

export type TelegramAction = "approve" | "edit" | "skip" | "priority";

export interface TelegramCallback {
  action: TelegramAction;
  job_id: string;
  chat_id: string;
  message_id: string;
  from_user: string;
}

// ---------------------------------------------------------------------------
// OpenRouter API types
// ---------------------------------------------------------------------------

export interface OpenRouterMessage {
  role: "system" | "user" | "assistant";
  content: string;
}

export interface OpenRouterRequest {
  model: string;
  messages: OpenRouterMessage[];
}

export interface OpenRouterChoice {
  index: number;
  message: {
    role: string;
    content: string;
  };
  finish_reason: string;
}

export interface OpenRouterResponse {
  id: string;
  model: string;
  choices: OpenRouterChoice[];
  usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

// ---------------------------------------------------------------------------
// Metrics / analytics types
// ---------------------------------------------------------------------------

export interface PipelineMetrics {
  date: string; // YYYY-MM-DD
  platform: Platform;
  jobs_fetched: number;
  jobs_new: number;
  jobs_scored: number;
  jobs_above_threshold: number;
  proposals_generated: number;
  proposals_sent: number;
  avg_score: number;
  api_cost_usd: number;
}
