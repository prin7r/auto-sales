# Automation Templates for Fully Automated Content Marketing
## B2B Marketing Analytics Company — Article Creation & Distribution

**Research Date:** April 2026  
**Scope:** n8n workflows, Make.com blueprints, Zapier automations for fully automated content marketing  
**Target Platforms:** VC.ru, Habr, Medium, LinkedIn, Dzen (Яндекс Дзен), WordPress, Dev.to, Hashnode

---

## Executive Summary

Content marketing automation has reached production maturity in 2026. The n8n marketplace alone contains **9,167+ workflow templates** (2,818 marketing-specific, 1,406 content creation, 538 social media). AI-driven end-to-end pipelines — from keyword research through multi-platform distribution — are now achievable without custom code. For a B2B marketing analytics company, the most relevant patterns are: SEO article generation with research grounding (Perplexity + GPT), RSS-to-multiplatform syndication, YouTube-to-article repurposing, and LinkedIn-first B2B distribution with Telegram approval gates.

**Key finding on Russian platforms:** Native n8n nodes exist for Яндекс Дзен (via RSS feed integration + Yandex Zen node), WordPress (used as relay for Дзен), VKontakte (via VK API), and Telegram. Habr and VC.ru require custom HTTP Request nodes (their APIs are available but not first-class n8n integrations).

---

## Catalog by Category

---

### Category 1: n8n AI Article Generation Workflows

---

#### Workflow 1: SEO Blog Autopilot — Perplexity + GPT + Leonardo + WordPress

**Name:** Auto-generate SEO blog posts with Perplexity, GPT, Leonardo & WordPress  
**Source URL:** https://n8n.io/workflows/6067-auto-generate-seo-blog-posts-with-perplexity-gpt-leonardo-and-wordpress/  
**Complexity:** Advanced  
**Estimated Setup Time:** 30–45 minutes  
**Node Count:** ~12–15 nodes

**Description:**  
A fully autonomous weekly blog publishing pipeline. Runs every Monday at 06:00 AM via CRON, selects a topic from a niche, researches it with Perplexity AI, generates a 1,000–1,500 word article with GPT, creates a cinematic featured image with Leonardo AI, uploads image to WordPress, publishes the post with SEO metadata, and logs the entry in Google Sheets.

**Step-by-Step Process:**
1. **CRON Trigger** — Fires every Monday 06:00 AM
2. **Topic Selection** — Reads next unpublished keyword from Google Sheets
3. **Deduplication Check** — Queries Google Sheets to confirm topic not already published
4. **Sub-workflow Call** — Invokes brand voice / style sub-workflow with topic context
5. **Perplexity Research** — Calls Perplexity AI API to gather supporting citations and context
6. **GPT Content Generation** — Generates 1,000–2,500 word article in structured HTML (title, intro, key takeaways, body sections, conclusion, FAQs)
7. **Leonardo AI Image** — Generates cinematic cover image matching article theme
8. **WordPress Image Upload** — Uploads image with SEO alt text and filename
9. **WordPress Publish** — Creates post with title, content, meta description, category, featured image
10. **Google Sheets Log** — Records title, URL, publish date, status

**Connected Tools:**
- Perplexity AI (research/citations)
- OpenAI GPT-4/GPT-4o (content generation)
- Leonardo AI (image generation)
- WordPress REST API (publishing)
- Google Sheets (content calendar, tracking)
- n8n Schedule Trigger

**Architecture Diagram:**
```
[CRON] → [Google Sheets: Get Topic] → [Check Duplicate] 
  → [Brand Voice Sub-workflow] → [Perplexity: Research] 
  → [GPT: Write Article HTML] → [Leonardo: Generate Image] 
  → [WordPress: Upload Image] → [WordPress: Publish Post] 
  → [Google Sheets: Log Entry]
```

**Adaptations for B2B Marketing Analytics:**
- Replace WordPress with Habr API (HTTP Request node) for tech audience
- Add LinkedIn post generation step after WordPress publish
- Seed topics from your own analytics insights data

---

#### Workflow 2: End-to-End Blog Generation with LLM Agents + GPT-5

**Name:** End-to-End Blog Generation for WordPress with LLM Agents & Image — GPT-5 Optimized  
**Source URL:** https://n8n.io/workflows/6117-end-to-end-blog-generation-for-wordpress-with-llm-agentsandimage-gpt-5-optimized/  
**Complexity:** Advanced  
**Estimated Setup Time:** 45–60 minutes  
**Node Count:** ~15–20 nodes

**Description:**  
Multi-agent content generation pipeline where specialized LLM agents handle different parts of the article (research agent, outline agent, writing agent, SEO agent). Uses GPT-5 model optimization. Each section is written independently to enable very long-form articles (3,000–5,000 words). Final output is published to WordPress with AI-generated featured image.

**Step-by-Step Process:**
1. **Trigger** — Manual or webhook with keyword/topic input
2. **Research Agent** — Dedicated LLM agent for topic research and competitor analysis
3. **Outline Agent** — Structures article into SEO-optimized heading hierarchy
4. **Writing Agent (per section)** — Each H2 section written independently by LLM
5. **SEO Agent** — Generates meta title, meta description, slug, tags
6. **Image Generation** — AI image for featured photo
7. **HTML Assembly** — Combines all sections into clean HTML
8. **WordPress Publish** — Posts with full metadata
9. **Quality Gate** (optional) — Human review before publish

**Connected Tools:**
- OpenAI GPT-5 / GPT-4o
- WordPress REST API
- DALL-E or Leonardo AI (images)
- n8n AI Agent nodes (LangChain-based)

**Architecture Diagram:**
```
[Trigger: keyword] 
  → [Research Agent] → [Outline Agent] 
  → [Writing Agent x N sections (parallel)] 
  → [SEO Agent] → [Image Agent] 
  → [HTML Assembler] → [WordPress Publish]
```

---

#### Workflow 3: Google Trends → Blog → WordPress Autopilot

**Name:** Automated blog publishing with Google Trends, GPT-4, Pexels & WordPress  
**Source URL:** https://n8n.io/workflows/8296-automated-blog-publishing-with-google-trends-gpt-4-pexels-and-wordpress/  
**Complexity:** Intermediate  
**Estimated Setup Time:** 20–30 minutes  
**Node Count:** ~8–10 nodes

**Description:**  
Monitors Google Trends for emerging topics in a specified niche, generates an article with GPT-4, sources a relevant stock photo from Pexels (free), and publishes to WordPress. Ideal for trending-topic content capture. No paid image generation required.

**Step-by-Step Process:**
1. **Schedule Trigger** — Daily or hourly check
2. **Google Trends API** — Fetches trending search queries in niche
3. **Topic Filter** — Selects highest-growth trending term
4. **GPT-4 Article Generation** — Writes 800–1,200 word post
5. **Pexels Image Search** — Finds relevant free stock photo
6. **Image Download** — Retrieves binary image data
7. **WordPress Upload** — Uploads image as featured photo
8. **WordPress Publish** — Publishes post
9. **Tracking** (optional) — Google Sheets log

**Connected Tools:**
- Google Trends (via SerpAPI or direct)
- OpenAI GPT-4
- Pexels API (free stock images)
- WordPress REST API
- Google Sheets

**Architecture Diagram:**
```
[Schedule] → [Google Trends] → [Topic Filter/Select] 
  → [GPT-4: Write] → [Pexels: Find Image] 
  → [Download Image] → [WordPress: Upload + Publish] 
  → [Sheets: Log]
```

---

#### Workflow 4: Trend Research → Notion Content Library

**Name:** Automate trend research to blog content with GPT-4o, DALL-E & Apify to Notion  
**Source URL:** https://n8n.io/workflows/11094-automate-trend-research-to-blog-content-with-gpt-4o-dall-e-and-apify-to-notion/  
**Complexity:** Moderate to Advanced  
**Estimated Setup Time:** 30–45 minutes  
**Node Count:** ~5–7 core nodes

**Description:**  
Uses Apify web scrapers to identify trending topics from across the web, feeds them to GPT-4o to generate blog-ready articles, creates matching images with DALL-E, and stores everything in a Notion database as a content library. Human editors review and approve before publishing. Perfect for teams with editorial workflows.

**Step-by-Step Process:**
1. **Trigger** — Webhook or schedule
2. **Apify Actor** — Web scraping for trending topics (Google, Reddit, Twitter)
3. **Topic Extraction** — Parses scraped data for top opportunities
4. **GPT-4o Writing** — Generates full article from topic
5. **DALL-E Image** — Creates thematic illustration
6. **Notion Storage** — Saves article + image to Notion database with status="Draft"
7. **Notification** — Alerts editor via email/Slack for review

**Connected Tools:**
- Apify (web scraping)
- OpenAI GPT-4o (content)
- OpenAI DALL-E (images)
- Notion (content management)

**Architecture Diagram:**
```
[Trigger] → [Apify: Scrape Trends] → [Extract Topics] 
  → [GPT-4o: Write Article] → [DALL-E: Generate Image] 
  → [Notion: Save Draft] → [Notify Editor]
```

