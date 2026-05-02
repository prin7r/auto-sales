# Programmatic SEO: Libraries, SDKs, APIs & Code Tools
## Comprehensive Research Report for B2B Marketing Analytics Company

**Date:** 2026-04-16  
**Scope:** TypeScript/Python preferred; Yandex + Google indexing; mass page generation at scale

---

## Executive Summary

This report catalogs 28 libraries, SDKs, and APIs covering the full programmatic SEO stack: static site generators, headless CMS APIs, template engines, data source connectors, AI content APIs, indexing submission APIs, sitemap generators, slug/URL utilities, image optimization, internal linking, duplicate detection, schema markup, and web scraping. Each entry includes GitHub metadata, code examples, and scalability notes for Yandex/Google dual-indexing.

**Ranking criteria used throughout:**
1. **Scalability** — supports 10K–1M pages without code restructuring
2. **Build speed** — time-to-HTML at high page count
3. **Yandex compatibility** — pre-rendered HTML, no JS-required content, hreflang support

---

## Category 1: Static Site Generators with Programmatic API

### 1. Next.js
- **GitHub:** https://github.com/vercel/next.js
- **Stars:** 139,000
- **Language:** JavaScript / TypeScript / Rust
- **Last release:** v16.2.3 (April 8, 2026)
- **License:** MIT

**Features for pSEO:**
- `generateStaticParams()` creates thousands of static pages from a data source
- Incremental Static Regeneration (ISR) for on-demand page refresh without full rebuild
- App Router supports per-segment metadata (title, description, canonical, og, JSON-LD)
- Built-in `<Image>` component with WebP/AVIF optimization
- Hybrid SSG + SSR per route — critical for Yandex (serves pre-rendered HTML to crawlers)

**Scalability:** Build of 10K pages ≈ 15–30 min depending on data fetching; ISR eliminates rebuild for content updates. Cache headers respected by Yandex Metrobot.

**Yandex compatibility:** Excellent — full HTML in source, no hydration required for crawlers.

```typescript
// app/[city]/[keyword]/page.tsx
export async function generateStaticParams() {
  const combinations = await db.query(
    `SELECT city_slug, keyword_slug FROM page_matrix LIMIT 50000`
  );
  return combinations.rows.map(r => ({
    city: r.city_slug,
    keyword: r.keyword_slug,
  }));
}

export async function generateMetadata({ params }) {
  const data = await getPageData(params.city, params.keyword);
  return {
    title: data.title,
    description: data.description,
    alternates: { canonical: `https://example.com/${params.city}/${params.keyword}` },
  };
}
```

---

### 2. Astro
- **GitHub:** https://github.com/withastro/astro
- **Stars:** 58,500
- **Language:** TypeScript (68%)
- **Last release:** astro@6.1.7 (April 15, 2026)
- **License:** MIT

**Features for pSEO:**
- Content Collections with TypeScript schemas — define content model once, get full type safety
- Zero JS by default (islands architecture) — ideal for Yandex which ranks fast pages highly
- `getStaticPaths()` for bulk route generation from any data source (DB, API, CSV)
- Built-in `@astrojs/sitemap` integration
- Astro GraphQL loader for fetching from any GraphQL endpoint into content collections

**Scalability:** Fastest JS-based SSG for pure content sites. Parallel build workers. 10K pages in ~60–90 sec.

**Yandex compatibility:** Excellent — zero client JS means perfect HTML delivery to all crawlers.

```typescript
// src/pages/[segment]/[qualifier].astro
export async function getStaticPaths() {
  const rows = await sql`SELECT segment, qualifier, data FROM pages`;
  return rows.map(row => ({
    params: { segment: row.segment, qualifier: row.qualifier },
    props: { data: row.data },
  }));
}

const { data } = Astro.props;
```

---

### 3. Hugo
- **GitHub:** https://github.com/gohugoio/hugo
- **Stars:** 87,600
- **Language:** Go (95%)
- **Last release:** v0.160.1 (April 8, 2026)
- **License:** Apache-2.0

**Features for pSEO:**
- Fastest SSG by raw throughput: **10,000 pages in under 1 second**
- Data templates from CSV, JSON, YAML, TOML, XML — no code required
- Built-in multilingual + hreflang generation
- Asset pipelines: Sass, JS bundling, image processing
- Hugo Modules for sharing content across projects

**Scalability:** Best-in-class for raw page count. Documented cases of 1M+ pages with sub-10-min builds.

**Yandex compatibility:** Excellent — pure HTML output.

```
# data/cities.yaml
- slug: moscow
  name: Москва
- slug: saint-petersburg
  name: Санкт-Петербург

