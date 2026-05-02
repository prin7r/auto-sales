/**
 * Airtable Base Setup Script — LinkedIn Outreach impl-1
 *
 * Automates creation of the Airtable base structure.
 * Run once during initial setup.
 *
 * Usage:
 *   npm install node-fetch  (or: node --version >= 18 has built-in fetch)
 *   AIRTABLE_API_KEY=... AIRTABLE_BASE_ID=... node setup-airtable.js
 *
 * Or with npx:
 *   AIRTABLE_API_KEY=... node setup-airtable.js --create-base --base-name "LinkedIn Outreach CRM"
 *
 * Prerequisites:
 *   - Airtable Personal Access Token with scopes:
 *     schema.bases:write, data.records:write
 *   - Either an existing base ID or --create-base flag
 */

"use strict";

const AIRTABLE_API_URL = "https://api.airtable.com/v0/meta";
const AIRTABLE_DATA_URL = "https://api.airtable.com/v0";

const API_KEY = process.env.AIRTABLE_API_KEY;
const BASE_ID = process.env.AIRTABLE_BASE_ID;

if (!API_KEY) {
  console.error("Error: AIRTABLE_API_KEY environment variable not set");
  process.exit(1);
}

// ---------------------------------------------------------------------------
// Airtable API Helpers
// ---------------------------------------------------------------------------