---

#### Workflow 5: Content Strategy Autopilot with Claude AI

**Name:** Automated content strategy with Google Trends, News, Firecrawl & Claude AI  
**Source URL:** https://n8n.io/workflows/7372-automated-content-strategy-with-google-trends-news-firecrawl-and-claude-ai/  
**Complexity:** Advanced  
**Estimated Setup Time:** 45–60 minutes  
**Node Count:** ~10–14 nodes

**Description:**  
Three-phase "AI Editor-in-Chief" pipeline: (1) Identify strongest-growing search trends via Google Trends, (2) Scrape Google News for current articles on those trends with Firecrawl, (3) Generate personalized content recommendations and drafts with Claude AI. Output saved to Notion or Google Docs for editorial queue.

**Step-by-Step Process:**
1. **Schedule Trigger** — Runs weekly
2. **Google Trends Pull** — Fetches rising queries in niche
3. **Growth Ranking** — Sorts by momentum score
4. **Google News Scrape** — Firecrawl retrieves top articles on trending topics
5. **Content Gap Analysis** — Claude identifies what hasn't been covered
6. **Article Draft Generation** — Claude writes initial drafts for top 3 opportunities
7. **SEO Metadata** — Titles, descriptions, keyword targets
8. **Storage** — Saves to Notion/Google Docs
9. **Slack/Email Alert** — Notifies content team

**Connected Tools:**
- Google Trends API
- Google News (via Firecrawl scraper)
- Firecrawl (web content extraction)
- Anthropic Claude AI
- Notion / Google Docs
- Slack (notifications)

**Architecture Diagram:**
```
[Schedule] → [Google Trends] → [Rank by Growth] 
  → [Firecrawl: News Scrape] → [Claude: Gap Analysis] 
  → [Claude: Draft Articles] → [SEO Metadata] 
  → [Notion: Queue] → [Slack: Notify Team]
```

---

### Category 2: Multi-Platform Publishing Automations

---

#### Workflow 6: RSS → Medium + LinkedIn + Instagram (GPT-4o)

**Name:** Transform RSS feeds into platform-optimized content with GPT-4o for Medium, LinkedIn & Instagram  
**Source URL:** https://n8n.io/workflows/8662-transform-rss-feeds-into-content-with-gpt-4o-for-medium-linkedin-and-instagram/  
**Complexity:** Moderate to Advanced  
**Estimated Setup Time:** 30–45 minutes  
**Node Count:** ~10–14 nodes

**Description:**  
Monitors any RSS feed (your blog, competitor blog, industry news), triggers when new content appears, sends it to GPT-4o to generate three platform-specific versions (Medium article, LinkedIn post, Instagram caption), and publishes to all three simultaneously. One of the most directly relevant workflows for the target use case.

**Step-by-Step Process:**
1. **RSS Feed Trigger** — Polls feed every N minutes, fires on new item
2. **Content Extraction** — Parses title, URL, excerpt from RSS item
3. **Full Article Fetch** (optional) — HTTP Request to get full article body
4. **GPT-4o: Medium Version** — Writes full-length Medium article from source
5. **GPT-4o: LinkedIn Version** — Generates 1,300 char professional LinkedIn post
6. **GPT-4o: Instagram Version** — Short engaging caption with hashtags
7. **Medium Publish** — Posts via Medium API (createPost action)
8. **LinkedIn Post** — Posts via LinkedIn API
9. **Instagram Post** — Posts via Instagram Graph API
10. **Status Log** — Records published items

**Connected Tools:**
- RSS Feed Reader (n8n native)
- OpenAI GPT-4o
- Medium API
- LinkedIn API
- Instagram Graph API

**Architecture Diagram:**
```
[RSS Trigger] → [Parse Item] → [Fetch Full Article]
  → [GPT-4o] (parallel branches):
      ├── [Medium: Write & Publish]
      ├── [LinkedIn: Write & Post]
      └── [Instagram: Write & Post]
  → [Log Results]
```

**For Russian Platforms:** Add branches for:
- Habr: **Manual queue only** — no public publishing API; store AI-formatted article in Airtable → human pastes (15 min)
- VC.ru: **Manual queue only** — no confirmed public API; same manual pattern as Habr
- Дзен: RSS feed relay (WordPress → Яндекс.Дзен channel) — recommended automated path

**Medium API note:** API closed to new integrations as of 2025–2026. Step 7 (Medium Publish) only works if you already hold an existing integration token.

---

#### Workflow 7: RSS → Medium via Groq + Gemini + Slack Approval

**Name:** Automate RSS to Medium publishing with Groq, Gemini & Slack approval system  
**Source URL:** https://n8n.io/workflows/6713-automate-rss-to-medium-publishing-with-groq-gemini-and-slack-approval-system/  
**Complexity:** Moderate to Advanced  
**Estimated Setup Time:** 30–45 minutes

**Description:**  
Pulls fresh tech/industry news from RSS feeds, rewrites content into a Medium-native article format using Groq (for speed) and Gemini (for quality), generates a matching cover image, then routes to Slack for editorial approval before publishing. Exemplifies best practice for semi-automated publishing with human control.

**Step-by-Step Process:**
1. **RSS Feed Trigger** — New article detected
2. **Groq: Fast Rewrite** — Speed-processes article into rough draft
3. **Gemini: Polish & Optimize** — Refines tone, length, Medium formatting
4. **Image Generation** — Creates cover image matching content
5. **Slack Approval Message** — Sends draft + preview to editorial Slack channel
6. **Wait for Response** — Workflow pauses until human reacts (approve/reject buttons)
7. **Conditional Branch** — If approved → publish; if rejected → discard or revise
8. **Medium Publish** — Posts article with image via Medium API

**Connected Tools:**
- RSS Reader
- Groq API (LLaMA models, ultra-fast)
- Google Gemini API
- AI Image Generation (DALL-E or Stable Diffusion)
- Slack (approval workflow)
- Medium API

**Architecture Diagram:**
```
[RSS Trigger] → [Groq: Draft] → [Gemini: Polish] 
  → [Image Generation] → [Slack: Send for Approval]
  → [WAIT] → [Human Decision]
      ├── Approved → [Medium: Publish]
      └── Rejected → [Archive/Discard]
```

---

#### Workflow 8: WordPress → Medium Cross-Post

**Name:** Posting from WordPress to Medium  
**Source URL:** https://n8n.io/workflows/2062-posting-from-wordpress-to-medium/  
**Complexity:** Beginner  
**Estimated Setup Time:** 10–15 minutes  
**Node Count:** ~4–5 nodes

**Description:**  
Simplest possible cross-posting: fetches posts from WordPress REST API, reformats them, and publishes to Medium. Handles canonical URL attribution to preserve SEO. Good entry point before building more complex pipelines.

> **Medium API Note:** Medium closed its API to new integrations in 2025–2026. This workflow requires an existing Medium integration token. New users cannot obtain tokens. If Medium is not available, replace with Dev.to API (free, open) or Hashnode API as alternative syndication targets.

**Step-by-Step Process:**
1. **WordPress Trigger** — New post published event or Schedule
2. **WordPress: Get Posts** — Retrieves post data (title, content, tags, canonical URL)
3. **Format Transform** — Cleans HTML, sets Medium-specific fields
4. **Medium: Create Post** — Publishes with canonical link to original

**Connected Tools:**
- WordPress REST API
- Medium API (createPost)

**Architecture Diagram:**
```
[WordPress Trigger] → [Get Post Data] → [Format/Clean HTML] 
  → [Medium: Publish with Canonical]
```

---

#### Workflow 9: ChatGPT → Telegram + WordPress + Яндекс Дзен Autopilot

**Name:** Автопостинг с ChatGPT в Telegram, WordPress и Яндекс Дзен  
**Source URL:** https://prodelo.biz/uslugi-opencart/stsenarii-avtomatizatsii/n8n/avtoposting-c-chatgpt-v-telegram-wordpress-i-yandeks-dzen-scenariy-dlya-n8n  
**Complexity:** Intermediate  
**Estimated Setup Time:** 2–4 hours (includes server setup)  
**Platform:** Russian-market focused

**Description:**  
Russian-language content factory for simultaneous publishing to Telegram channel, WordPress blog, and Яндекс Дзен. Topics managed in Google Sheets. ChatGPT generates unique articles. Images via Flux API (free) or gpt-image-1 (paid, replaces retired DALL-E 3). Extended distribution via RSS to VKontakte and Pinterest, with optional PostMyPost integration for 15+ additional platforms.

**Step-by-Step Process:**
1. **Schedule Trigger** — Runs based on Google Sheets posting calendar
2. **Google Sheets: Get Topic** — Reads next topic row with custom prompt config
3. **ChatGPT API** — Generates article (title, meta, keywords, body)
4. **Image Generation** — Flux API (free) or gpt-image-1 (paid; DALL-E 3 retired 2026-03-04)
5. **WordPress Publish** — Posts article with featured image + SEO meta
6. **Telegram Post** — Sends formatted message to channel via Bot API
7. **Яндекс Дзен** — Published via RSS feed relay from WordPress
8. **RSS Distribution** — VKontakte and Pinterest via RSS export
9. **PostMyPost** (optional) — Distributes to 15+ additional platforms