# layouts/city/single.html
{{ define "main" }}
<h1>{{ .Title }}</h1>
{{ .Content }}
{{ end }}
```

---

### 4. Eleventy (11ty)
- **GitHub:** https://github.com/11ty/eleventy
- **Stars:** 19,600
- **Language:** JavaScript (98%)
- **Last release:** v3.1.5 (March 18, 2026)
- **License:** MIT

**Features for pSEO:**
- Data Cascade: merge data from multiple sources (JSON, JS, APIs) before template render
- Programmatic API (`Eleventy.toJSON()`) — generate pages without writing to disk
- Supports 10+ template languages: Nunjucks, Liquid, Handlebars, Markdown, JS
- v3.1 is 11% faster and 22% smaller than v3.0
- SEOmatic direct integration for bulk publishing

**Scalability:** Well-suited for medium-to-large content sites. Less raw throughput than Hugo but more flexibility.

**Yandex compatibility:** Excellent — pure static HTML output.

```javascript
// eleventy.config.js (programmatic API)
const Eleventy = require("@11ty/eleventy");
const elev = new Eleventy("./src", "./dist", {
  config(eleventyConfig) {
    eleventyConfig.addGlobalData("pages", async () => {
      return await fetchFromDatabase(); // returns array of page objects
    });
  }
});
const json = await elev.toJSON(); // no file I/O, pure data
```

---

### 5. Gatsby
- **GitHub:** https://github.com/gatsbyjs/gatsby
- **Stars:** 56,000
- **Language:** JavaScript (59%) / TypeScript (39%)
- **Last release:** gatsby@5.16.1 (February 10, 2026)
- **License:** MIT

**Features for pSEO:**
- GraphQL Data Layer — unified query interface for all data sources (CMS, DB, API, local files)
- Deferred Static Generation (DSG) — build only popular pages at deploy, generate rest on demand
- `gatsby-source-*` plugins for 1000+ data sources
- `gatsby-plugin-sitemap` with automatic XML generation
- React-based rendering with SEO-friendly pre-rendering

**Scalability:** DSG solves the "10K+ pages build time" problem. Good for mixed hot/cold content.

**Yandex compatibility:** Good — SSG/DSG output is pre-rendered HTML.

```javascript
// gatsby-node.js
exports.createPages = async ({ graphql, actions }) => {
  const { createPage } = actions;
  const result = await graphql(`
    query { allProducts { nodes { slug city category } } }
  `);
  result.data.allProducts.nodes.forEach(node => {
    createPage({
      path: `/${node.category}/${node.city}/${node.slug}`,
      component: path.resolve(`./src/templates/product.jsx`),
      context: node,
      defer: node.isLowTraffic, // DSG for tail pages
    });
  });
};
```

---

### 6. Nuxt.js
- **GitHub:** https://github.com/nuxt/nuxt
- **Stars:** 59,900
- **Language:** TypeScript (primary)
- **Last release:** Active (April 2026)
- **License:** MIT

**Features for pSEO:**
- Nitro server engine with ISR and edge-side generation
- `nuxt-seo` module: canonical, OG, structured data, sitemap, robots in one package
- File-based routing with `[...slug].vue` for catch-all mass routes
- `nuxt/content` for markdown-driven programmatic sites
- Vue SSR + Nuxt prerender for full HTML delivery

**Scalability:** ISR via Nitro scales well; pure SSG for large catalogs requires Nitro prerender config.

**Yandex compatibility:** Excellent — SSR/SSG both deliver pre-rendered HTML.

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  nitro: {
    prerender: {
      routes: ['/'],
      crawlLinks: true,
    }
  },
  hooks: {
    async 'nitro:config'(nitroConfig) {
      const routes = await fetchAllPageRoutes(); // 50K routes
      nitroConfig.prerender!.routes = routes;
    }
  }
})
```

---

## Category 2: Headless CMS APIs

### 7. Strapi
- **GitHub:** https://github.com/strapi/strapi
- **Stars:** 71,900
- **Language:** TypeScript (86%)
- **Last release:** v5.42.1 (April 15, 2026)
- **License:** SEE LICENSE (MIT for Community edition)

**Features for pSEO:**
- 100% TypeScript in v5; auto-generated REST + GraphQL APIs from content types
- Document Service API for programmatic bulk content creation
- Official SEO plugin with automatic sitemap generation per content type
- Sitemap plugin for v5: dynamic XML sitemap with lifecycle-triggered regeneration
- Self-hostable; supports PostgreSQL/MySQL/MariaDB/SQLite

