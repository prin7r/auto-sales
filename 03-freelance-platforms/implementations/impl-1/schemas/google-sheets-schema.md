# Google Sheets Schema — Freelance Lead Tracker

Create a Google Sheet named **"Freelance Lead Tracker"** with these three tabs.

---

## Tab 1: `jobs_seen` (Deduplication Store)

Purpose: Tracks every job ID ever seen to prevent re-processing and duplicate alerts.

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `job_id` | String | Unique job ID (platform_base64url) | `upwork_abc123XYZ789` |
| `platform` | String | Source platform | `upwork` |
| `seen_at` | DateTime | When first seen | `2026-04-16T10:30:00Z` |

**Setup:**
- Row 1: headers (exactly as above)
- No formula columns
- Sort: leave unsorted (append-only)
- Freeze row 1

---

## Tab 2: `jobs_log` (Full Audit Trail)

Purpose: Every processed job with AI scoring data. Your analytics base.

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `job_id` | String | Unique job identifier | `upwork_abc123` |
| `platform` | String | Source platform | `upwork`, `freelancer`, `guru`, `pph` |
| `title` | String | Job title (max 200 chars) | `Marketing Analytics Expert Needed` |
| `url` | URL | Direct link to job posting | `https://upwork.com/jobs/~123` |
| `budget` | String | Budget as stated in listing | `$3,000-5,000` |
| `score` | Number | AI score 1-10 | `8` |
| `score_rationale` | String | One-sentence AI reasoning | `Strong BI fit, good budget` |
| `key_skills` | String | Comma-separated skills detected | `Tableau, SQL, BigQuery` |
| `budget_assessment` | String | AI budget category | `good` |
| `red_flags` | String | Comma-separated warnings | `vague_requirements` |
| `published_at` | DateTime | When posted on platform | `2026-04-16T08:00:00Z` |
| `scored_at` | DateTime | When our system processed it | `2026-04-16T10:30:00Z` |
| `status` | String | Lifecycle status | `new`, `reviewed`, `applied`, `skipped` |

**Setup:**
- Row 1: headers
- Freeze row 1
- Conditional formatting: color `score` column (red=1-4, yellow=5-6, green=7-10)
- Add filter on row 1 for easy filtering

**Useful Filters:**
- `score >= 7` → high-quality leads
- `platform = upwork` → Upwork only
- `status = new` → unreviewed leads
- Today's date in `scored_at` → today's activity

---

## Tab 3: `proposals` (Proposal Tracker)

Purpose: Generated proposals awaiting review or tracking their submission status.

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `job_id` | String | Job identifier (matches jobs_log) | `upwork_abc123` |
| `platform` | String | Source platform | `upwork` |
| `title` | String | Job title | `Marketing Analytics...` |
| `url` | URL | Job URL | `https://upwork.com/...` |
| `budget` | String | Job budget | `$3,000-5,000` |
| `score` | Number | AI score | `8` |
| `score_rationale` | String | AI reasoning | `Strong BI fit` |
| `proposal_text` | String (long) | Generated proposal draft | `Your attribution challenge...` |
| `hook_question` | String | Question to ask client | `Do you have all 3 platforms...` |
| `estimated_hours` | Number | AI estimate of project size | `40` |
| `suggested_rate` | String | Recommended rate range | `$75-95/hr` |
| `status` | String | Proposal lifecycle | `pending_review` |
| `generated_at` | DateTime | When proposal was generated | `2026-04-16T10:31:00Z` |
| `submitted_at` | DateTime | When actually submitted (manual) | (fill manually) |
| `client_viewed` | Boolean | Did client view proposal? | (fill manually: TRUE/FALSE) |
| `client_replied` | Boolean | Did client reply? | (fill manually) |
| `outcome` | String | Final outcome | `hired`, `declined`, `no_response` |
| `notes` | String | Free-form notes | `Client wants Python only` |

**Status Values:**
- `pending_review` — generated, not yet reviewed by human
- `approved` — human approved, ready to submit
- `edited` — human edited the draft
- `submitted` — manually submitted on platform
- `skipped` — human decided not to apply
- `withdrawn` — submitted but withdrawn

**Setup:**
- Row 1: headers
- Freeze row 1
- Column `proposal_text`: set to Text Wrap, increase row height for readability
- Color `status` column:
  - `pending_review` = yellow
  - `approved`/`edited` = blue
  - `submitted` = green
  - `skipped` = gray

---

## Google Sheets API Setup

### Create Service Account

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create project: `freelance-lead-monitor`
3. Enable **Google Sheets API** (APIs & Services → Library)
4. Create Service Account:
   - IAM & Admin → Service Accounts → Create
   - Name: `freelance-bot`
   - Role: Editor (or create custom with Sheets access)
5. Create JSON key:
   - Click service account → Keys → Add Key → JSON
   - Download the file
6. Share your Google Sheet with the service account email (e.g., `freelance-bot@your-project.iam.gserviceaccount.com`) — give **Editor** access

### Extract credentials for .env

From the downloaded JSON file:
```json
{
  "client_email": "freelance-bot@your-project.iam.gserviceaccount.com",  ← GOOGLE_SERVICE_ACCOUNT_EMAIL
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"  ← GOOGLE_PRIVATE_KEY
}
```

In .env, the private key must have literal `\n` (not actual newlines):
```
GOOGLE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0...\n-----END PRIVATE KEY-----"
```

### Sheet ID

From the URL `https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms/edit`:
- Sheet ID = `1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms`