**Connected Tools:**
- Google Sheets (topic calendar)
- OpenAI ChatGPT API
- Flux API / gpt-image-1 (image generation; DALL-E 3 retired 2026-03-04)
- WordPress REST API
- Telegram Bot API
- Яндекс Дзен (via RSS)
- VKontakte RSS integration
- PostMyPost API (optional, 15+ platforms)

**Architecture Diagram:**
```
[Schedule] → [Google Sheets: Topic] → [ChatGPT: Write]
  → [Image Gen: Flux/gpt-image-1] 
  → (parallel):
      ├── [WordPress: Publish] → [RSS → Яндекс Дзен]
      ├── [Telegram: Post]
      ├── [RSS → VKontakte]
      └── [PostMyPost → 15+ platforms]
```

**Variants Available:** 4 pre-built workflow variants covering different image generation methods and platform combinations

---

### Category 3: Content Repurposing Pipelines

---

#### Workflow 10: YouTube → Blog Post (Gemini AI Transcription)

**Name:** Automated YouTube video to blog post conversion with Gemini AI transcription  
**Source URL:** https://n8n.io/workflows/8037-automated-youtube-video-to-blog-post-conversion-with-gemini-ai-transcription/  
**Complexity:** Moderate  
**Estimated Setup Time:** 20–30 minutes

**Description:**  
Accepts a YouTube URL via webhook, downloads the video's audio track, transcribes it using Gemini AI's transcription capability, transforms the transcript into a structured blog post with title, description, tags, and category, then publishes or saves for review. Reportedly saves 4.5 hours per published video.

**Step-by-Step Process:**
1. **Webhook Trigger** — POST request with YouTube URL payload
2. **YouTube: Download Audio** — Extracts audio track from video
3. **Gemini AI: Transcribe** — Speech-to-text transcription in any language
4. **GPT/Gemini: Restructure** — Converts transcript to blog-ready article with headings
5. **Metadata Generation** — Title, description, tags, category
6. **Publish/Store** — WordPress publish or Notion draft

**Connected Tools:**
- YouTube Data API
- Google Gemini AI (transcription + writing)
- WordPress REST API / Notion
- n8n Webhook

**Architecture Diagram:**
```
[Webhook: YouTube URL] → [Download Audio] 
  → [Gemini: Transcribe] → [Gemini: Restructure to Blog] 
  → [Generate Metadata] → [WordPress/Notion: Save/Publish]
```

**Reported Impact:** 4.5 hours saved per video; 75% reduction in copywriting costs; 400% increase in content velocity.

---

#### Workflow 11: YouTube → Multi-Format Content Library (OpenRouter + Airtable)

**Name:** Repurpose YouTube videos to multiple content types with OpenRouter AI and Airtable  
**Source URL:** https://n8n.io/workflows/6899-repurpose-youtube-videos-to-multiple-content-types-with-openrouter-ai-and-airtable/  
**Complexity:** Moderate  
**Estimated Setup Time:** 20–30 minutes

**Description:**  
Extracts YouTube video transcripts, uses OpenRouter AI (routing to best available model) to generate multiple content formats simultaneously: full blog post, executive summary, LinkedIn post, tweet thread, newsletter section, and video description. All stored in Airtable for content management and distribution.

**Step-by-Step Process:**
1. **Trigger** — New YouTube link added (manual or scheduled)
2. **YouTube: Get Transcript** — Extracts captions / transcript
3. **OpenRouter AI** — Routes to optimal model for each content type
4. **Blog Post Generation** — Full-length article
5. **LinkedIn Post** — Professional summary post
6. **Tweet Thread** — 5–10 tweet breakdown
7. **Newsletter Excerpt** — Ready-to-paste newsletter section
8. **Airtable Storage** — Organizes all formats in structured database
9. **Status Tracking** — Marks each piece as ready for distribution

**Connected Tools:**
- YouTube Data API
- OpenRouter AI (model abstraction layer)
- Airtable (content database)

**Architecture Diagram:**
```
[Trigger: YouTube URL] → [Get Transcript] → [OpenRouter AI]
  → (parallel content generation):
      ├── [Blog Post]
      ├── [LinkedIn Post]
      ├── [Tweet Thread]
      └── [Newsletter Excerpt]
  → [Airtable: Store All Formats]
```

---

#### Workflow 12: YouTube → Blog + AI Image (Dumpling AI + GPT-4o)

**Name:** Auto-generate blog & AI image from YouTube videos with Dumpling AI & GPT-4o  
**Source URL:** https://n8n.io/workflows/4327-auto-generate-blog-and-ai-image-from-youtube-videos-with-dumpling-ai-and-gpt-4o/  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–25 minutes

**Description:**  
Extracts YouTube video data, uses GPT-4o to write a blog post from the video content, and Dumpling AI to generate a matching visual illustration. Produces a complete article package (text + image) ready for publication.

**Step-by-Step Process:**
1. **Trigger** — Webhook or manual with video URL
2. **Dumpling AI: Extract** — Gets video metadata, transcript, key points
3. **GPT-4o: Write Blog** — Full article with structure
4. **Dumpling AI: Generate Image** — Creates matching illustration
5. **Output** — Blog post + image package for publication

**Connected Tools:**
- Dumpling AI (video analysis + image generation)
- OpenAI GPT-4o
- n8n Webhook

---

### Category 4: Social Media Distribution Automations

---

#### Workflow 13: Auto-Publish Articles as Social Posts (X + LinkedIn + Reddit + Threads)

**Name:** Auto-publish web articles as social posts for X, LinkedIn, Reddit & Threads with Gemini AI  
**Source URL:** https://n8n.io/workflows/5128-auto-publish-web-articles-as-social-posts-for-x-linkedin-reddit-and-threads-with-gemini-ai/  
**Complexity:** Moderate to High  
**Estimated Setup Time:** 15–30 minutes  
**Node Count:** ~8–12 nodes

**Description:**  
Takes any web article URL as input, uses Gemini AI to create platform-specific posts for four social networks, and publishes them simultaneously. Also captures live screenshots for post images. Core workflow for multi-platform distribution of B2B content.

**Step-by-Step Process:**
1. **Input Trigger** — Webhook with article URL or RSS trigger
2. **Article Extraction** — Fetches full article content
3. **Screenshot Capture** — Takes live screenshot for visual assets
4. **Gemini AI: Adapt for X** — Short, punchy tweet format
5. **Gemini AI: Adapt for LinkedIn** — Professional, longer-form post
6. **Gemini AI: Adapt for Reddit** — Community-appropriate discussion starter
7. **Gemini AI: Adapt for Threads** — Conversational, engagement-focused
8. **Parallel Publishing** — Posts to all 4 platforms simultaneously
9. **Status Log** — Records publish results

**Connected Tools:**
- Google Gemini AI
- X (Twitter) API
- LinkedIn API
- Reddit API
- Threads (Meta) API
- Screenshot service

**Architecture Diagram:**
```
[Article URL] → [Fetch Content] → [Screenshot]
  → [Gemini AI] → (4 parallel branches):
      ├── [X: Post]
      ├── [LinkedIn: Post]
      ├── [Reddit: Post]
      └── [Threads: Post]
  → [Log Results]
```

---

#### Workflow 14: RSS → Multi-Platform via PostPulse

**Name:** Automate RSS news to multi-platform social media publishing via PostPulse  
**Source URL:** https://n8n.io/workflows/8800-automate-rss-news-to-multi-platform-social-media-publishing-via-postpulse/  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–30 minutes

**Description:**  
RSS feed monitoring with automatic content extraction and distribution to multiple social platforms through PostPulse aggregation service. PostPulse handles platform-specific formatting, scheduling, and analytics. Good choice for teams already using PostPulse.

**Step-by-Step Process:**
1. **RSS Trigger** — Monitors feed for new articles
2. **Content Parse** — Extracts title, excerpt, URL
3. **PostPulse API** — Submits content to PostPulse
4. **PostPulse Distribution** — PostPulse handles multi-platform posting
5. **Analytics Collection** — PostPulse returns engagement data

**Connected Tools:**
- RSS Reader
- PostPulse API (multi-platform aggregator)

---

#### Workflow 15: Content Publishing Factory with Dynamic System Prompts (GPT-4o)

**Name:** AI-powered multi-platform social media content factory with dynamic system prompts & GPT-4o  
**Source URL:** https://n8n.io/workflows/8850-ai-powered-multi-platform-social-media-content-factory-with-dynamic-system-prompts-and-gpt-4o/  
**Complexity:** Moderate to Advanced  
**Estimated Setup Time:** 30–60 minutes