**API endpoint for bulk fetch:**
```typescript
// Fetch all published pages for static generation
const response = await fetch(
  `https://cms.example.com/api/seo-pages?populate=*&pagination[pageSize]=200&pagination[page]=1`,
  { headers: { Authorization: `Bearer ${process.env.STRAPI_TOKEN}` } }
);
const { data, meta } = await response.json();
```

---

### 8. Contentful
- **GitHub (JS SDK):** https://github.com/contentful/contentful.js
- **Stars:** 1,300
- **Language:** TypeScript (primary)
- **Last release:** Active (2025)
- **License:** MIT

**Features for pSEO:**
- Content Delivery API (CDA) and Content Preview API (CPA)
- AI Actions for bulk SEO optimization and localization at scale
- Sync API for incremental content updates (no full re-fetch)
- Environments support for staging/production content separation

```typescript
import { createClient } from 'contentful';
const client = createClient({
  space: process.env.CONTENTFUL_SPACE_ID!,
  accessToken: process.env.CONTENTFUL_DELIVERY_TOKEN!,
});
const entries = await client.getEntries({
  content_type: 'seoPage',
  limit: 1000,
  select: ['fields.slug', 'fields.title', 'fields.metaDescription', 'fields.body'],
});
```

---

### 9. Sanity.io Client
- **GitHub:** https://github.com/sanity-io/client
- **Stars:** 109
- **Language:** TypeScript
- **Last release:** Active (API version 2025-02-06)
- **License:** MIT

**Features for pSEO:**
- GROQ query language — SQL-like but for JSON documents with projections
- Sanity TypeGen: auto-generate TypeScript types from schema + GROQ queries
- Live Content queries for real-time updates
- Content Lake supports any framework; edge-compatible CDN delivery
- Schema-as-code in TypeScript for version-controlled content models

```typescript
import { createClient } from '@sanity/client';
const client = createClient({
  projectId: process.env.SANITY_PROJECT_ID!,
  dataset: 'production',
  apiVersion: '2025-02-06',
  useCdn: true,
});
const pages = await client.fetch(
  `*[_type == "seoPage" && !(_id in path("drafts.**"))]{
    slug, title, description, "body": body[].children[].text
  }`
);
```

---

### 10. Payload CMS
- **GitHub:** https://github.com/payloadcms/payload
- **Stars:** 41,800
- **Language:** TypeScript (97%)
- **Last release:** v3.83.0 (April 15, 2026)
- **License:** MIT

**Features for pSEO:**
- Installs directly into Next.js `/app` directory — backend + frontend in one project
- Auto-generated REST and GraphQL APIs from collection configs
- Official SEO plugin for meta fields, sitemap, OG data
- Postgres + MongoDB support; full TypeScript schemas
- Local API (no HTTP overhead) for server-side page generation in same process

```typescript
// payload.config.ts — define a page collection
import { buildConfig } from 'payload';
import { seoPlugin } from '@payloadcms/plugin-seo';
export default buildConfig({
  collections: [{
    slug: 'seo-pages',
    fields: [
      { name: 'city', type: 'text' },
      { name: 'keyword', type: 'text' },
      { name: 'body', type: 'richText' },
    ],
  }],
  plugins: [seoPlugin({ generateTitle: ({ doc }) => `${doc.keyword} в ${doc.city}` })],
});
```

---

## Category 3: Template Engines

### 11. Nunjucks (Mozilla)
- **GitHub:** https://github.com/mozilla/nunjucks
- **Stars:** 8,900
- **Language:** JavaScript (94%)
- **Last release:** v3.2.4 (April 2023); maintained Dec 2024
- **License:** BSD-2-Clause

**Features for pSEO:**
- Jinja2-inspired: block inheritance, macros, async filters
- Ideal for server-side HTML generation in Node.js/Deno
- Used natively inside Eleventy (11ty)
- Precompile templates to JS for fast runtime rendering

```javascript
const nunjucks = require('nunjucks');
const env = nunjucks.configure('templates', { autoescape: true });
const pages = await db.query('SELECT * FROM page_matrix');
for (const row of pages) {
  const html = env.render('seo-page.njk', {
    title: `${row.keyword} — ${row.city}`,
    h1: `Лучшие ${row.keyword} в ${row.city}`,
    body: row.generated_content,
    canonical: `https://example.com/${row.city_slug}/${row.keyword_slug}/`,
  });
  await fs.writeFile(`./dist/${row.city_slug}/${row.keyword_slug}.html`, html);
}
```

---

### 12. Handlebars.js
- **GitHub:** https://github.com/handlebars-lang/handlebars.js
- **Stars:** 18,600
- **Language:** JavaScript (94%)
- **Last release:** v4.7.9 (March 26, 2026)
- **License:** MIT

**Features for pSEO:**
- Logic-less by design — forces separation of template from data (clean architecture)
- Template precompilation to JS for 5–7x faster execution vs. Mustache
- Block helpers enable conditional rendering and loops
- Partials system for reusable page components

```javascript
const Handlebars = require('handlebars');
const template = Handlebars.compile(`
<html><head><title>{{title}}</title></head>
<body><h1>{{h1}}</h1><p>{{description}}</p></body>
</html>`);
// Render 50K pages
const pages = await db.getAllPages();
for (const page of pages) {
  await fs.writeFile(`./out/${page.slug}.html`, template(page));
}
```

---

### 13. EJS (Embedded JavaScript Templates)
- **GitHub:** https://github.com/mde/ejs
- **Stars:** 8,100
- **Language:** JavaScript
- **Last release:** Active
- **License:** Apache-2.0

**Features for pSEO:**
- Plain `<%= %>` interpolation — zero learning curve for JS developers
- Compatible with Express.js for SSR fallback pages
- Template caching for high-throughput generation
- CommonJS + ESM support

```javascript
const ejs = require('ejs');
const template = await fs.readFile('./templates/page.ejs', 'utf8');
const pages = await db.all('SELECT * FROM pages');
for (const page of pages) {
  const html = ejs.render(template, page, { cache: true, filename: 'page' });
  await fs.writeFile(`./dist/${page.slug}/index.html`, html);
}
```

---

### 14. Jinja2 (Python)
- **GitHub:** https://github.com/pallets/jinja
- **Stars:** 11,600
- **Language:** Python (100%)
- **Last release:** 3.1.6 (March 5, 2025)
- **License:** BSD-3-Clause

**Features for pSEO:**
- Gold standard for Python-based mass page generation
- Template inheritance, macros, auto-escaping
- Async support via `Environment(enable_async=True)`
- Used internally by Ansible, MkDocs, Pelican, and many Python CMS tools

```python
from jinja2 import Environment, FileSystemLoader
import asyncio, aiopg

env = Environment(loader=FileSystemLoader('templates'), enable_async=True)
template = env.get_template('seo_page.html')

async def generate_all():
    async with aiopg.create_pool(DSN) as pool:
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT city, keyword, body FROM page_matrix")
                async for row in cur:
                    html = await template.render_async(
                        city=row[0], keyword=row[1], body=row[2]
                    )
                    # write to file or push to storage
