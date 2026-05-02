#!/usr/bin/env deno run -A
/**
 * quality-gate.ts — Content quality checker for pSEO pages
 *
 * Checks all generated Hugo content files for quality issues:
 * - Word count (minimum 400 words)
 * - Empty content_ru fields
 * - Missing frontmatter fields
 * - Duplicate slugs
 * - Placeholder text
 *
 * Usage:
 *   deno run -A scripts/quality-gate.ts
 *   deno run -A scripts/quality-gate.ts --fix  # also removes broken pages
 */

import { walk } from "https://deno.land/std@0.224.0/fs/mod.ts";
import { join } from "https://deno.land/std@0.224.0/path/mod.ts";

const SCRIPT_DIR = new URL(".", import.meta.url).pathname;
const IMPL_DIR = join(SCRIPT_DIR, "..");
const CONTENT_DIR = join(IMPL_DIR, "hugo-site", "content");

const FIX_MODE = Deno.args.includes("--fix");
const MIN_WORD_COUNT = parseInt(Deno.env.get("MIN_WORD_COUNT") ?? "400");

interface QualityIssue {
  file: string;
  issues: string[];
  word_count: number;
  has_content: boolean;
}

function countWords(text: string): number {
  return text.split(/\s+/).filter(w => w.trim().length > 2).length;
}

function parseMarkdownFrontmatter(content: string): Record<string, unknown> {
  const match = content.match(/^---\n([\s\S]*?)\n---/);
  if (!match) return {};

  const fm: Record<string, unknown> = {};
  const lines = match[1].split("\n");
  for (const line of lines) {
    const colonIdx = line.indexOf(":");
    if (colonIdx === -1) continue;
    const key = line.slice(0, colonIdx).trim();
    const val = line.slice(colonIdx + 1).trim().replace(/^["']|["']$/g, "");
    fm[key] = val;
  }
  return fm;
}

async function checkFile(filepath: string): Promise<QualityIssue | null> {
  const raw = await Deno.readTextFile(filepath);
  const issues: string[] = [];

  // Parse frontmatter
  const fm = parseMarkdownFrontmatter(raw);

  // Check required frontmatter fields
  const requiredFields = ["title", "slug", "description", "industry"];
  for (const field of requiredFields) {
    if (!fm[field]) {
      issues.push(`Missing frontmatter field: ${field}`);
    }
  }

  // Check content_ru is populated
  const contentRu = String(fm["content_ru"] ?? "");
  const hasContent = contentRu.trim().length > 0;

  // Get markdown body (after frontmatter)
  const bodyMatch = raw.match(/^---\n[\s\S]*?\n---\n([\s\S]*)$/);
  const body = bodyMatch?.[1] ?? "";
  const wordCount = countWords(body + " " + contentRu);

  if (!hasContent) {
    issues.push("content_ru is empty — needs GigaChat generation");
  } else if (wordCount < MIN_WORD_COUNT) {
    issues.push(`Word count too low: ${wordCount} (minimum: ${MIN_WORD_COUNT})`);
  }

  // Check for placeholder text
  const placeholders = ["INSERT_", "[placeholder]", "TODO:", "PLACEHOLDER"];
  for (const ph of placeholders) {
    if (raw.includes(ph)) {
      issues.push(`Placeholder text found: "${ph}"`);
    }
  }

  // Check description length
  const desc = String(fm["description"] ?? "");
  if (desc.length < 100) {
    issues.push(`Description too short: ${desc.length} chars (minimum: 100)`);
  }
  if (desc.length > 160) {
    issues.push(`Description too long: ${desc.length} chars (maximum: 160)`);
  }

  if (issues.length === 0) return null; // No issues

  return {
    file: filepath.replace(IMPL_DIR, "."),
    issues,
    word_count: wordCount,
    has_content: hasContent,
  };
}

async function main() {
  console.log("[quality-gate] Scanning content files...");

  const allIssues: QualityIssue[] = [];
  const seenSlugs = new Set<string>();
  let totalFiles = 0;
  let filesWithContent = 0;
  let filesEmpty = 0;

  for await (const entry of walk(CONTENT_DIR, { exts: [".md"] })) {
    if (!entry.isFile) continue;
    totalFiles++;

    const issue = await checkFile(entry.path);
    if (issue) {
      if (issue.has_content) filesWithContent++;
      else filesEmpty++;
      allIssues.push(issue);
    } else {
      filesWithContent++;
    }

    // Duplicate slug detection
    const raw = await Deno.readTextFile(entry.path);
    const fm = parseMarkdownFrontmatter(raw);
    const slug = String(fm["slug"] ?? "");
    if (slug) {
      if (seenSlugs.has(slug)) {
        allIssues.push({
          file: entry.path.replace(IMPL_DIR, "."),
          issues: [`DUPLICATE SLUG: "${slug}"`],
          word_count: 0,
          has_content: false,
        });
      }
      seenSlugs.add(slug);
    }
  }

  // Summary
  console.log(`\n[quality-gate] Results:`);
  console.log(`  Total files:     ${totalFiles}`);
  console.log(`  Files OK:        ${totalFiles - allIssues.length}`);
  console.log(`  Empty content:   ${filesEmpty}`);
  console.log(`  With issues:     ${allIssues.length}`);

  if (allIssues.length === 0) {
    console.log("\n✅ All content files pass quality checks!");
    return;
  }

  console.log(`\n⚠️  Issues found:\n`);

  // Group by issue type
  const emptyFiles = allIssues.filter(i => !i.has_content);
  const qualityFiles = allIssues.filter(i => i.has_content);

  if (emptyFiles.length > 0) {
    console.log(`📭 Empty content (${emptyFiles.length} files) — needs GigaChat generation:`);
    for (const issue of emptyFiles.slice(0, 10)) {
      console.log(`   ${issue.file}`);
    }
    if (emptyFiles.length > 10) {
      console.log(`   ... and ${emptyFiles.length - 10} more`);
    }
    console.log("");
  }

  if (qualityFiles.length > 0) {
    console.log(`❌ Quality issues (${qualityFiles.length} files):`);
    for (const issue of qualityFiles) {
      console.log(`\n  File: ${issue.file}`);
      for (const i of issue.issues) {
        console.log(`    - ${i}`);
      }
    }
  }

  if (FIX_MODE) {
    console.log("\n[quality-gate] --fix mode: marking empty pages as draft...");
    for (const issue of emptyFiles) {
      const fullPath = join(IMPL_DIR, issue.file);
      const raw = await Deno.readTextFile(fullPath);
      const updated = raw.replace(/^draft: false/m, "draft: true");
      await Deno.writeTextFile(fullPath, updated);
    }
    console.log(`[quality-gate] Marked ${emptyFiles.length} empty pages as draft`);
  }

  Deno.exit(allIssues.filter(i => i.has_content && !i.issues[0].includes("content_ru")).length > 0 ? 1 : 0);
}

await main();