async function airtableRequest(method, path, body = null) {
  const url = path.startsWith("http") ? path : `${AIRTABLE_API_URL}${path}`;

  const response = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${API_KEY}`,
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      `Airtable API error ${response.status}: ${JSON.stringify(data)}`
    );
  }

  return data;
}

// ---------------------------------------------------------------------------
// Table Schemas
// ---------------------------------------------------------------------------

const LEADS_TABLE_FIELDS = [
  { name: "LinkedIn URL", type: "url" },
  { name: "Full Name", type: "singleLineText" },
  { name: "First Name", type: "singleLineText" },
  { name: "Last Name", type: "singleLineText" },
  { name: "Job Title", type: "singleLineText" },
  { name: "Headline", type: "singleLineText" },
  { name: "Company", type: "singleLineText" },
  { name: "Location", type: "singleLineText" },
  {
    name: "Status",
    type: "singleSelect",
    options: {
      choices: [
        { name: "new", color: "grayLight2" },
        { name: "invite_sent", color: "yellowLight2" },
        { name: "connected", color: "blueLight2" },
        { name: "messaged", color: "purpleLight2" },
        { name: "replied", color: "orangeLight2" },
        { name: "booked", color: "greenLight2" },
        { name: "closed", color: "redLight2" },
      ],
    },
  },
  {
    name: "Sequence Step",
    type: "singleLineText",
  },
  {
    name: "Signal Type",
    type: "singleSelect",
    options: {
      choices: [
        { name: "post_reaction", color: "blueLight2" },
        { name: "job_change", color: "greenLight2" },
        { name: "profile_view", color: "yellowLight2" },
        { name: "manual_import", color: "grayLight2" },
        { name: "comment_on_post", color: "purpleLight2" },
      ],
    },
  },
  {
    name: "Language Used",
    type: "singleSelect",
    options: {
      choices: [
        { name: "ru", color: "redLight2" },
        { name: "en", color: "blueLight2" },
      ],
    },
  },
  { name: "Source Post ID", type: "singleLineText" },
  { name: "Connection Note Sent", type: "multilineText" },
  {
    name: "Invite Sent At",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
  {
    name: "Accepted At",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
  {
    name: "Connected At",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
  {
    name: "Last Message At",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
  {
    name: "Reply At",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
  {
    name: "Reply Intent",
    type: "singleSelect",
    options: {
      choices: [
        { name: "INTERESTED", color: "greenLight2" },
        { name: "SCHEDULING", color: "greenBright" },
        { name: "QUESTION", color: "yellowLight2" },
        { name: "NOT_INTERESTED", color: "redLight2" },
        { name: "CONFUSED", color: "grayLight2" },
        { name: "OUT_OF_OFFICE", color: "blueLight2" },
      ],
    },
  },
  { name: "Last Reply Text", type: "multilineText" },
  { name: "AI Summary", type: "singleLineText" },
  {
    name: "Close Reason",
    type: "singleSelect",
    options: {
      choices: [
        { name: "not_interested", color: "redLight2" },
        { name: "no_response", color: "grayLight2" },
        { name: "wrong_icp", color: "yellowLight2" },
        { name: "booked_meeting", color: "greenLight2" },
        { name: "unsubscribed", color: "redBright" },
      ],
    },
  },
  { name: "Notes", type: "multilineText" },
  {
    name: "Created At",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
  { name: "Unipile Provider ID", type: "singleLineText" },
];

const CAMPAIGNS_TABLE_FIELDS = [
  { name: "Campaign Name", type: "singleLineText" },
  { name: "Active", type: "checkbox", options: { color: "greenBright", icon: "check" } },
  {
    name: "Source Type",
    type: "singleSelect",
    options: {
      choices: [
        { name: "post_reactions", color: "blueLight2" },
        { name: "manual_import", color: "grayLight2" },
        { name: "job_changes", color: "greenLight2" },
        { name: "search_export", color: "yellowLight2" },
      ],
    },
  },
  { name: "LinkedIn Post ID", type: "singleLineText" },
  { name: "LinkedIn Post URL", type: "url" },
  { name: "ICP Filter — Titles", type: "multilineText" },
  { name: "ICP Filter — Exclude", type: "multilineText" },
  {
    name: "Target Market",
    type: "singleSelect",
    options: {
      choices: [
        { name: "russia", color: "redLight2" },
        { name: "global", color: "blueLight2" },
        { name: "mixed", color: "purpleLight2" },
      ],
    },
  },
  {
    name: "Max Invites Per Day",
    type: "number",
    options: { precision: 0 },
  },
  {
    name: "Started At",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
  { name: "Notes", type: "multilineText" },
];

const TEMPLATES_TABLE_FIELDS = [
  { name: "Template Name", type: "singleLineText" },
  {
    name: "Step",
    type: "singleSelect",
    options: {
      choices: [
        { name: "0 - Connection Note", color: "grayLight2" },
        { name: "1 - Day 0 Welcome", color: "blueLight2" },
        { name: "2 - Day 4 Value", color: "purpleLight2" },
        { name: "3 - Day 8 Social Proof", color: "yellowLight2" },
        { name: "4 - Day 14 CTA", color: "orangeLight2" },
      ],
    },
  },
  {
    name: "Language",
    type: "singleSelect",
    options: {
      choices: [{ name: "ru" }, { name: "en" }, { name: "both" }],
    },
  },
  { name: "AI System Prompt", type: "multilineText" },
  { name: "AI User Prompt Template", type: "multilineText" },
  { name: "Example Output", type: "multilineText" },
  { name: "Active", type: "checkbox" },
  {
    name: "A/B Variant",
    type: "singleSelect",
    options: {
      choices: [
        { name: "A", color: "blueLight2" },
        { name: "B", color: "greenLight2" },
        { name: "control", color: "grayLight2" },
      ],
    },
  },
  { name: "Performance Notes", type: "multilineText" },
  {
    name: "Last Updated",
    type: "dateTime",
    options: {
      dateFormat: { name: "iso" },
      timeFormat: { name: "24hour" },
      timeZone: "utc",
    },
  },
];

// ---------------------------------------------------------------------------
// Table Creation
// ---------------------------------------------------------------------------

async function createTable(baseId, tableName, fields, description = "") {
  console.log(`Creating table: ${tableName}...`);

  try {
    const result = await airtableRequest(
      "POST",
      `/bases/${baseId}/tables`,
      {
        name: tableName,
        description,
        fields,
      }
    );

    console.log(`  ✓ Created table "${tableName}" (id: ${result.id})`);
    return result;
  } catch (err) {
    if (err.message.includes("already exists") || err.message.includes("DUPLICATE")) {
      console.log(`  ~ Table "${tableName}" already exists, skipping`);
      return null;
    }
    throw err;
  }
}

// ---------------------------------------------------------------------------
// Seed Initial Campaign Record
// ---------------------------------------------------------------------------

async function seedInitialData(baseId) {
  console.log("\nSeeding initial campaign record...");

  const campaignRecord = {
    fields: {
      "Campaign Name": "Phase 1 — Post Reactions ICP Launch",
      "Active": true,
      "Source Type": "post_reactions",
      "ICP Filter — Titles": "CMO|VP Marketing|VP of Marketing|Marketing Director|Head of Marketing|Director of Marketing|Head of Analytics",
      "ICP Filter — Exclude": "student|intern|looking for|open to work",
      "Target Market": "mixed",
      "Max Invites Per Day": 10,
      "Started At": new Date().toISOString(),
      "Notes": "Initial campaign. Track acceptance rate weekly. Pause if <20%. See README for safety config.",
    },
  };

  try {
    const result = await fetch(
      `${AIRTABLE_DATA_URL}/${baseId}/Campaigns`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${API_KEY}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify(campaignRecord),
      }
    );

    const data = await result.json();
    if (!result.ok) {
      console.log("  ~ Could not create campaign record:", JSON.stringify(data));
    } else {
      console.log("  ✓ Initial campaign record created");
    }
  } catch (err) {
    console.log("  ~ Could not seed campaign record:", err.message);
  }
}

// ---------------------------------------------------------------------------
// Main Setup Function
// ---------------------------------------------------------------------------

async function setup() {
  if (!BASE_ID) {
    console.error(
      "Error: AIRTABLE_BASE_ID not set.\n" +
      "Set it to your base ID (from the URL: airtable.com/appXXXXXXXX/...)\n" +
      "Example: AIRTABLE_BASE_ID=appXXXXXXXX node setup-airtable.js"
    );
    process.exit(1);
  }

  console.log(`\n=== Airtable Base Setup — LinkedIn Outreach CRM ===`);
  console.log(`Base ID: ${BASE_ID}`);
  console.log(`API Key: ${API_KEY.substring(0, 8)}...`);
  console.log("");

  await createTable(
    BASE_ID,
    "Leads",
    LEADS_TABLE_FIELDS,
    "LinkedIn prospect records — full outreach lifecycle tracking"
  );

  await createTable(
    BASE_ID,
    "Campaigns",
    CAMPAIGNS_TABLE_FIELDS,
    "Campaign configuration and source settings"
  );

  await createTable(
    BASE_ID,
    "Templates",
    TEMPLATES_TABLE_FIELDS,
    "AI message template registry"
  );

  await seedInitialData(BASE_ID);

  console.log("\n=== Setup Complete ===");
  console.log(`\nNext steps:`);
  console.log(`1. Open your Airtable base: https://airtable.com/${BASE_ID}`);
  console.log(`2. Verify the 3 tables were created: Leads, Campaigns, Templates`);
  console.log(`3. Copy the base ID into your .env file: AIRTABLE_BASE_ID=${BASE_ID}`);
  console.log(`4. Import workflow.json into n8n`);
  console.log(`5. Configure n8n credentials (Airtable, Unipile, Anthropic, Telegram)`);
  console.log("");
}

// Run
setup().catch((err) => {
  console.error("\nSetup failed:", err.message);
  process.exit(1);
});