asyncio.run(generate_all())
```

---

## Category 4: Data Source Connectors

### 15. Airtable.js (Official)
- **GitHub:** https://github.com/airtable/airtable.js
- **Stars:** 2,200
- **Language:** JavaScript / TypeScript
- **Last release:** v0.12.2 (August 2023)
- **License:** MIT

**Features for pSEO:**
- Official Airtable REST API client; works in Node.js and browser
- Paginate through all records with automatic cursor handling
- Filter, sort, and select fields at the query level
- Formula support for computed fields (e.g., auto-slug generation)

```typescript
import Airtable from 'airtable';
const base = new Airtable({ apiKey: process.env.AIRTABLE_TOKEN }).base('appXXXXXX');
const allPages: any[] = [];
await base('SEO Pages').select({
  fields: ['City', 'Keyword', 'Body', 'Slug', 'Published'],
  filterByFormula: "{Published} = TRUE()",
  pageSize: 100,
}).eachPage((records, fetchNextPage) => {
  allPages.push(...records.map(r => r.fields));
  fetchNextPage();
});
```

---

### 16. Notion SDK (Official)
- **GitHub:** https://github.com/makenotion/notion-sdk-js
- **Stars:** 5,600
- **Language:** TypeScript
- **Last release:** Supports API 2026-03-11
- **License:** MIT

**Features for pSEO:**
- Full TypeScript types for all request/response shapes
- Database queries with filters, sorts, and cursor pagination
- Block content retrieval for rich text body generation
- Ideal for non-technical teams managing pSEO data in Notion databases

```typescript
import { Client } from '@notionhq/client';
const notion = new Client({ auth: process.env.NOTION_TOKEN });
let cursor: string | undefined;
const pages: any[] = [];
do {
  const response = await notion.databases.query({
    database_id: process.env.NOTION_DB_ID!,
    filter: { property: 'Status', status: { equals: 'Ready' } },
    start_cursor: cursor,
    page_size: 100,
  });
  pages.push(...response.results);
  cursor = response.next_cursor ?? undefined;
} while (cursor);
```

---

### 17. Google Sheets API via googleapis
- **GitHub:** https://github.com/googleapis/google-api-nodejs-client
- **Stars:** 12,100
- **Language:** TypeScript
- **Last release:** Active (maintenance mode, stable)
- **License:** Apache-2.0

**Features for pSEO:**
- Official Node.js client for all Google APIs including Sheets v4
- Service account auth for automated pipelines (no user interaction)
- Batch read entire sheets to RAM in a single API call
- Common pattern: business team manages pSEO keyword matrix in Sheets → code generates pages

```typescript
import { google } from 'googleapis';
const auth = new google.auth.GoogleAuth({
  keyFile: 'service-account.json',
  scopes: ['https://www.googleapis.com/auth/spreadsheets.readonly'],
});
const sheets = google.sheets({ version: 'v4', auth });
const response = await sheets.spreadsheets.values.get({
  spreadsheetId: process.env.SPREADSHEET_ID,
  range: 'Pages!A2:F10000', // city, keyword, body, slug, priority, status
});
const rows = response.data.values ?? [];
```

---

## Category 5: AI Content Fill APIs

### 18. Anthropic TypeScript SDK
- **GitHub:** https://github.com/anthropics/anthropic-sdk-typescript
- **Stars:** 1,900
- **Language:** TypeScript (98%)
- **Last release:** sdk v0.89.0 (April 14, 2026)
- **License:** MIT

**Features for pSEO:**
- `claude-opus-4-6`, `claude-sonnet-4-6`, `claude-haiku-4-6` — choose by cost/quality
- Streaming responses for long-form content generation
- Batch API for bulk content generation (up to 100K requests per batch, 50% discount)
- Structured output via tool use for consistent JSON schema responses

**Note:** Per global CLAUDE.md policy — do NOT use `max_tokens` or `temperature` unless explicitly required.

```typescript
import Anthropic from '@anthropic-ai/sdk';
const client = new Anthropic();

// Batch content generation for 1000 pages
const batch = await client.beta.messages.batches.create({
  requests: pageMatrix.slice(0, 1000).map(page => ({
    custom_id: page.slug,
    params: {
      model: 'claude-haiku-4-6', // cost-optimized for bulk
      messages: [{
        role: 'user',
        content: `Write a 300-word SEO description for "${page.keyword}" services in ${page.city}. B2B marketing analytics context. Structured: intro paragraph, 3 bullet benefits, CTA sentence.`,
      }],
    },
  })),
});
```

---

### 19. OpenAI Node.js SDK
- **GitHub:** https://github.com/openai/openai-node
- **Stars:** 10,800
- **Language:** TypeScript
- **Last release:** Active (1,528+ commits)
- **License:** Apache-2.0

**Features for pSEO:**
- `gpt-4o-mini` for cost-efficient bulk generation; `gpt-4o` for quality-critical pages
- Batch API with up to 24-hour completion window, 50% cost reduction
- Structured outputs with JSON schema enforcement
- Compatible with Anthropic SDK compatibility layer (switch providers easily)

```typescript
import OpenAI from 'openai';
const openai = new OpenAI();
// Structured output for consistent page data
const completion = await openai.beta.chat.completions.parse({
  model: 'gpt-4o-mini',
  messages: [{ role: 'user', content: `Generate SEO page data for: ${keyword} in ${city}` }],
  response_format: {
    type: 'json_schema',
    json_schema: {
      name: 'seo_page',
      schema: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          description: { type: 'string', maxLength: 160 },
          h1: { type: 'string' },
          body_paragraphs: { type: 'array', items: { type: 'string' } },
        },
      },
    },
  },
});
```

---

## Category 6: Indexing Submission APIs

### 20. IndexNow (Yandex + Bing Protocol)
- **Protocol spec:** https://www.indexnow.org/documentation
- **Yandex docs:** https://yandex.com/support/webmaster/en/indexnow/reference
- **TypeScript wrapper:** https://github.com/TheOtterlord/indexnow (3 commits, MIT — minimal; use direct HTTP)
- **Language:** Protocol (HTTP POST) — any language
- **License:** Open protocol

**Features:**
- Single submission notifies Bing, Yandex, Seznam, Naver simultaneously
- Supports batch submission of up to 10,000 URLs per POST request
- **Google does NOT support IndexNow** — use Google Indexing API separately
- Key file placed at `https://domain.com/{key}.txt` for verification

**Best for Yandex:** IndexNow is the fastest path to Yandex indexing for new pages.