**Description:**  
Advanced content factory with customizable per-platform system prompts stored externally (Google Sheets or Notion). Different tone, style, length, and format rules per platform. GPT-4o generates platform-native content. Supports dynamic prompt updates without touching the workflow.

**Step-by-Step Process:**
1. **Trigger** — Schedule or webhook
2. **Content Source** — Read topic/article from queue
3. **Prompt Library** — Fetch platform-specific prompts from Google Sheets
4. **GPT-4o per Platform** — Generates content using platform-specific prompt
5. **Routing** — Sends each version to respective platform API
6. **Multi-Platform Publish** — Simultaneous posting
7. **Analytics** — Logs engagement data

**Connected Tools:**
- OpenAI GPT-4o
- Google Sheets (prompt library)
- Multiple social platform APIs

---

#### Workflow 16: LinkedIn Content Creator System

**Name:** LinkedIn content creator system  
**Source URL:** https://n8n.io/workflows/6531-linkedin-content-creator-system/  
**Complexity:** Advanced  
**Estimated Setup Time:** 30–45 minutes

**Description:**  
Complete LinkedIn-first content creation system designed for B2B professionals. Pulls past content performance data, researches new topics with Perplexity, generates LinkedIn-optimized posts with brand voice and style, creates matching images, and auto-posts twice per week. Accounts for LinkedIn's algorithm preferences (document posts, carousels, polls vs plain text).

**Step-by-Step Process:**
1. **Schedule Trigger** — Twice weekly
2. **Performance Review** — Reads top-performing past posts for style guidance
3. **Perplexity Research** — Finds new relevant topics in industry
4. **GPT/Claude: Post Draft** — Writes LinkedIn post in established brand voice
5. **Image Generation** — Creates supporting visual
6. **LinkedIn Publish** — Posts via LinkedIn API
7. **Tracking** — Logs post and monitors early engagement

**Connected Tools:**
- Perplexity AI
- OpenAI / Anthropic Claude
- LinkedIn API
- Image Generation AI
- Google Sheets (performance history)

**Architecture Diagram:**
```
[Twice-weekly Schedule] → [Read Performance Data] 
  → [Perplexity: Research Topics] → [GPT: Write Post] 
  → [Image Generation] → [LinkedIn: Publish] 
  → [Track & Log]
```

**GitHub Implementation:** https://github.com/tanishra/Linkedin-Post-Automation

---

### Category 5: Newsletter Automation Workflows

---

#### Workflow 17: AI News Newsletter (GPT + Gmail)

**Name:** Generate and send AI news newsletters automatically with GPT & Gmail  
**Source URL:** https://n8n.io/workflows/4847-generate-and-send-ai-news-newsletters-automatically-with-gpt-and-gmail/  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–30 minutes

**Description:**  
Fully automated newsletter pipeline: collects AI/industry news from configured sources, GPT curates and summarizes, formats into newsletter HTML, sends via Gmail on a scheduled cadence. No manual writing required.

**Step-by-Step Process:**
1. **Schedule Trigger** — Daily or weekly (configurable)
2. **News Collection** — RSS feeds or NewsAPI or Perplexity search
3. **GPT: Curate & Summarize** — Selects top N stories, writes summaries
4. **HTML Formatting** — Assembles newsletter template
5. **Gmail: Send** — Delivers to subscriber list

**Connected Tools:**
- OpenAI GPT (Azure or direct)
- Gmail API
- RSS Reader / NewsAPI / Perplexity

---

#### Workflow 18: Newsletter + Client Delivery (GPT-4o + Google Sheets)

**Name:** Automate newsletter creation & client delivery with GPT-4O, Google Sheets  
**Source URL:** https://n8n.io/workflows/5694-automate-newsletter-creation-and-client-delivery-with-gpt-4o-google-sheets/  
**Complexity:** Intermediate  
**Estimated Setup Time:** 20–35 minutes

**Description:**  
Newsletter automation for agencies or consultants serving multiple clients. Google Sheets manages client list and preferences. GPT-4o generates personalized newsletter content per segment. Google Drive stores archives. Gmail delivers. Tracks delivery status in Sheets.

**Step-by-Step Process:**
1. **Schedule Trigger** — Weekly
2. **Google Sheets: Client List** — Fetches recipients with preference tags
3. **GPT-4o: Generate Content** — Creates newsletter body per segment
4. **Google Drive: Archive** — Saves each newsletter version
5. **Gmail: Batch Send** — Delivers to each client segment

**Connected Tools:**
- OpenAI GPT-4o
- Google Sheets (client management)
- Google Drive (archive)
- Gmail API

---

### Category 6: Content Calendar Management

---

#### Workflow 19: Google Sheets Content Calendar → Buffer Multi-Platform Scheduler

**Name:** Generate & schedule social media content with GPT-4 and Buffer from Google Sheets  
**Source URL:** https://n8n.io/workflows/7517-generate-and-schedule-social-media-content-with-gpt-4-and-buffer-from-google-sheets/  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–30 minutes

**Description:**  
Content calendar lives in Google Sheets (topic, platform, publish date, tone). n8n reads the calendar, sends each topic to GPT-4 for content generation, and pushes scheduled posts to Buffer for multi-platform scheduling. Allows non-technical team members to manage the calendar while automation handles content generation and distribution.

**Step-by-Step Process:**
1. **Schedule Trigger** — Runs daily at 08:00 AM
2. **Google Sheets: Read Calendar** — Fetches posts due today or this week
3. **GPT-4: Generate Content** — Creates content per row's specifications
4. **Buffer: Schedule Post** — Queues post for specified platform and time
5. **Google Sheets: Update Status** — Marks row as "Scheduled"

**Connected Tools:**
- Google Sheets (content calendar)
- OpenAI GPT-4
- Buffer (social media scheduler — supports Twitter, LinkedIn, Facebook, Instagram, Pinterest)

**Architecture Diagram:**
```
[Daily 08:00 Schedule] → [Sheets: Get Today's Posts] 
  → [For Each Post: GPT-4 Generate] 
  → [Buffer: Schedule per Platform] 
  → [Sheets: Mark Scheduled]
```

---

#### Workflow 20: Make.com — Social Media Distributor (Google Sheets → Facebook + Twitter + LinkedIn)

**Name:** Social Media Distribution System  
**Source URL:** https://www.make.com/en/how-to-guides/create-your-own-social-media-distribution-system  
**Platform:** Make.com (formerly Integromat)  
**Complexity:** Intermediate  
**Estimated Setup Time:** 20–30 minutes

**Description:**  
Classic Make.com scenario using Google Sheets as a content queue. Randomly selects a post from the "to be published" sheet, routes it to the appropriate platform via Make's Router, publishes, archives the post in "already published" sheet, and removes from queue. No AI generation — pure distribution automation for pre-written content.

**Step-by-Step Process:**
1. **Make.com Schedule Trigger** — Defined interval (e.g., 3x per day)
2. **Google Sheets: Count Posts** — Gets total in queue
3. **Tools: Random Number** — Generates random row number
4. **Google Sheets: Get Row** — Retrieves post content, platform, link, hashtags
5. **Router Module** — Branches by platform field (FB, TW, LI)
6. **Facebook Pages Module** — Posts to Facebook
7. **Twitter Module** — Posts tweet
8. **LinkedIn Module** — Posts professional update
9. **Google Sheets: Archive Row** — Moves to "published" sheet
10. **Google Sheets: Delete Row** — Removes from queue

**Connected Tools:**
- Google Sheets (4 operations)
- Facebook Pages
- Twitter/X
- LinkedIn
- Make.com Router + Tools

**Architecture Diagram:**
```
[Make Schedule] → [Sheets: Count] → [Random Select] 
  → [Sheets: Get Post] → [Router]
      ├── FB → [Facebook: Post] → [Archive + Delete]
      ├── TW → [Twitter: Post] → [Archive + Delete]
      └── LI → [LinkedIn: Post] → [Archive + Delete]
```

---

### Category 7: RSS-to-Social Pipelines

---

#### Workflow 21: RSS → LinkedIn + X + AI Images + Approval Gate

**Name:** Convert RSS feeds into LinkedIn & X posts with GPT-4o & AI images & approval  
**Source URL:** https://n8n.io/workflows/5376-convert-rss-feeds-into-linkedin-and-x-posts-with-gpt-4o-and-ai-images-and-approval/  
**Complexity:** Intermediate to Advanced  
**Estimated Setup Time:** 30–45 minutes

**Description:**  
Monitors RSS feed, transforms each entry into LinkedIn and X posts via GPT-4o, generates an AI image for each post, sends to an approval queue, and only publishes after human approval. Best practice pattern for B2B content where quality control matters.

**Step-by-Step Process:**
1. **RSS Schedule Trigger** — Polls at regular intervals
2. **RSS Parse** — Extracts article data
3. **GPT-4o: LinkedIn Post** — Platform-adapted professional post
4. **GPT-4o: X Post** — Condensed tweet version
5. **AI Image Generation** — Matching visual asset
6. **Approval Queue** — Routes to reviewer (email/Slack/Telegram)
7. **Wait Node** — Workflow pauses
8. **Human Decision** — Approve or reject
9. **LinkedIn Publish** — Posts approved content
10. **X Publish** — Posts approved tweet

