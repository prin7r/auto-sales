#!/usr/bin/env deno run -A
/**
 * generate-data.ts — Seed initial Hugo content pages from YAML data
 *
 * Reads industries.yaml × cities.yaml × topics.yaml and generates
 * Hugo content .md files (with frontmatter) for the cross-product combinations.
 *
 * Usage:
 *   deno run -A scripts/generate-data.ts [--limit=100] [--city-only] [--dry-run]
 */

import { parse } from "https://deno.land/std@0.224.0/yaml/mod.ts";
import { ensureDir } from "https://deno.land/std@0.224.0/fs/mod.ts";
import { join } from "https://deno.land/std@0.224.0/path/mod.ts";

const SCRIPT_DIR = new URL(".", import.meta.url).pathname;
const IMPL_DIR = join(SCRIPT_DIR, "..");
const DATA_DIR = join(IMPL_DIR, "hugo-site", "data");
const CONTENT_DIR = join(IMPL_DIR, "hugo-site", "content");

// Parse CLI args
const args = Object.fromEntries(
  Deno.args
    .filter(a => a.startsWith("--"))
    .map(a => {
      const [k, v] = a.slice(2).split("=");
      return [k, v ?? "true"];
    })
);
const LIMIT = parseInt(args.limit ?? "200");
const DRY_RUN = args["dry-run"] === "true";

interface Industry {
  id: string;
  name_ru: string;
  name_en: string;
  slug: string;
  category: string;
  avg_marketing_budget_pct: number;
  avg_cac_rub: number;
}

interface City {
  id: string;
  name_ru: string;
  name_en: string;
  slug: string;
  region: string;
  population_millions: number;
  b2b_market_index: number;
}

interface Topic {
  id: string;
  name_ru: string;
  name_en: string;
  slug: string;
  search_intent: string;
  keyword_pattern: string;
  avg_search_volume_ru: number;
  kd_yandex: number;
}

async function loadData<T>(filename: string, key: string): Promise<T[]> {
  const raw = await Deno.readTextFile(join(DATA_DIR, filename));
  const parsed = parse(raw) as Record<string, T[]>;
  return parsed[key] ?? [];
}

function buildIndustryPage(industry: Industry, city?: City, topic?: Topic): string {
  const cityPart = city ? ` в ${city.name_ru}` : "";
  const topicPart = topic ? ` — ${topic.name_ru}` : " — метрики и бенчмарки";
  const title = `${industry.name_ru}${cityPart}${topicPart}`;

  const slug = [
    industry.slug,
    city?.slug,
    topic?.slug,
  ].filter(Boolean).join("-");

  const description = city
    ? `Метрики маркетинговой аналитики для отрасли «${industry.name_ru}» в ${city.name_ru}. Средний CAC: ₽${industry.avg_cac_rub}. Маркетинговый бюджет: ${industry.avg_marketing_budget_pct}% от выручки.`
    : `Бенчмарки и метрики маркетинговой аналитики для отрасли «${industry.name_ru}». Данные B2B-рынка 2024–2025.`;

  // FAQ items — will be enriched by GigaChat later
  const faqItems = [
    {
      question: `Сколько тратят на маркетинг компании в отрасли «${industry.name_ru}»?`,
      answer: `Средняя доля маркетинговых расходов в выручке для отрасли «${industry.name_ru}» составляет ${industry.avg_marketing_budget_pct}%. Это усредненный показатель по российскому рынку на 2024–2025 год.`,
    },
    {
      question: `Какой средний CAC в ${industry.name_ru}?`,
      answer: `Средняя стоимость привлечения клиента (CAC) в отрасли «${industry.name_ru}» составляет ₽${industry.avg_cac_rub}. Показатель варьируется в зависимости от канала привлечения и географии.`,
    },
  ];

  const frontmatter = {
    title,
    slug,
    description,
    industry: industry.id,
    industry_name_ru: industry.name_ru,
    industry_name_en: industry.name_en,
    ...(city && {
      city: city.id,
      city_name_ru: city.name_ru,
      city_name_en: city.name_en,
      city_context: `В ${city.name_ru} B2B-рынок характеризуется индексом активности ${city.b2b_market_index}/10. Население: ${city.population_millions} млн человек. Регион: ${city.region}.`,
    }),
    ...(topic && {
      topic: topic.id,
      topic_name_ru: topic.name_ru,
    }),
    avg_marketing_budget_pct: industry.avg_marketing_budget_pct,
    avg_cac_rub: industry.avg_cac_rub,
    faq_items: faqItems,
    content_ru: "", // Will be filled by n8n GigaChat workflow
    last_updated: new Date().toISOString().split("T")[0],
    draft: false,
    noindex: false,
  };

  const yamlLines = [
    "---",
    `title: "${frontmatter.title.replace(/"/g, '\\"')}"`,
    `slug: "${frontmatter.slug}"`,
    `description: "${frontmatter.description.replace(/"/g, '\\"')}"`,
    `industry: "${frontmatter.industry}"`,
    `industry_name_ru: "${frontmatter.industry_name_ru}"`,
    `industry_name_en: "${frontmatter.industry_name_en}"`,
    ...(city ? [
      `city: "${frontmatter.city}"`,
      `city_name_ru: "${frontmatter.city_name_ru}"`,
      `city_name_en: "${frontmatter.city_name_en}"`,
      `city_context: "${frontmatter.city_context?.replace(/"/g, '\\"')}"`,
    ] : []),
    `avg_marketing_budget_pct: ${frontmatter.avg_marketing_budget_pct}`,
    `avg_cac_rub: ${frontmatter.avg_cac_rub}`,
    `last_updated: "${frontmatter.last_updated}"`,
    `draft: false`,
    `faq_items:`,
    ...faqItems.flatMap(item => [
      `  - question: "${item.question.replace(/"/g, '\\"')}"`,
      `    answer: "${item.answer.replace(/"/g, '\\"')}"`,
    ]),
    "---",
    "",
    `<!-- Content will be generated by n8n GigaChat pipeline -->`,
    `<!-- Run n8n workflow: wf-content-generator to fill this page -->`,
    "",
  ];

  return yamlLines.join("\n");
}