```typescript
// Direct HTTP implementation (more reliable than the tiny wrapper)
async function submitToIndexNow(urls: string[], domain: string, key: string) {
  const response = await fetch('https://api.indexnow.org/indexnow', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({
      host: domain,
      key,
      keyLocation: `https://${domain}/${key}.txt`,
      urlList: urls.slice(0, 10000), // max 10K per request
    }),
  });
  // 200 = OK, 202 = accepted but not processed yet, 400/422 = error
  return response.status;
}
```

---

### 21. Google Indexing API (via googleapis)
- **GitHub:** https://github.com/googleapis/google-api-nodejs-client
- **Stars:** 12,100 (shared with item 17)
- **Language:** TypeScript
- **License:** Apache-2.0
- **Docs:** https://developers.google.com/search/apis/indexing-api/v3/quickstart

**Important limitations:**
- Only works for `JobPosting` and `BroadcastEvent` schema types for most sites
- Default quota: 200 requests/day; need to apply for higher quota
- Partner program required for high-volume access

```typescript
import { google } from 'googleapis';
const auth = new google.auth.GoogleAuth({
  keyFile: 'service-account.json',
  scopes: ['https://www.googleapis.com/auth/indexing'],
});
const indexing = google.indexing({ version: 'v3', auth });
// Notify Google of new/updated page
await indexing.urlNotifications.publish({
  requestBody: {
    url: 'https://example.com/moscow/analytics-consulting',
    type: 'URL_UPDATED',
  },
});
```

---

### 22. Yandex Webmaster API
- **Official docs:** https://yandex.com/dev/webmaster/
- **Python wrapper:** https://pypi.org/project/yandex-webmaster-api/ (PyPI)
- **GitHub (official):** https://github.com/yandex/webmaster.api
- **Language:** REST API (any language); Python wrapper available

**Features:**
- Submit URLs for indexing, check indexing status
- Retrieve indexing history and crawl errors
- Site verification and sitemap submission
- OAuth2 authentication

```python
import requests

def submit_to_yandex_webmaster(urls: list[str], user_id: str, host_id: str, token: str):
    """Submit URLs via Yandex Webmaster API for re-indexing."""
    for url in urls:
        response = requests.post(
            f'https://api.webmaster.yandex.net/v4/user/{user_id}/hosts/{host_id}/recrawl/queue',
            headers={'Authorization': f'OAuth {token}', 'Content-Type': 'application/json'},
            json={'url': url}
        )
        if response.status_code != 200:
            print(f"Error submitting {url}: {response.text}")
```

---

## Category 7: Sitemap Generators

### 23. sitemap.js
- **GitHub:** https://github.com/ekalinin/sitemap.js
- **Stars:** 1,700
- **Language:** TypeScript
- **License:** MIT

**Features:**
- Streaming API handles 50,000+ URLs efficiently via `SitemapAndIndexStream`
- Rich metadata: images, videos, news articles, localization (`hreflang` alternates)
- Gzip compression built-in
- CLI for one-time generation; library API for server integration

**Best for:** Next.js, Node.js, Deno projects needing sitemap at build time.

```typescript
import { SitemapStream, SitemapIndexStream, streamToPromise } from 'sitemap';
import { createGzip } from 'zlib';
import { Readable } from 'stream';

const pages = await db.getAllPublishedPages(); // up to 500K URLs
const smStream = new SitemapStream({ hostname: 'https://example.com' });
const pipeline = smStream.pipe(createGzip());

for (const page of pages) {
  smStream.write({
    url: `/${page.city_slug}/${page.keyword_slug}/`,
    changefreq: 'weekly',
    priority: page.priority,
    lastmod: page.updated_at,
    links: page.locales.map(l => ({ lang: l.lang, url: l.url })), // hreflang
  });
}
smStream.end();
const data = await streamToPromise(pipeline);
await fs.writeFile('./public/sitemap.xml.gz', data);
```

---

### 24. next-sitemap
- **GitHub:** https://github.com/iamvishnusankar/next-sitemap
- **Stars:** 3,700
- **Language:** TypeScript
- **Last release:** March 8, 2025
- **License:** MIT

**Features:**
- Zero-config sitemap generation for all Next.js page types (static, ISR, SSR, dynamic)
- Auto-generates `robots.txt` with configurable policies
- Index sitemap splitting for large sites (50K URL limit per file)
- Google News, image, and video sitemap extensions
- `getServerSideSitemap()` for dynamic runtime generation

```javascript
// next-sitemap.config.js
module.exports = {
  siteUrl: 'https://example.com',
  generateRobotsTxt: true,
  sitemapSize: 5000,
  exclude: ['/admin/*', '/api/*'],
  additionalPaths: async (config) => {
    const pages = await db.getLowPriorityPages(); // pages not in getStaticPaths
    return pages.map(p => ({ loc: p.url, changefreq: 'monthly', priority: 0.3 }));
  },
};
```

---

### 25. Sitemapy (Python)
- **GitHub:** https://github.com/Graham-Schmidt/sitemapy
- **Stars:** 1
- **Language:** Python
- **Last release:** January 2025
- **License:** MIT

**Features:**
- Simple API for programmatic sitemap generation
- Full hreflang support for multilingual Yandex/Google targeting
- Sitemap index support for sites with 50K+ pages
- Built-in gzip compression; safe XML parsing (defusedxml)
- News and Image sitemap extensions
- Load and modify existing sitemaps

```python
from sitemapy import Sitemap, Url

sitemap = Sitemap()
# Add 50K URLs from DB
rows = db.execute("SELECT slug, city, keyword, updated_at FROM pages WHERE published = TRUE")
for row in rows:
    sitemap.add(Url(
        loc=f"https://example.com/{row.city}/{row.slug}/",
        lastmod=row.updated_at,
        changefreq="weekly",
        priority=0.8,
        hreflang={"ru": f"https://example.ru/{row.city}/{row.slug}/"}
    ))