**Connected Tools:**
- RSS Reader
- OpenAI GPT-4o
- AI Image Generation (DALL-E or similar)
- LinkedIn API
- X (Twitter) API
- Email / Slack / Telegram (approval)

---

#### Workflow 22: RSS → Airtable + Multi-Platform via GetLate

**Name:** Automate RSS to social media pipeline with AI, Airtable & GetLate for multiple platforms  
**Source URL:** https://n8n.io/workflows/10090-automate-rss-to-social-media-pipeline-with-ai-airtable-and-getlate-for-multiple-platforms/  
**Complexity:** Intermediate to Advanced  
**Estimated Setup Time:** 30–45 minutes

**Description:**  
Complete RSS-to-social pipeline with Airtable as content hub. RSS items are AI-enhanced with Claude, stored in Airtable with metadata, then scheduled across Twitter/X, LinkedIn, Facebook, and Instagram via GetLate scheduling API. Airtable provides team visibility into what's been published.

**Step-by-Step Process:**
1. **RSS Trigger** — New article detected
2. **Content Parse** — Title, URL, excerpt
3. **Claude AI** — Enhances and adapts content for social
4. **Airtable: Store** — Saves content with platform variants and status
5. **GetLate API** — Schedules posts across all platforms
6. **Airtable: Update Status** — Marks as "Scheduled"
7. **Engagement Collection** (post-publish) — GetLate returns analytics

**Connected Tools:**
- RSS Reader
- Anthropic Claude
- Airtable
- GetLate API (Twitter/X, LinkedIn, Facebook, Instagram)

---

#### Workflow 23: Auto-Generate + Approve RSS Posts (OpenAI + Telegram)

**Name:** Auto-Generate & Approve Social Media Posts from RSS Feeds with OpenAI & Telegram  
**Source URL:** https://n8n.io/workflows/5397-auto-generate-and-approve-social-media-posts-from-rss-feeds-with-openai-and-telegram/  
**Complexity:** Intermediate  
**Estimated Setup Time:** 20–30 minutes

**Description:**  
RSS-to-social with Telegram-based approval — pragmatic choice for solo operators or small teams. AI generates the post, sends it to your Telegram for preview, you hit Approve or Reject directly in chat, and it posts automatically. Popular pattern in Russian-speaking automation community.

**Step-by-Step Process:**
1. **RSS Trigger** — New article
2. **OpenAI: Draft Post** — Generates platform-ready content
3. **Telegram: Send Draft** — Messages to private chat with Approve/Reject buttons
4. **Wait for Response** — Pauses until Telegram callback
5. **Conditional** — Approved → publish; Rejected → skip
6. **Platform Publish** — Posts to configured social networks

**Connected Tools:**
- RSS Reader
- OpenAI
- Telegram Bot API
- Social platform APIs (configurable)

---

### Category 8: AI Image Generation for Articles

---

#### Workflow 24: DALL-E 2 + Human Quality Control Loop

**Name:** Generate and quality control images with DALL-E 2 and human review loop  
**Source URL:** https://n8n.io/workflows/7307-generate-and-quality-control-images-with-dall-e-2-and-human-review-loop/  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–25 minutes

**Description:**  
Generates article images with DALL-E 2, sends to human reviewer, and if rejected, automatically regenerates with an improved prompt. Creates a quality feedback loop for image generation.

**Step-by-Step Process:**
1. **Trigger** — Article content or image prompt input
2. **DALL-E 2: Generate** — Creates initial image
3. **Human Review** — Sends image for approval
4. **Decision Node** — Approved: proceed; Rejected: revise prompt
5. **Prompt Improvement** — AI refines prompt based on rejection
6. **DALL-E 2: Regenerate** — New image with improved prompt
7. **Loop** — Until approved or max attempts reached

**Connected Tools:**
- OpenAI DALL-E 2
- Email / Slack / Telegram (review)

---

#### Workflow 25: Midjourney via KIE.ai Integration

**Name:** Generate AI images & videos with KIE.AI Midjourney API  
**Source URL:** https://n8n.io/workflows/7677-generate-ai-images-and-videos-with-kieai-midjourney-api/  
**Complexity:** Moderate  
**Estimated Setup Time:** 20–30 minutes

**Description:**  
Since Midjourney lacks official API access, KIE.ai provides a gateway API. This workflow generates high-quality Midjourney-style images for articles with an intuitive form interface and real-time progress monitoring. Supports both image and video generation.

**Step-by-Step Process:**
1. **Form/Webhook Trigger** — Accepts image prompt
2. **KIE.ai API Request** — Submits prompt to Midjourney proxy
3. **Poll for Completion** — Async status checking (10-min wait node)
4. **Download Result** — Retrieves generated image in binary
5. **Storage/Use** — Saves to WordPress media library or Google Drive

**Connected Tools:**
- KIE.ai API (Midjourney proxy)
- WordPress / Google Drive (storage)

---

#### Workflow 26: Sora 2 Video Content Factory (Russian-Built)

**Name:** Контент-завод с Sora 2 на n8n (От идеи до публикации на YouTube)  
**Source URL:** https://habr.com/ru/articles/988522/  
**Complexity:** Simple (despite sophisticated output)  
**Estimated Setup Time:** Minimal (workflow file shared via Telegram)  
**Daily Throughput:** 6 videos/day at <$1/day total cost

**Description:**  
Fully autonomous video content factory. Uses a "controlled entropy" approach with hardcoded data arrays (actions, subjects, settings) combined with GLM-4.5-Air for cinematographic prompt generation. Videos rendered via Sora 2 through KIE.ai proxy. Titles generated by OpenRouter LLM. Auto-published to YouTube. Zero human involvement.

**Step-by-Step Process:**
1. **CRON: Every 4 hours** — Triggers pipeline
2. **JavaScript Randomizer** — Selects random Action + Subject + Setting combination
3. **GLM-4.5-Air (OpenRouter)** — Converts combination into cinematographic Sora prompt
4. **KIE.ai: Sora 2 Render** — Submits video generation request
5. **Wait Node: 10 minutes** — Async polling pause
6. **Status Check** — HTTP GET to verify completion
7. **Conditional** — Success → proceed; Failure → stop with notification
8. **Description Writer Agent** — Generates clickbait title + YouTube description
9. **Video Download** — Retrieves binary video file
10. **YouTube API** — Uploads with metadata, category, auto-publish

**Connected Tools:**
- n8n (orchestration)
- Sora 2 via KIE.ai API (video generation, ~$0.15/video)
- GLM-4.5-Air via OpenRouter (prompt generation)
- OpenRouter (title/description)
- YouTube Data API v3

**Architecture Diagram:**
```
[CRON: every 4h] → [JS: Random Combination] 
  → [GLM-4.5-Air: Cinematographic Prompt] 
  → [KIE.ai: Sora 2 Render] → [WAIT 10min] 
  → [Status Check] → [Description Agent] 
  → [Download Video] → [YouTube: Upload + Publish]
```

---

### Category 9: Content Analytics Collection

---

#### Workflow 27: SEO Performance Dashboard (GSC + GA4 + Google Sheets)

**Name:** Automate SEO reporting with Google Search Console, GA4, and Google Sheets  
**Source URL:** https://n8n.io/workflows/11665-automate-seo-reporting-with-google-search-console-ga4-and-google-sheets/  
**Complexity:** Intermediate  
**Estimated Setup Time:** 20–30 minutes

**Description:**  
Weekly automated SEO report that pulls click, impression, CTR, and position data from Google Search Console plus traffic metrics from GA4, formats into a comprehensive Google Sheets report, and optionally sends a Google Slides presentation with AI-written insights.

**Step-by-Step Process:**
1. **Monday Morning Schedule** — Trigger
2. **GSC API** — Fetch last 7/30 days: clicks, impressions, CTR, avg position per page
3. **GA4 API** — Fetch traffic: sessions, bounce rate, duration, conversions
4. **Data Merge** — Join GSC and GA4 data by page URL
5. **Performance Analysis** — Flag declining/improving pages
6. **Google Sheets** — Write formatted report with charts data
7. **AI Insights** — GPT generates written analysis and recommendations
8. **Email/Slack** — Sends summary report to stakeholders

**Connected Tools:**
- Google Search Console API
- Google Analytics 4 API
- Google Sheets API
- OpenAI GPT (insights generation)
- Gmail / Slack (delivery)

**Architecture Diagram:**
```
[Monday 08:00] → [GSC: Fetch Metrics] → [GA4: Fetch Traffic]
  → [Merge by URL] → [Analyze Performance] 
  → [Sheets: Write Report] → [GPT: Write Insights] 
  → [Email: Send Summary]
```

---

#### Workflow 28: Comprehensive SEO Audit with GPT-4 Specialists

