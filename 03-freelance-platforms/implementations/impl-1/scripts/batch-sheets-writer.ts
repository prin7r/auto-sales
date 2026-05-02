#!/usr/bin/env -S deno run --allow-net --allow-env --allow-read

/**
 * batch-sheets-writer.ts — Batch write rows to Google Sheets
 *
 * Use when hitting Google Sheets rate limits with individual row writes.
 * Buffers rows and writes them in batches of 10 (stays well under the
 * 100 req/100sec limit on the v4 API).
 *
 * Usage:
 *   # Pipe a JSON array of rows to stdin:
 *   cat rows.json | deno run --allow-net --allow-env scripts/batch-sheets-writer.ts \
 *     --sheet-id=YOUR_SHEET_ID \
 *     --tab=jobs_log
 *
 *   # Or import and call from another script:
 *   import { batchAppendRows } from "./batch-sheets-writer.ts";
 */

import { parse as parseArgs } from "https://deno.land/std@0.224.0/flags/mod.ts";
import { load as loadEnv } from "https://deno.land/std@0.224.0/dotenv/mod.ts";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface SheetsAppendOptions {
  /** Google Sheet document ID */
  sheetId: string;
  /** Tab (sheet) name */
  tabName: string;
  /** Array of row arrays — each inner array is one row of cell values */
  rows: (string | number | boolean | null)[][];
  /** Google Service Account access token (JWT bearer) */
  accessToken: string;
  /** How many rows to write per API call (default: 10, max: 50) */
  batchSize?: number;
}

// ---------------------------------------------------------------------------
// Core batch write
// ---------------------------------------------------------------------------

/**
 * Append rows to Google Sheets in batches to avoid rate limits.
 * Returns total rows written.
 */
export async function batchAppendRows(
  opts: SheetsAppendOptions
): Promise<number> {
  const { sheetId, tabName, rows, accessToken, batchSize = 10 } = opts;
  const range = `${tabName}!A1`;
  const url = `https://sheets.googleapis.com/v4/spreadsheets/${sheetId}/values/${encodeURIComponent(range)}:append?valueInputOption=USER_ENTERED&insertDataOption=INSERT_ROWS`;

  let written = 0;

  for (let i = 0; i < rows.length; i += batchSize) {
    const chunk = rows.slice(i, i + batchSize);

    const resp = await fetch(url, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ values: chunk }),
    });

    if (!resp.ok) {
      const errText = await resp.text();
      throw new Error(
        `[BATCH_SHEETS_WRITER] Google Sheets API error ${resp.status}: ${errText}`
      );
    }

    written += chunk.length;
    console.log(
      `[BATCH_SHEETS_WRITER] Wrote batch ${Math.ceil((i + 1) / batchSize)}: ${chunk.length} rows (total: ${written})`
    );

    // Respect rate limit: ~100 req/100s → ~1 req/s safe pace
    if (i + batchSize < rows.length) {
      await new Promise((r) => setTimeout(r, 1100));
    }
  }

  return written;
}

// ---------------------------------------------------------------------------
// CLI entry
// ---------------------------------------------------------------------------

if (import.meta.main) {
  try {
    await loadEnv({ export: true });
  } catch {
    // .env not found
  }

  const args = parseArgs(Deno.args, {
    string: ["sheet-id", "tab", "access-token"],
    number: ["batch-size"],
    default: { "batch-size": 10, "tab": "jobs_log" },
  });

  const sheetId = args["sheet-id"] ?? Deno.env.get("GOOGLE_SHEET_ID");
  const tabName = args["tab"];
  const accessToken = args["access-token"] ?? Deno.env.get("GOOGLE_ACCESS_TOKEN");

  if (!sheetId || !accessToken) {
    console.error(
      "Usage: batch-sheets-writer.ts --sheet-id=<id> --tab=<tab> --access-token=<token>"
    );
    console.error("  Or set GOOGLE_SHEET_ID and GOOGLE_ACCESS_TOKEN in .env");
    Deno.exit(1);
  }

  // Read rows from stdin (JSON array)
  const buf = new Uint8Array(10_000_000);
  const n = await Deno.stdin.read(buf);
  const stdinText = new TextDecoder().decode(n ? buf.subarray(0, n) : new Uint8Array());

  let rows: (string | number | boolean | null)[][];
  try {
    rows = JSON.parse(stdinText);
  } catch {
    console.error("[BATCH_SHEETS_WRITER] Invalid JSON on stdin — expected array of row arrays");
    Deno.exit(1);
  }

  if (!Array.isArray(rows) || rows.length === 0) {
    console.log("[BATCH_SHEETS_WRITER] No rows to write.");
    Deno.exit(0);
  }

  console.log(
    `[BATCH_SHEETS_WRITER] Writing ${rows.length} rows to ${tabName} (batch size: ${args["batch-size"]})`
  );

  try {
    const total = await batchAppendRows({
      sheetId,
      tabName,
      rows,
      accessToken,
      batchSize: args["batch-size"],
    });
    console.log(`[BATCH_SHEETS_WRITER] Done. Total rows written: ${total}`);
  } catch (err) {
    console.error(
      "[BATCH_SHEETS_WRITER] Error:",
      err instanceof Error ? err.message : err
    );
    Deno.exit(1);
  }
}