sitemap.write("sitemap.xml", compress=True)
```

---

## Category 8: URL Routing / Slug Generation

### 26. slugify (npm)
- **Package:** https://www.npmjs.com/package/slugify
- **GitHub:** https://github.com/simov/slugify
- **Language:** JavaScript / TypeScript
- **License:** MIT
- **Downloads:** ~10M/week

**Features:**
- Transliterates Cyrillic, Latin-extended, Arabic, Greek characters to ASCII
- Critical for Russian-language pSEO: converts `Москва` → `moskva`
- Configurable replacement character, strict mode, locale-specific processing
- Maintains word boundaries for SEO-readable slugs

```typescript
import slugify from 'slugify';
// Russian city/keyword slugs
const citySlug = slugify('Санкт-Петербург', { lower: true, strict: true, locale: 'ru' });
// → 'sankt-peterburg'
const keywordSlug = slugify('аналитика маркетинга B2B', { lower: true, strict: true });
// → 'analitika-marketinga-b2b'
const pageUrl = `/${citySlug}/${keywordSlug}/`;
```

---

## Category 9: Image Optimization

### 27. Sharp
- **GitHub:** https://github.com/lovell/sharp
- **Stars:** 32,100
- **Language:** JavaScript / C++
- **Last release:** v0.34.5 (November 6, 2025)
- **License:** Apache-2.0

**Features:**
- 4–5x faster than ImageMagick; built on libvips
- Converts to WebP/AVIF (essential for Core Web Vitals on Yandex)
- Resize, crop, compress, watermark in a pipeline
- Supports Node.js (18+), Deno, Bun
- Non-blocking via libuv; runs parallel on multi-core

**Why it matters for pSEO:** When generating 10K+ pages, each with unique OG images or hero images, Sharp processes them in batch without blocking the event loop. Google and Yandex both reward fast-loading images in Core Web Vitals ranking signals.

```typescript
import sharp from 'sharp';
import { readdir } from 'fs/promises';

// Batch optimize all page images
const imageDir = './raw-images';
const outputDir = './public/images';
const files = await readdir(imageDir);

await Promise.all(
  files.map(file =>
    sharp(`${imageDir}/${file}`)
      .resize(1200, 630, { fit: 'cover' }) // OG image standard
      .webp({ quality: 80 })
      .toFile(`${outputDir}/${file.replace(/\.\w+$/, '.webp')}`)
  )
);
```

---

## Category 10: Schema Markup Generation

### 28. schema-dts (Google)
- **GitHub:** https://github.com/google/schema-dts
- **Stars:** 1,200
- **Language:** TypeScript
- **Last release:** Active
- **License:** Apache-2.0

**Features:**
- Official Google project providing TypeScript type definitions for all Schema.org types
- Discriminated union types — TypeScript catches invalid schema combinations at compile time
- `WithContext<T>` helper adds `@context` and `@type` automatically
- `schema-dts-gen` CLI to generate custom TypeScript from Schema.org ontologies
- Supports B2B-relevant types: `LocalBusiness`, `Service`, `Product`, `Article`, `FAQPage`, `BreadcrumbList`

**Why it matters:** Yandex uses structured data for rich snippets in Yandex Search. B2B analytics companies benefit from `Service` + `FAQPage` schemas on programmatic pages.

```typescript
import type { WithContext, Service, FAQPage } from 'schema-dts';

function generateServiceSchema(page: PageData): WithContext<Service> {
  return {
    '@context': 'https://schema.org',
    '@type': 'Service',
    name: page.serviceName,
    serviceType: page.category,
    areaServed: { '@type': 'City', name: page.city },
    provider: {
      '@type': 'Organization',
      name: 'Acme Analytics',
      url: 'https://acme-analytics.com',
    },
    description: page.description,
  };
}

// Inject into page <head>
const schemaJson = JSON.stringify(generateServiceSchema(pageData));
// <script type="application/ld+json">{schemaJson}</script>
```

---

## Category 11: Web Scraping (Data Collection for pSEO)

### 29. Crawlee (Apify)
- **GitHub:** https://github.com/apify/crawlee
- **Stars:** 22,800
- **Language:** TypeScript (60%)
- **Last release:** v3.16.0 (February 6, 2026)
- **License:** Apache-2.0

**Features:**
- Supports Playwright, Puppeteer, Cheerio, JSDOM, raw HTTP
- Persistent URL queue with breadth-first/depth-first crawl ordering
- Automatic proxy rotation + session management
- Browser fingerprint generation to bypass bot detection
- TypeScript-native with generics for typed dataset output
- `crawlee-python` counterpart available (GitHub: apify/crawlee-python)

**pSEO use cases:** Scrape competitor pages for keyword research, collect structured data for page enrichment, harvest pricing/review data as dynamic content.

```typescript
import { PlaywrightCrawler, Dataset } from 'crawlee';

const crawler = new PlaywrightCrawler({
  requestHandlerTimeoutSecs: 60,
  async requestHandler({ request, page, enqueueLinks }) {
    const data = {
      url: request.url,
      title: await page.title(),
      h1: await page.$eval('h1', el => el.textContent),
      metaDescription: await page.$eval(
        'meta[name="description"]', el => el.getAttribute('content')
      ),
    };
    await Dataset.pushData(data);
    await enqueueLinks({ strategy: 'same-domain' });
  },
});
await crawler.run(['https://competitor.com/services']);
```

---

### 30. Scrapy (Python)
- **GitHub:** https://github.com/scrapy/scrapy
- **Stars:** 61,300
- **Language:** Python (100%)
- **Last release:** 2.15.0 (April 2026)
- **License:** BSD-3-Clause

**Features:**
- Async crawling engine; sustained throughput of thousands of pages/minute
- Built-in item pipeline for data cleaning, deduplication, storage
- Middleware system for proxy rotation, user-agent spoofing
- `scrapy-playwright` extension for JS-rendered pages
- Output to JSON, CSV, XML, database via pipelines
- Maintained by Zyte (formerly Scrapinghub)

```python
import scrapy