**Name:** Comprehensive SEO Audit with GPT-4 Specialists using Analytics, Search Console & PageSpeed  
**Source URL:** https://n8n.io/workflows/6540-comprehensive-seo-audit-with-gpt-4-specialists-using-analytics-search-console-and-pagespeed/  
**Complexity:** Advanced  
**Estimated Setup Time:** 45–60 minutes

**Description:**  
Multi-specialist AI audit that combines Google Analytics, Search Console, and PageSpeed Insights data with GPT-4 "specialist agents" (technical SEO, content quality, UX). Each agent analyzes their domain and produces recommendations. Monthly automated audit replaces manual SEO consultant work.

**Step-by-Step Process:**
1. **Monthly Schedule** — Trigger
2. **Sitemap Crawl** — Fetches all site URLs
3. **GSC Data** — Performance metrics per URL
4. **GA4 Data** — Engagement metrics per URL
5. **PageSpeed Insights** — Core Web Vitals per URL
6. **Homepage Crawl** — Live technical audit
7. **Technical SEO Agent (GPT-4)** — Analyzes technical issues
8. **Content Quality Agent (GPT-4)** — Reviews content performance
9. **UX Agent (GPT-4)** — Evaluates user experience signals
10. **Report Compilation** — Unified recommendations document
11. **Delivery** — Google Drive + email notification

**Connected Tools:**
- Google Search Console API
- Google Analytics 4 API
- PageSpeed Insights API
- OpenAI GPT-4
- Google Drive
- Gmail

---

#### Workflow 29: Marvomatic SEO AI Agent Team (Premium)

**Name:** SEO AI Agent Team — Content Optimization Workflow  
**Source URL:** https://github.com/Marvomatic/n8n-templates  
**Platform:** n8n (premium template)  
**Complexity:** Advanced  
**Estimated Setup Time:** 60–90 minutes

**Description:**  
Multi-agent SEO team using BigQuery, Google Drive, and SERP analysis. Multilingual AI agents handle keyword opportunities, competitor insights, and content optimization recommendations. Generates branded performance reports to inbox. Professional-grade alternative to hiring SEO consultants.

**Components:**
- SEO AI Agent Team (content optimization)
- Keyword Performance Report Generator  
- Website Performance Analysis
- Google Index Checker (deindexing alerts)
- Website SEO Audit Automation
- AI SEO Analyzer for Google AI Overviews
- SERP Analysis Automation

**Connected Tools:**
- Google Search Console
- Google BigQuery (large-scale data)
- Google Drive (reporting)
- SERP API
- Multiple AI models

---

### Category 10: Make.com Content Scenarios

---

#### Workflow 30: Make.com — Fully Automated Multi-Platform Publishing

**Name:** Fully Automated Content Marketing System (CMS → Dev.to + Hashnode + Medium + Social)  
**Source URL:** https://dev.to/alifar/how-we-built-a-fully-automated-content-marketing-system-using-make-and-why-you-should-too-4jbh  
**Platform:** Make.com  
**Complexity:** Advanced  
**Estimated Setup Time:** 2–4 hours

**Description:**  
Complete content syndication system built on Make.com. New article triggers scenario from CMS/Airtable, sets canonical URL to own domain for SEO protection, distributes simultaneously to Dev.to (Forem API), Hashnode (GraphQL API), and Medium (REST API, existing tokens only — API closed to new integrations), then pings search engines via IndexNow and shares to social media.

**Reported Results:** 85% publishing time reduction, 213% increase in organic impressions, 12% CTR from syndication posts.

**Step-by-Step Process:**
1. **CMS/Airtable Trigger** — New article added or status changed to "ready"
2. **Canonical URL Handler** — Sets canonical link to own domain
3. **Metadata Handler** — Prepares tags, description, cover image per platform
4. **Dev.to Module** — POST to Forem API (createArticle)
5. **Hashnode Module** — POST via GraphQL API (createPublication)
6. **Medium Module** — POST to Medium REST API (createPost)
7. **IndexNow** — Pings Google/Bing for instant indexing
8. **Social Sharing** — LinkedIn + Twitter posts announcing article
9. **Audit Log** — Records all publish results in Airtable

**Connected Tools:**
- Airtable / CMS (content source)
- Dev.to Forem API
- Hashnode GraphQL API
- Medium REST API
- IndexNow (search engine ping)
- LinkedIn API
- Twitter API

**Architecture Diagram:**
```
[CMS Trigger] → [Set Canonical URL] → [Prepare Metadata]
  → (parallel):
      ├── [Dev.to: Publish]
      ├── [Hashnode: Publish]
      ├── [Medium: Publish]
      └── [IndexNow: Ping]
  → [Social: LinkedIn + Twitter]
  → [Airtable: Audit Log]
```

---

#### Workflow 31: Make.com — Automated Social Media Content Agent

**Name:** Automated Social Media Content Agent with OpenAI  
**Source URL:** https://medium.com/@wadan/how-to-build-an-automated-content-system-with-openai-and-make-com-a4aa70b81d9f  
**Platform:** Make.com  
**Complexity:** Intermediate  
**Estimated Setup Time:** 30–60 minutes

**Description:**  
Make.com scenario connecting OpenAI to multiple social platforms. Reads article or topic brief, generates platform-specific posts with separate ChatGPT prompts per platform (stored in ChatGPT Assistant Playground), and distributes to all configured channels.

**Step-by-Step Process:**
1. **Schedule Trigger** — Daily or per-content-piece
2. **Input Source** — Google Sheets or Airtable with article/topic
3. **ChatGPT Module (LinkedIn)** — Calls LinkedIn-specific assistant prompt
4. **ChatGPT Module (Twitter)** — Calls Twitter-specific assistant prompt
5. **ChatGPT Module (Facebook)** — Calls Facebook-specific assistant prompt
6. **Router** — Distributes to platform APIs
7. **All Platforms: Post** — Simultaneous publication

**Connected Tools:**
- OpenAI ChatGPT (Responses API — Assistants API deprecated, shuts down August 26, 2026)
- LinkedIn API
- Twitter API
- Facebook Pages API
- Google Sheets / Airtable

---

#### Workflow 32: Make.com — Яндекс Дзен Autopublishing

**Name:** Автопостинг в Яндекс.Дзен через Make.com и нейросети  
**Source URL:** https://vc.ru/id2643428/1925698-avtoposting-v-yandeks-dzen-nastroika-avtomatizatsii  
**Platform:** Make.com  
**Complexity:** Intermediate  
**Estimated Setup Time:** 1–2 hours

**Description:**  
Make.com scenario specifically for Яндекс Дзен auto-posting with AI content generation. Uses Russian-language prompts with AI for Дзен-native article format. Critical for reaching Russian-speaking audiences on the primary Russian content platform.

**Step-by-Step Process:**
1. **Schedule Trigger** — Configured posting frequency
2. **Content Source** — RSS feed or Google Sheets with topics
3. **AI Generation** — Russian-language article with Дзен-friendly format
4. **Image Generation** — Cover image for Дзен post
5. **Яндекс Дзен Module** — Posts via Дзен API or RSS relay

**Connected Tools:**
- AI text generation (OpenAI or Claude, Russian prompts)
- Image generation AI
- Яндекс Дзен API / RSS
- Make.com modules

---

### Category 11: Zapier Content Automations

---

#### Workflow 33: Zapier — Google Docs → WordPress → Social Media

**Name:** AI Blog Post Generation — Google Docs to WordPress with Social Distribution  
**Source URL:** https://zapier.com/automation/content-generation-automation/blog-post-generation  
**Platform:** Zapier  
**Complexity:** Beginner to Intermediate  
**Estimated Setup Time:** 15–30 minutes

**Description:**  
Classic Zapier pipeline: content drafted in Google Docs triggers a Zap that formats and publishes to WordPress, then automatically shares across social media. Simplest entry point for content automation with familiar tools.

**Step-by-Step Process:**
1. **Trigger** — Schedule (daily/weekly) or new Google Docs file event
2. **AI Enrichment** — Zapier AI enriches content (optional)
3. **Formatter** — Structures content for WordPress
4. **WordPress: Publish** — Creates blog post
5. **Facebook Pages: Share** — Auto-shares new post
6. **Twitter: Tweet** — Posts link with excerpt
7. **LinkedIn: Post** — Professional announcement

**Connected Tools:**
- Google Docs / Google Sheets
- Zapier Formatter
- WordPress
- Facebook Pages
- Twitter
- LinkedIn

---

#### Workflow 34: Zapier — URL to LinkedIn Post + Blog Article

**Name:** Content Creation from URL — LinkedIn Post + Blog Article Generator  
**Source URL:** https://zapier.com/shared/content-creation-automation-for-linkedin-and-blog-posts/2c303b7bebc5eda803c9c9dca5e2f5183bf20f16  
**Platform:** Zapier  
**Complexity:** Intermediate  
**Estimated Setup Time:** 20–30 minutes

**Description:**  
Add a URL to Google Sheets → Zap extracts and analyzes article content → checks relevance against business knowledge base (THEO) → generates LinkedIn post → generates full blog article expanding on the content → saves everything back to Google Sheet. Ideal for B2B content teams that curate industry content.