async function main() {
  console.log(`[generate-data] Loading YAML data...`);

  const industries = await loadData<Industry>("industries.yaml", "industries");
  const cities = await loadData<City>("cities.yaml", "cities");
  const topics = await loadData<Topic>("topics.yaml", "topics");

  console.log(`[generate-data] Loaded: ${industries.length} industries, ${cities.length} cities, ${topics.length} topics`);

  const contentIndustryDir = join(CONTENT_DIR, "industry");
  if (!DRY_RUN) {
    await ensureDir(contentIndustryDir);
  }

  let count = 0;
  const generated: string[] = [];

  // Phase 1: Industry-only pages (highest priority)
  for (const industry of industries) {
    if (count >= LIMIT) break;
    const content = buildIndustryPage(industry);
    const filepath = join(contentIndustryDir, `${industry.slug}.md`);
    if (!DRY_RUN) {
      await Deno.writeTextFile(filepath, content);
    }
    generated.push(filepath);
    count++;
  }

  // Phase 2: Industry × City pages
  for (const industry of industries) {
    for (const city of cities.slice(0, 5)) { // Top 5 cities first
      if (count >= LIMIT) break;
      const content = buildIndustryPage(industry, city);
      const dirPath = join(contentIndustryDir, industry.slug);
      const filepath = join(dirPath, `${city.slug}.md`);
      if (!DRY_RUN) {
        await ensureDir(dirPath);
        await Deno.writeTextFile(filepath, content);
      }
      generated.push(filepath);
      count++;
    }
    if (count >= LIMIT) break;
  }

  // Phase 3: Industry × Topic pages
  for (const industry of industries) {
    for (const topic of topics.slice(0, 3)) { // Top 3 topics first
      if (count >= LIMIT) break;
      const content = buildIndustryPage(industry, undefined, topic);
      const dirPath = join(contentIndustryDir, industry.slug);
      const filepath = join(dirPath, `${topic.slug}.md`);
      if (!DRY_RUN) {
        await ensureDir(dirPath);
        await Deno.writeTextFile(filepath, content);
      }
      generated.push(filepath);
      count++;
    }
    if (count >= LIMIT) break;
  }

  console.log(`[generate-data] Generated ${count} content files`);
  if (DRY_RUN) {
    console.log("[generate-data] DRY RUN — no files written. Files that would be created:");
    generated.slice(0, 10).forEach(f => console.log(" ", f));
    if (generated.length > 10) console.log(`  ... and ${generated.length - 10} more`);
  } else {
    console.log(`[generate-data] Files written to: ${contentIndustryDir}`);
    console.log("[generate-data] Next: run n8n wf-content-generator to fill content_ru fields");
  }
}

await main();