class CompetitorSpider(scrapy.Spider):
    name = 'competitor'
    start_urls = ['https://competitor.com/sitemap.xml']

    def parse(self, response):
        for url in response.css('loc::text').getall():
            yield scrapy.Request(url, callback=self.parse_page)

    def parse_page(self, response):
        yield {
            'url': response.url,
            'title': response.css('title::text').get(),
            'h1': response.css('h1::text').get(),
            'keywords': response.css('meta[name=keywords]::attr(content)').get(),
            'word_count': len(response.text.split()),
        }
```

---

### 31. Trafilatura (Python)
- **GitHub:** https://github.com/adbar/trafilatura
- **Stars:** 5,700
- **Language:** Python (100%)
- **Last release:** 2.0.0 (December 3, 2024)
- **License:** Apache-2.0

**Features:**
- Best-in-class main content extraction (boilerplate removal)
- Outperforms jusText, Goose3, readability in benchmarks
- Outputs: plain text, Markdown, JSON, CSV, XML, HTML
- Built-in deduplication (exact + near-duplicate via Simhash)
- Used by HuggingFace, IBM, Microsoft Research, Stanford
- Sitemap discovery and crawling built-in

**pSEO use case:** Extract clean body text from competitor pages to understand content depth; use as training data for AI content generation.

```python
import trafilatura

# Fetch and extract main content
downloaded = trafilatura.fetch_url('https://competitor.com/analytics-moscow')
text = trafilatura.extract(downloaded, output_format='json', include_metadata=True)
# Returns: {"title": "...", "author": "...", "text": "...", "date": "..."}
```

---

## Category 12: Duplicate Content Detection

### 32. simhash-py (Moz/SEOmoz)
- **GitHub:** https://github.com/seomoz/simhash-py
- **Stars:** 424
- **Language:** Python (89%) / C++
- **Last release:** v0.4.2 (2021 — stable)
- **License:** MIT

**Features:**
- 64-bit Simhash fingerprinting for near-duplicate detection
- Two pages are near-duplicates if hashes differ by ≤k bits (configurable)
- C++ extension for performance: 1M hashes in ~1.6 seconds
- `simhash-db-py` companion for database-backed cluster detection

**Critical for pSEO:** Programmatically generated pages often have high template overlap. Simhash detects thin/duplicate content before Google penalizes it.

```python
from simhash import Simhash, SimhashIndex

def get_features(text: str) -> list[str]:
    """Extract word-level features for simhash."""
    return text.lower().split()

# Build index of existing pages
page_hashes = [(page['url'], Simhash(get_features(page['body']))) for page in pages]
index = SimhashIndex(page_hashes, k=3)  # k=3: tolerate 3-bit difference

# Check new page before publishing
new_page_hash = Simhash(get_features(new_page_body))
duplicates = index.get_near_dups(new_page_hash)
if duplicates:
    print(f"WARNING: Near-duplicate of {duplicates} — add unique content")
```

---

## Category 13: Internal Linking

### 33. internallinker (PostHog)
- **GitHub:** https://github.com/PostHog/internallinker
- **Stars:** 7
- **Language:** Python (77%)
- **Last release:** December 25, 2021 (Alpha)
- **License:** MIT

**Features:**
- Processes markdown posts with YAML frontmatter keywords
- Generates a JSON keyword-to-URL mapping across all documents
- Automatically inserts `<a>` links while avoiding self-links and duplicates
- Flask web app interface

**Note:** This is alpha/proof-of-concept quality. For production, build a custom TF-IDF or embedding-based linker (see code below).

**Production-grade pattern (custom, TypeScript):**
```typescript
// TF-IDF based internal linking for programmatic pages
import { TfIdf } from 'natural';

const tfidf = new TfIdf();
const pageIndex: Array<{ url: string; terms: string[] }> = [];

// Index all generated pages
for (const page of generatedPages) {
  tfidf.addDocument(page.body);
  pageIndex.push({ url: page.url, terms: extractKeyTerms(page.body) });
}