**Step-by-Step Process:**
1. **Google Sheets Trigger** — New URL row added
2. **URL Scraper** — Extracts full article content
3. **AI Relevance Check** — Scores content against business context (THEO KB)
4. **Conditional** — Relevant: proceed; Not relevant: skip
5. **AI: LinkedIn Post** — Generates professional post
6. **AI: Blog Article** — Expands content into full article
7. **Google Sheets: Save** — Writes LinkedIn post + article back to sheet
8. **Review Queue** — Row marked for human review before publishing

**Connected Tools:**
- Google Sheets (trigger + output)
- Zapier AI
- THEO Knowledge Base
- Business context / brand voice prompts

---

## Comparison Matrix

| # | Workflow Name | Platform | Category | Complexity | Setup Time | Key AI Models | Russian Platform Support |
|---|--------------|----------|----------|------------|------------|---------------|--------------------------|
| 1 | SEO Blog Autopilot (Perplexity+GPT+Leonardo) | n8n | Article Gen | Advanced | 30–45 min | GPT-4, Perplexity, Leonardo | Via WP+RSS |
| 2 | End-to-End Blog with LLM Agents | n8n | Article Gen | Advanced | 45–60 min | GPT-5 | Via WP |
| 3 | Google Trends → WordPress | n8n | Article Gen | Intermediate | 20–30 min | GPT-4 | Via WP+RSS |
| 4 | Trend Research → Notion | n8n | Article Gen | Moderate | 30–45 min | GPT-4o, DALL-E | No |
| 5 | Content Strategy with Claude | n8n | Article Gen | Advanced | 45–60 min | Claude AI | No |
| 6 | RSS → Medium+LinkedIn+Instagram | n8n | Multi-platform | Mod-Adv | 30–45 min | GPT-4o | Medium+LinkedIn |
| 7 | RSS → Medium via Groq+Gemini+Slack | n8n | Multi-platform | Mod-Adv | 30–45 min | Groq, Gemini | Medium |
| 8 | WordPress → Medium | n8n | Multi-platform | Beginner | 10–15 min | None | Medium |
| 9 | ChatGPT → Telegram+WP+Дзен | n8n | Multi-platform | Intermediate | 2–4 hrs | ChatGPT | Дзен, VK, Telegram |
| 10 | YouTube → Blog (Gemini) | n8n | Repurposing | Moderate | 20–30 min | Gemini AI | Via WP |
| 11 | YouTube → Multi-Format (OpenRouter) | n8n | Repurposing | Moderate | 20–30 min | OpenRouter | No |
| 12 | YouTube → Blog+Image (Dumpling) | n8n | Repurposing | Moderate | 15–25 min | GPT-4o | No |
| 13 | Articles → X+LinkedIn+Reddit+Threads | n8n | Distribution | Mod-High | 15–30 min | Gemini | LinkedIn |
| 14 | RSS → Multi-Platform (PostPulse) | n8n | Distribution | Moderate | 15–30 min | None | PostPulse dependent |
| 15 | Content Factory + Dynamic Prompts | n8n | Distribution | Mod-Adv | 30–60 min | GPT-4o | LinkedIn |
| 16 | LinkedIn Content Creator System | n8n | Distribution | Advanced | 30–45 min | Perplexity, GPT/Claude | LinkedIn |
| 17 | AI Newsletter (GPT+Gmail) | n8n | Newsletter | Moderate | 15–30 min | GPT | No |
| 18 | Newsletter + Client Delivery | n8n | Newsletter | Intermediate | 20–35 min | GPT-4o | No |
| 19 | Content Calendar → Buffer | n8n | Calendar | Moderate | 15–30 min | GPT-4 | No |
| 20 | Make.com — Sheets → FB+TW+LI | Make.com | Calendar | Intermediate | 20–30 min | None | No |
| 21 | RSS → LinkedIn+X+Images+Approval | n8n | RSS-Social | Int-Adv | 30–45 min | GPT-4o | LinkedIn |
| 22 | RSS → Airtable+GetLate Multi-platform | n8n | RSS-Social | Int-Adv | 30–45 min | Claude | LinkedIn |
| 23 | RSS → Telegram Approval | n8n | RSS-Social | Intermediate | 20–30 min | OpenAI | Via Telegram |
| 24 | DALL-E + Human QC Loop | n8n | AI Images | Moderate | 15–25 min | DALL-E 2 | N/A |
| 25 | Midjourney via KIE.ai | n8n | AI Images | Moderate | 20–30 min | Midjourney | N/A |
| 26 | Sora 2 Video Factory | n8n | AI Images/Video | Simple | Minimal | Sora 2, GLM-4.5-Air | YouTube |
| 27 | SEO Dashboard (GSC+GA4+Sheets) | n8n | Analytics | Intermediate | 20–30 min | GPT | N/A |
| 28 | Comprehensive SEO Audit | n8n | Analytics | Advanced | 45–60 min | GPT-4 | N/A |
| 29 | Marvomatic SEO Agent Team | n8n | Analytics | Advanced | 60–90 min | Multiple | N/A |
| 30 | Make.com — CMS → Dev.to+Hashnode+Medium | Make.com | Multi-platform | Advanced | 2–4 hrs | None | No |
| 31 | Make.com — Social Media Content Agent | Make.com | Distribution | Intermediate | 30–60 min | ChatGPT | No |
| 32 | Make.com — Яндекс Дзен Autopublish | Make.com | Russian Platforms | Intermediate | 1–2 hrs | AI (RU) | Дзен |
| 33 | Zapier — Google Docs → WordPress → Social | Zapier | Multi-platform | Beginner | 15–30 min | Zapier AI | No |
| 34 | Zapier — URL → LinkedIn + Blog | Zapier | B2B Content | Intermediate | 20–30 min | Zapier AI | LinkedIn |

---

## Recommended Architecture for B2B Marketing Analytics Company