// For each page, find top 5 most relevant internal links
function getInternalLinks(targetPage: PageData, allPages: PageData[]): string[] {
  const scores = allPages
    .filter(p => p.url !== targetPage.url)
    .map(p => ({
      url: p.url,
      score: tfidf.tfidf(targetPage.primaryKeyword, pageIndex.findIndex(i => i.url === p.url)),
    }))
    .sort((a, b) => b.score - a.score);
  return scores.slice(0, 5).map(s => s.url);
}
```

---

## Scalability & Yandex Compatibility Matrix

| # | Tool | Pages/min (est.) | Yandex Compat. | Build Speed | TypeScript |
|---|------|-----------------|----------------|-------------|-----------|
| 1 | Next.js | 500–2K (ISR) | Excellent | Medium | Native |
| 2 | Astro | 5K–15K | Excellent | Fast | Native |
| 3 | Hugo | 100K+ | Excellent | Fastest | No (Go) |
| 4 | Eleventy | 3K–10K | Excellent | Fast | Plugin |
| 5 | Gatsby | 1K–5K (DSG) | Good | Medium | Supported |
| 6 | Nuxt | 1K–3K (ISR) | Excellent | Medium | Native |
| 7 | Strapi | N/A (CMS) | Via frontend | — | Native |
| 8 | Contentful | N/A (CMS) | Via frontend | — | Native |
| 9 | Sanity | N/A (CMS) | Via frontend | — | Native |
| 10 | Payload | N/A (CMS) | Via Next.js | — | Native |
| 11 | Nunjucks | 10K–50K | Excellent | Very fast | Partial |
| 12 | Handlebars | 10K–50K | Excellent | Very fast | Partial |
| 13 | EJS | 10K–50K | Excellent | Very fast | Partial |
| 14 | Jinja2 | 20K–100K | Excellent | Very fast | No (Py) |
| 15 | Airtable SDK | N/A (data) | Via frontend | — | Partial |
| 16 | Notion SDK | N/A (data) | Via frontend | — | Native |
| 17 | googleapis | N/A (data) | Via frontend | — | Native |
| 18 | Anthropic SDK | ~100/min | Via content | — | Native |
| 19 | OpenAI SDK | ~200/min | Via content | — | Native |
| 20 | IndexNow | 10K/request | Yandex native | Instant | Any |
| 21 | Google Index API | 200/day | Google only | Instant | Native |
| 22 | Yandex WM API | Limited | Yandex native | Near-instant | Any |
| 23 | sitemap.js | 50K+/run | Excellent | Fast | Native |
| 24 | next-sitemap | Unlimited | Excellent | At build | Native |
| 25 | Sitemapy | Unlimited | Excellent | Fast | No (Py) |
| 26 | slugify | 1M+/sec | — | Instant | Native |
| 27 | Sharp | 1K img/min | — | Fast | Native |
| 28 | schema-dts | — | Excellent | — | Native |
| 29 | Crawlee | 1K req/min | — | — | Native |
| 30 | Scrapy | 5K req/min | — | — | No (Py) |
| 31 | Trafilatura | 500/min | — | — | No (Py) |
| 32 | simhash-py | 1M hash/1.6s | — | — | No (Py) |
| 33 | internallinker | — | — | — | No (Py) |

---

## Recommended Stack for B2B Analytics pSEO (TypeScript-First)

### Option A: Next.js + Payload + Strapi (Full-stack, ISR)
- **When to use:** Ongoing content updates, team edits via CMS, ISR for freshness
- **Stack:** Next.js 16 → Payload CMS (same Next.js app) → PostgreSQL → sitemap.js → IndexNow → next-sitemap → Anthropic SDK (batch) → Sharp

### Option B: Hugo + Airtable/Sheets + Python preprocessing (Max throughput)
- **When to use:** 100K+ pages, static only, content rarely changes
- **Stack:** Google Sheets (keyword matrix) → Python/Jinja2 (preprocess + AI fill) → Hugo (build) → sitemap.js → IndexNow + Yandex WM API → Sharp

### Option C: Astro + Strapi + TypeScript pipeline (Balanced)
- **When to use:** Content-driven, 10K–50K pages, fast builds, zero JS
- **Stack:** Strapi v5 (content + API) → Astro 6 (build) → schema-dts → next-sitemap → slugify → Sharp → IndexNow → Anthropic Batch API

### Yandex-Specific Requirements for All Options
1. Pre-rendered HTML in response body (no CSR-only pages)
2. `hreflang` tags if targeting ru + other locales
3. Yandex Webmaster API for URL submission + indexing monitoring
4. IndexNow for instant notification on new/updated pages
5. `robots.txt` with `Yandex:` directive allowing all crawl paths
6. Structured data (`schema-dts`) for rich snippets in Yandex Search
7. Page speed optimization via Sharp (WebP/AVIF) + Core Web Vitals monitoring

---

## Sources Consulted

- [Next.js GitHub](https://github.com/vercel/next.js)
- [Astro GitHub](https://github.com/withastro/astro)
- [Hugo GitHub](https://github.com/gohugoio/hugo)
- [Eleventy GitHub](https://github.com/11ty/eleventy)
- [Gatsby GitHub](https://github.com/gatsbyjs/gatsby)
- [Nuxt GitHub](https://github.com/nuxt/nuxt)
- [Strapi GitHub](https://github.com/strapi/strapi)
- [Contentful.js GitHub](https://github.com/contentful/contentful.js)
- [Sanity Client GitHub](https://github.com/sanity-io/client)
- [Payload CMS GitHub](https://github.com/payloadcms/payload)
- [Nunjucks GitHub](https://github.com/mozilla/nunjucks)
- [Handlebars.js GitHub](https://github.com/handlebars-lang/handlebars.js)
- [EJS GitHub](https://github.com/mde/ejs)
- [Jinja GitHub](https://github.com/pallets/jinja)
- [Airtable.js GitHub](https://github.com/airtable/airtable.js)
- [Notion SDK GitHub](https://github.com/makenotion/notion-sdk-js)
- [Google API Node.js Client GitHub](https://github.com/googleapis/google-api-nodejs-client)
- [Anthropic TypeScript SDK GitHub](https://github.com/anthropics/anthropic-sdk-typescript)
- [OpenAI Node SDK GitHub](https://github.com/openai/openai-node)
- [IndexNow Documentation](https://www.indexnow.org/documentation)
- [Yandex Webmaster API](https://yandex.com/dev/webmaster/)
- [sitemap.js GitHub](https://github.com/ekalinin/sitemap.js)
- [next-sitemap GitHub](https://github.com/iamvishnusankar/next-sitemap)
- [Sitemapy GitHub](https://github.com/Graham-Schmidt/sitemapy)
- [Sharp GitHub](https://github.com/lovell/sharp)
- [schema-dts GitHub](https://github.com/google/schema-dts)
- [Crawlee GitHub](https://github.com/apify/crawlee)
- [Scrapy GitHub](https://github.com/scrapy/scrapy)
- [Trafilatura GitHub](https://github.com/adbar/trafilatura)
- [simhash-py GitHub](https://github.com/seomoz/simhash-py)
- [PostHog internallinker GitHub](https://github.com/PostHog/internallinker)
- [Jamstack.org SSG Directory](https://jamstack.org/generators/)
- [IndexNow + Yandex guide](https://www.indexnow.org/documentation)