### Proposed Stack for Full Automation Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                     CONTENT INPUT LAYER                          │
│  Google Sheets (topic calendar) + Analytics Insights + RSS feeds │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                    RESEARCH LAYER                                 │
│  Perplexity AI (research) + Google Trends (topics) +            │
│  Firecrawl (competitor scraping)                                 │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                 CONTENT GENERATION LAYER                         │
│  GPT-4o / Claude Sonnet (article writing) +                     │
│  DALL-E / Leonardo AI (images)                                   │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                 HUMAN APPROVAL GATE                              │
│  Telegram Bot (approve/reject) OR Slack OR email                 │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│               PRIMARY PUBLISHING LAYER                           │
│  WordPress (relay hub) → Medium (REST API, existing tokens only) │
│  → LinkedIn (API) → Яндекс Дзен (via RSS from WordPress)        │
│  Manual queue: Habr (no public API) + VC.ru (no public API)     │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│              SOCIAL DISTRIBUTION LAYER                           │
│  LinkedIn post + Telegram channel + VKontakte                    │
│  PostMyPost (15+ additional platforms)                           │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                ANALYTICS COLLECTION LAYER                        │
│  GSC + GA4 → Google Sheets dashboard                             │
│  Weekly AI insights report (GPT-4) → Slack/Email                │
└─────────────────────────────────────────────────────────────────┘
```

### Recommended Starting Workflow

**Priority 1 — Immediate (Week 1):** Implement Workflow #9 (ChatGPT → Telegram + WordPress + Дзен) as the foundation. This covers the core Russian-market platforms with Telegram approval gate and is documented in Russian with available support.

**Priority 2 — Week 2–3:** Layer on Workflow #6 (RSS → Medium + LinkedIn + Instagram via GPT-4o) for Western platform distribution. Connect to the same WordPress as content hub.

**Priority 3 — Week 4:** Add Workflow #27 (SEO Dashboard) for analytics collection. Configure weekly performance reports to measure content ROI.

**Priority 4 — Month 2:** Upgrade article generation with Workflow #1 (Full SEO Autopilot with Perplexity + Leonardo) for higher-quality B2B articles with research grounding.

---

## Key GitHub Repositories

| Repository | URL | Content |
|------------|-----|---------|
| awesome-n8n-templates | https://github.com/enescingoz/awesome-n8n-templates | 280+ templates including 6 WordPress + AI blog automation |
| n8n-templates (SEO) | https://github.com/Marvomatic/n8n-templates | SEO + content optimization premium and free templates |
| n8n-automation-templates-5000 | https://github.com/ritik-prog/n8n-automation-templates-5000 | 5,000+ production-ready templates |
| n8n-ai-automations | https://github.com/lucaswalter/n8n-ai-automations | AI automations incl. marketing_team_agent.json |
| n8n-automations (social) | https://github.com/Ahmad-code077/n8n-automations | Facebook + Instagram publishing |
| n8n-free-templates | https://github.com/wassupjay/n8n-free-templates | 200+ plug-and-play templates |
| Linkedin-Post-Automation | https://github.com/tanishra/Linkedin-Post-Automation | LinkedIn post automation from Google Sheets |

---

## Platform API Reference for Russian Platforms

| Platform | API Availability | n8n Integration | Notes |
|----------|-----------------|-----------------|-------|
| WordPress | Full REST API | Native node | Use as relay hub for Дзен |
| Яндекс Дзен | RSS feed only (no public publishing API) | Yandex Zen RSS node | RSS auto-import; requires channel verification |
| Habr | **No public publishing API** (reading API only; publishing API internal-use) | HTTP Request node (read-only) | Manual queue pattern required for publishing |
| VC.ru | **No confirmed public API** for article publishing as of April 2026 | HTTP Request node (unofficial, ToS risk) | Manual queue pattern required; browser automation risky |
| VKontakte | VK API (wall.post) | VK node (community) | Full publishing support |
| Telegram | Bot API | Native node | Widely used for notifications |
| LinkedIn | LinkedIn Posts API | Native node | Rate limits apply; token refresh every 60 days |
| Medium | REST API (closed to new integrations) | Native node | Existing tokens only; no new integration tokens issued |

---

## Sources

- [n8n AI Workflows (6,274+ templates)](https://n8n.io/workflows/categories/ai/)
- [n8n Marketing Automation (2,818+ workflows)](https://n8n.io/workflows/categories/marketing/)
- [awesome-n8n-templates GitHub](https://github.com/enescingoz/awesome-n8n-templates)
- [n8n-templates SEO GitHub (Marvomatic)](https://github.com/Marvomatic/n8n-templates)
- [n8n-automation-templates-5000](https://github.com/ritik-prog/n8n-automation-templates-5000)
- [n8n-ai-automations (lucaswalter)](https://github.com/lucaswalter/n8n-ai-automations)
- [Workflow #1: Auto-generate SEO blog posts (Perplexity+GPT+Leonardo+WordPress)](https://n8n.io/workflows/6067-auto-generate-seo-blog-posts-with-perplexity-gpt-leonardo-and-wordpress/)
- [Workflow #2: End-to-End Blog with LLM Agents GPT-5](https://n8n.io/workflows/6117-end-to-end-blog-generation-for-wordpress-with-llm-agentsandimage-gpt-5-optimized/)
- [Workflow #3: Google Trends + GPT-4 + Pexels + WordPress](https://n8n.io/workflows/8296-automated-blog-publishing-with-google-trends-gpt-4-pexels-and-wordpress/)
- [Workflow #4: Trend Research to Notion (GPT-4o+DALL-E+Apify)](https://n8n.io/workflows/11094-automate-trend-research-to-blog-content-with-gpt-4o-dall-e-and-apify-to-notion/)
- [Workflow #5: Content Strategy with Claude AI](https://n8n.io/workflows/7372-automated-content-strategy-with-google-trends-news-firecrawl-and-claude-ai/)
- [Workflow #6: RSS to Medium+LinkedIn+Instagram (GPT-4o)](https://n8n.io/workflows/8662-transform-rss-feeds-into-content-with-gpt-4o-for-medium-linkedin-and-instagram/)
- [Workflow #7: RSS to Medium via Groq+Gemini+Slack](https://n8n.io/workflows/6713-automate-rss-to-medium-publishing-with-groq-gemini-and-slack-approval-system/)
- [Workflow #8: WordPress to Medium](https://n8n.io/workflows/2062-posting-from-wordpress-to-medium/)
- [Workflow #9: ChatGPT + Telegram + WordPress + Дзен (Russian)](https://prodelo.biz/uslugi-opencart/stsenarii-avtomatizatsii/n8n/avtoposting-c-chatgpt-v-telegram-wordpress-i-yandeks-dzen-scenariy-dlya-n8n)
- [Workflow #10: YouTube to Blog (Gemini)](https://n8n.io/workflows/8037-automated-youtube-video-to-blog-post-conversion-with-gemini-ai-transcription/)
- [Workflow #11: YouTube Multi-Format (OpenRouter+Airtable)](https://n8n.io/workflows/6899-repurpose-youtube-videos-to-multiple-content-types-with-openrouter-ai-and-airtable/)
- [Workflow #12: YouTube to Blog+Image (Dumpling+GPT-4o)](https://n8n.io/workflows/4327-auto-generate-blog-and-ai-image-from-youtube-videos-with-dumpling-ai-and-gpt-4o/)
- [Workflow #13: Articles to X+LinkedIn+Reddit+Threads (Gemini)](https://n8n.io/workflows/5128-auto-publish-web-articles-as-social-posts-for-x-linkedin-reddit-and-threads-with-gemini-ai/)
- [Workflow #14: RSS to Multi-Platform (PostPulse)](https://n8n.io/workflows/8800-automate-rss-news-to-multi-platform-social-media-publishing-via-postpulse/)
- [Workflow #15: Content Factory Dynamic Prompts (GPT-4o)](https://n8n.io/workflows/8850-ai-powered-multi-platform-social-media-content-factory-with-dynamic-system-prompts-and-gpt-4o/)
- [Workflow #16: LinkedIn Content Creator System](https://n8n.io/workflows/6531-linkedin-content-creator-system/)
- [Workflow #17: AI Newsletter (GPT+Gmail)](https://n8n.io/workflows/4847-generate-and-send-ai-news-newsletters-automatically-with-gpt-and-gmail/)
- [Workflow #18: Newsletter + Client Delivery (GPT-4o)](https://n8n.io/workflows/5694-automate-newsletter-creation-and-client-delivery-with-gpt-4o-google-sheets/)
- [Workflow #19: Content Calendar to Buffer (GPT-4)](https://n8n.io/workflows/7517-generate-and-schedule-social-media-content-with-gpt-4-and-buffer-from-google-sheets/)
- [Workflow #20: Make.com Social Distribution System](https://www.make.com/en/how-to-guides/create-your-own-social-media-distribution-system)
- [Workflow #21: RSS to LinkedIn+X+Images+Approval](https://n8n.io/workflows/5376-convert-rss-feeds-into-linkedin-and-x-posts-with-gpt-4o-and-ai-images-and-approval/)
- [Workflow #22: RSS to Airtable+GetLate](https://n8n.io/workflows/10090-automate-rss-to-social-media-pipeline-with-ai-airtable-and-getlate-for-multiple-platforms/)
- [Workflow #23: RSS+OpenAI+Telegram Approval](https://n8n.io/workflows/5397-auto-generate-and-approve-social-media-posts-from-rss-feeds-with-openai-and-telegram/)
- [Workflow #24: DALL-E + Human QC Loop](https://n8n.io/workflows/7307-generate-and-quality-control-images-with-dall-e-2-and-human-review-loop/)
- [Workflow #25: Midjourney via KIE.ai](https://n8n.io/workflows/7677-generate-ai-images-and-videos-with-kieai-midjourney-api/)
- [Workflow #26: Sora 2 Video Factory (Habr Russian)](https://habr.com/ru/articles/988522/)
- [Workflow #27: SEO Reporting GSC+GA4+Sheets](https://n8n.io/workflows/11665-automate-seo-reporting-with-google-search-console-ga4-and-google-sheets/)
- [Workflow #28: Comprehensive SEO Audit GPT-4](https://n8n.io/workflows/6540-comprehensive-seo-audit-with-gpt-4-specialists-using-analytics-search-console-and-pagespeed/)
- [Workflow #29: Marvomatic SEO Agent Team](https://github.com/Marvomatic/n8n-templates)
- [Workflow #30: Make.com Multi-Platform Publishing](https://dev.to/alifar/how-we-built-a-fully-automated-content-marketing-system-using-make-and-why-you-should-too-4jbh)
- [Workflow #31: Make.com Social Content Agent](https://medium.com/@wadan/how-to-build-an-automated-content-system-with-openai-and-make-com-a4aa70b81d9f)
- [Workflow #32: Make.com Яндекс Дзен](https://vc.ru/id2643428/1925698-avtoposting-v-yandeks-dzen-nastroika-avtomatizatsii)
- [Workflow #33: Zapier Blog Post Generation](https://zapier.com/automation/content-generation-automation/blog-post-generation)
- [Workflow #34: Zapier URL to LinkedIn+Blog](https://zapier.com/shared/content-creation-automation-for-linkedin-and-blog-posts/2c303b7bebc5eda803c9c9dca5e2f5183bf20f16)
- [Russian Content Factory Case Study (Habr)](https://habr.com/ru/articles/956714/)
- [n8n for B2B Content Automation — CXL Course](https://cxl.com/institute/live-course/n8n-content-automations/)
- [Make.com Content Automation Success Stories](https://www.make.com/en/blog/success-stories-make-it-in-content-marketing)
- [Postmypost n8n Integration Guide](https://postmypost.io/ru/resources/ot-idei-do-publikatsii-za-minutu-kak-n8n-avtomatiziruet-ves-protsess-raboty-s-kontentom/)
- [LinkedIn Automation with n8n (tanishra)](https://github.com/tanishra/Linkedin-Post-Automation)
