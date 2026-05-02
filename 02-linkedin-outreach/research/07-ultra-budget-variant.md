# LinkedIn Outreach: ULTRA-BUDGET Variant ($0–50/mo)

**Date:** April 2026  
**Context:** B2B marketing analytics company — outreach to CMOs, Heads of Marketing, Analytics Leads  
**Markets:** Russia (primary) + Global (secondary)  
**Constraint:** Zero SaaS automation subscriptions. LLM API costs not counted (subscription-based).  
**Target budget:** $0–50/mo hard ceiling (infra + proxies only)

---

## Executive Summary

This variant eliminates all paid automation SaaS platforms:

| Replaced | Cost saved | Free alternative |
|----------|-----------|-----------------|
| LinkedIn Sales Navigator ($120/mo) | $120 | Free account + creative search filter stacking |
| Expandi / HeyReach / Dripify ($79–99/mo) | $99 | Patchright + browser-use (open source) |
| Unipile ($55/mo) | $55 | Patchright direct LinkedIn DM execution |
| PhantomBuster ($69/mo) | $69 | Self-hosted n8n + Patchright |
| Proxycurl (CLOSED) | — | Patchright + Camoufox scraping |
| Apify LinkedIn actors ($15–30/mo) | $25 | Self-hosted Playwright scrapers |

**Total saved vs Variant 4 (n8n + Unipile):** $280–370/mo  
**Total remaining spend:** $10–30/mo (proxy) + $4.51/mo (VPS) = **$15–35/mo typical**

**Trade-off:** Volume drops from 500–1,500/mo → 200–400/mo. Ban risk increases from LOW → MEDIUM. Setup complexity increases from 6h → 20–30h. Maintenance doubles to 3–5 hrs/week.

---

## Table of Contents

1. [Infrastructure Stack](#1-infrastructure-stack)
2. [Lead Discovery Without Sales Navigator](#2-lead-discovery-without-sales-navigator)
3. [Profile Scraping: Patchright + Camoufox](#3-profile-scraping-patchright--camoufox)
4. [Enrichment: Apollo Free + Manual Fallbacks](#4-enrichment-apollo-free--manual-fallbacks)
5. [AI Personalization Layer](#5-ai-personalization-layer)
6. [Outreach Execution: Manual Invitations via Patchright](#6-outreach-execution-manual-invitations-via-patchright)
7. [Lead Tracking: Airtable Free Tier](#7-lead-tracking-airtable-free-tier)
8. [n8n Orchestration: Self-Hosted on Shared VPS](#8-n8n-orchestration-self-hosted-on-shared-vps)
9. [Proxy Strategy for Russia](#9-proxy-strategy-for-russia)
10. [Complete Architecture Diagram](#10-complete-architecture-diagram)
11. [Safety Limits and Ban-Risk Model](#11-safety-limits-and-ban-risk-model)
12. [What Breaks at What Scale](#12-what-breaks-at-what-scale)
13. [Clever Alternatives for Paid Features](#13-clever-alternatives-for-paid-features)
14. [Account Warm-Up Protocol](#14-account-warm-up-protocol)
15. [Weekly Operating Routine](#15-weekly-operating-routine)
16. [Budget Breakdown](#16-budget-breakdown)
17. [Upgrade Path](#17-upgrade-path)

---

## 1. Infrastructure Stack

### Core Components

| Component | Tool | Version / Source | Cost |
|-----------|------|-----------------|------|
| Browser automation | Patchright (Python) | github.com/Kaliiiiiiiiii-Vinyzu/patchright-python | $0 |
| Anti-detect browser | Camoufox | github.com/daijro/camoufox | $0 |
| AI browser agent | browser-use | github.com/browser-use/browser-use | $0 |
| Workflow orchestration | n8n (self-hosted) | n8n.io, Docker | $0 (own VPS) |
| Lead database / CRM | Airtable | Free tier (1,200 records/base) | $0 |
| Scraping framework | Playwright (Microsoft) | playwright.dev | $0 |
| VPS host | Contabo / Hetzner CX11 | Shared VPS €4.51/mo | ~$5/mo |
| Residential proxy | SOCKS5 (Russia-routable) | See §9 | $10–20/mo |
| Enrichment | Apollo.io Free | apollo.io (60 credits/mo) | $0 |
| Data fallback | People Data Labs Free | peopledatalabs.com (100/mo) | $0 |

### VPS Sizing

The Hetzner CX11 (€3.79/mo, 2 vCPU, 2 GB RAM, 20 GB SSD) or Contabo VPS S (€4.51/mo) is sufficient for:
- n8n self-hosted (Docker, ~300 MB RAM baseline)
- Patchright headless Chrome session (600–900 MB RAM peak)
- SQLite or Airtable sync scripts

**Critical:** Never run Patchright in headless mode for LinkedIn. Run it headful (non-headless) on a VPS with Xvfb virtual display. LinkedIn detects pure headless mode.

```bash
# Xvfb virtual display on headless VPS
sudo apt install xvfb
Xvfb :99 -screen 0 1280x720x24 &
export DISPLAY=:99

# Then Patchright with channel="chrome", headless=False
```

---

## 2. Lead Discovery Without Sales Navigator

Sales Navigator ($119.99/mo) provides Boolean search, advanced filters, and saved searches. On a free LinkedIn account, you must replicate this creatively.

### 2.1 LinkedIn Free Search Filter Stacking

LinkedIn's free search has filters that, when combined, approximate Sales Navigator targeting:

**Filters available on free LinkedIn account (April 2026):**
- Connections: 2nd degree (warm), 3rd degree (cold)
- Location: city, region, country
- Current company
- Industry
- Job title (keyword search)
- Open to: volunteering, new opportunities (intent signal)

**Power technique — Boolean strings in the search bar:**

```
"head of marketing" OR "marketing director" OR "CMO" OR "VP marketing"
"chief marketing officer" analytics OR data OR insights
"marketing analytics" OR "growth analytics" "director" OR "head" -freelance -consultant
```

LinkedIn free search accepts AND/OR/NOT/quotes in the people search bar — this is the primary free alternative to Sales Navigator filters.

**Geo filter for Russia (requires VPN on operator side):**
- Set location filter to "Russia" or specific city (Moscow, St. Petersburg)
- Run search with Chrome via Patchright + residential proxy to appear as a Russia-based user
- LinkedIn personalizes search results by operator location — matching your proxy geography to target geography improves result quality

### 2.2 LinkedIn Groups as Free Lead Lists

LinkedIn Groups contain self-selected, highly targeted audiences:

**High-value groups for B2B marketing analytics targeting:**
- "Digital Marketing" (largest: 1M+ members)
- "Marketing Analytics & Insights" (targeted: 50K+ members)
- "B2B Sales and Marketing" (300K+ members)
- "CMO Network" (20K+ members, high seniority)
- "Growth Hacking" (400K+ members, analytics-savvy)

**Group member extraction technique:**
1. Join the group (free, approved within 24–48 hrs)
2. Navigate to group → Members tab
3. Filter by location (Russia), industry, title keywords
4. Patchright extracts visible member list (paginated scrolling)
5. Mention shared group membership in connection note: "Fellow member of [Group Name]..." → acceptance rates increase significantly per research guide data

**Group engagement approach (warms prospects before cold invitation):**
- Post 1 valuable comment per day in top groups
- Like/react to CMO posts in groups
- After 3–5 days of engagement: connection request → prospect already recognizes name

### 2.3 LinkedIn Events as Lead Lists

LinkedIn Events (free feature) aggregate decision-makers around specific topics:

- Search for webinars/events on "marketing analytics", "B2B data", "CMO summit"
- Events page lists attendees and those interested
- Patchright extracts event attendee list
- Attendee = self-qualified warm lead (expressed interest in the topic)
- Connection note: "Saw you're attending [Event Name] — would love to connect ahead of it"

### 2.4 Post Engagement Harvesting (free)

Highly effective zero-cost signal source:

1. Find LinkedIn posts by:
   - Your competitors
   - Marketing analytics influencers
   - Industry publications
   - Posts about marketing data, CMO challenges, budget planning
2. Extract all users who reacted or commented (Patchright auto-scroll of reactions list)
3. These users are already engaged with the topic — pre-qualified intent signal
4. Connection rate on engaged audiences: 50–65% (vs 30–40% for cold)

**Automation with Patchright:**
```python
from patchright.sync_api import sync_playwright

def extract_post_reactions(post_url, max_count=100):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=False  # REQUIRED: LinkedIn blocks headless
        )
        context = browser.new_context(
            storage_state="linkedin_session.json",
            viewport={"width": 1280, "height": 720}
        )
        page = context.new_page()
        page.goto(post_url)
        page.wait_for_timeout(2000 + (1000 * random.random()))
        
        # Click "Reactions" count to open modal
        page.locator('[data-test-id="social-actions__reactions"]').click()
        
        reactors = []
        while len(reactors) < max_count:
            # Scroll modal to load more
            page.mouse.wheel(0, 500)
            page.wait_for_timeout(800 + (400 * random.random()))
            
            items = page.locator('.react-connections__entity').all()
            for item in items:
                name = item.locator('.entity-result__title').text_content(timeout=2000)
                url = item.locator('a').get_attribute('href')
                if url and name and url not in [r['url'] for r in reactors]:
                    reactors.append({'name': name.strip(), 'url': url})
            
            # Check if modal has more items to load
            load_more = page.locator('[data-test-id="load-more"]')
            if not load_more.is_visible():
                break
        
        browser.close()
        return reactors
```

### 2.5 Company Employee Lists (free)

For account-based outreach:
1. Find target companies via LinkedIn Company search (filter by industry, size)
2. Navigate to company page → "People" tab
3. Filter by department ("Marketing"), title keywords
4. Patchright extracts visible employees (25–100 per company)
5. Build company-based lead lists at zero cost

---

## 3. Profile Scraping: Patchright + Camoufox

### Why Not Proxycurl?

Proxycurl (Nubela) permanently shut down in January 2026 after a LinkedIn federal lawsuit. All API calls are dead. The ultra-budget replacement is direct browser-based scraping.

### 3.1 Patchright Session Setup

```python
# linkedin_session_init.py
# Run once interactively to capture session cookies

from patchright.sync_api import sync_playwright
import json

def create_session(email: str, password: str, session_path: str = "linkedin_session.json"):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        )
        page = context.new_page()
        
        page.goto("https://www.linkedin.com/login")
        page.wait_for_timeout(1500)
        page.fill("#username", email)
        page.fill("#password", password)
        page.wait_for_timeout(500 + random.randint(0, 1000))
        page.click('[data-litms-control-urn="login-submit"]')
        page.wait_for_url("**/feed/**", timeout=30000)
        
        # Save full session state (cookies + localStorage)
        context.storage_state(path=session_path)
        print(f"Session saved to {session_path}")
        browser.close()
```

**Session refresh:** LinkedIn sessions last 7–14 days. Auto-schedule session refresh weekly via n8n cron → Python script re-authenticates and overwrites session file.

### 3.2 Profile Data Extraction

```python
# profile_scraper.py

import random
import time
from patchright.sync_api import sync_playwright
from dataclasses import dataclass

@dataclass
class LinkedInProfile:
    url: str
    name: str
    headline: str
    company: str
    title: str
    location: str
    connections: str  # "500+" etc.
    about: str
    recent_activity: str  # latest post snippet

def scrape_profile(profile_url: str, session_path: str = "linkedin_session.json") -> LinkedInProfile:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(
            storage_state=session_path,
            viewport={"width": 1280, "height": 720}
        )
        page = context.new_page()
        
        # Human-like delay before navigation
        time.sleep(random.uniform(2.0, 5.0))
        page.goto(profile_url)
        page.wait_for_selector("h1", timeout=15000)
        
        # Simulate reading — random scroll
        for _ in range(random.randint(2, 4)):
            page.mouse.wheel(0, random.randint(300, 600))
            time.sleep(random.uniform(0.8, 2.0))
        
        name = page.locator("h1").first.text_content(timeout=5000).strip()
        headline = page.locator(".text-body-medium").first.text_content(timeout=5000).strip()
        
        # Experience section — current role
        try:
            exp = page.locator('[data-field="experience_company_logo"] ~ div').first
            company = exp.locator('.t-14.t-normal').first.text_content(timeout=3000).strip()
            title = exp.locator('.t-bold').first.text_content(timeout=3000).strip()
        except Exception:
            company, title = "", ""
        
        location = ""
        try:
            location = page.locator('.text-body-small.inline').first.text_content(timeout=3000).strip()
        except Exception:
            pass
        
        about = ""
        try:
            about = page.locator('[data-generated-suggestion-target="ABOUT"]').first.text_content(timeout=3000).strip()[:300]
        except Exception:
            pass
        
        browser.close()
        return LinkedInProfile(
            url=profile_url, name=name, headline=headline,
            company=company, title=title, location=location,
            connections="", about=about, recent_activity=""
        )
```

### 3.3 Camoufox Alternative

For accounts at higher risk (account age < 3 months, no Premium badge), Camoufox offers better fingerprint spoofing via C++-level patches rather than JavaScript injection:

```python
from camoufox.sync_api import Camoufox

with Camoufox(
    headless=False,
    geoip=True,  # matches IP geolocation
    proxy={"server": "socks5://user:pass@proxy-host:port"}
) as browser:
    page = browser.new_page()
    page.context.add_cookies([
        {
            "name": "li_at",
            "value": "YOUR_LI_AT_COOKIE",
            "domain": ".linkedin.com",
            "path": "/"
        }
    ])
    page.goto("https://www.linkedin.com/in/target-profile/")
    page.wait_for_selector("h1")
    # ... extract data
```

**Patchright vs Camoufox:**

| Criterion | Patchright | Camoufox |
|-----------|-----------|---------|
| Base browser | Chrome | Firefox |
| Fingerprint method | JS patches + CDP bypass | C++ engine patches |
| LinkedIn detection resistance | Good (MEDIUM risk) | Better for profiles, MEDIUM risk |
| Setup complexity | Low (pip install) | Medium (custom Firefox build) |
| Memory usage | High (~700 MB) | Medium (~450 MB) |
| Recommended for | Sending invitations | Profile scraping only |

---

## 4. Enrichment: Apollo Free + Manual Fallbacks

### 4.1 Apollo.io Free Tier (60 credits/month)

Apollo provides email addresses and phone enrichment at 60 lookups/month free:

- 60 credits = 60 email lookups for top-priority leads
- Strategy: reserve Apollo credits only for prospects who accepted connection (confirmed ICP) → higher conversion value
- Apollo lookup by LinkedIn URL or name + company

**Prioritization rule:** Do NOT spend Apollo credits on cold leads. Use only after connection accepted AND first message replied.

### 4.2 People Data Labs Free (100/month)

PDL provides 100 enrichment lookups/month free. Returns:
- Work email (when available)
- Job history
- Education
- Social profiles

```python
from peopledatalabs import PDLPY

client = PDLPY(api_key="YOUR_FREE_PDL_KEY")

result = client.person.enrichment(
    profile="linkedin.com/in/target-username",
    pretty=True
)
if result.ok:
    data = result.json()
    email = data.get('work_email') or data.get('personal_emails', [None])[0]
```

**Combined free enrichment:** 160 contacts/month with email discovery at $0.

### 4.3 Hunter.io Free (25/month)

Hunter.io free tier provides 25 email searches per month. Use for companies where PDL and Apollo fail:

```
https://hunter.io/domain-search?domain=company.com
```

Also useful: email verification for 50 contacts/month (prevents bounce on cold email follow-up).

### 4.4 LinkedIn Profile Data as Enrichment

For most B2B outreach, LinkedIn profile data itself is the enrichment:
- Headline → role + expertise
- About section → messaging angles
- Recent posts → personalization hooks
- Shared groups/connections → warm opener

The Patchright scraper (§3.2) extracts all of this at zero cost.

---

## 5. AI Personalization Layer

### 5.1 browser-use for AI-Driven Research

`browser-use` is a Python library enabling LLMs to control a real browser, browse LinkedIn profiles, and generate context-aware messages:

```python
# browser_use_linkedin.py
import asyncio
from browser_use import Agent
from langchain_anthropic import ChatAnthropic

async def research_and_draft_message(profile_url: str) -> str:
    llm = ChatAnthropic(model="claude-sonnet-4-6")  # current as of April 2026
    
    agent = Agent(
        task=f"""
        Go to {profile_url} on LinkedIn.
        Read the person's name, headline, current role, company, and most recent post or activity.
        Then write a connection request note of MAXIMUM 290 characters (LinkedIn limit is 300).
        
        The note must:
        - Reference something specific from their profile (not generic)
        - Mention that I work in marketing analytics for Russian B2B companies
        - Ask a question or state a relevant observation
        - NOT mention a sales pitch or product
        - Sound like a human wrote it, not a template
        
        Return ONLY the connection note text, nothing else.
        """,
        llm=llm
    )
    
    result = await agent.run()
    return result.final_result()

# Usage
if __name__ == "__main__":
    note = asyncio.run(research_and_draft_message("https://linkedin.com/in/username"))
    print(note)
```

**Cost:** Zero (Claude subscription assumed). Time: 45–90 seconds per profile (browser navigation + LLM). Practical throughput: 15–20 profiles/hour.

### 5.2 Batch Template Personalization (faster)

For volume production (>50 profiles/day would require):
1. Patchright batch-scrapes profile data (name, headline, company, recent post)
2. n8n passes structured data to Claude API
3. Claude generates personalized note per profile in <2 seconds

```python
# n8n HTTP Request node payload to Claude API
prompt = f"""
Write a LinkedIn connection request note (max 290 characters) for this person:

Name: {name}
Title: {title} at {company}
Headline: {headline}
Recent activity: {recent_post_snippet}

Requirements:
- Reference one specific detail from their profile
- Mention my work in B2B marketing analytics
- End with a soft question
- No templates, no "I came across your profile"
- Return ONLY the note text
"""
```

**Cost per note:** ~$0.001–0.003 using claude-4.5-haiku (near zero, subscription assumed).

### 5.3 Message Templates for Sequence (post-connection)

After connection accepted, n8n auto-queues follow-up messages via Patchright DM execution:

**Message 1 (Day 1 after accept):**
```
Привет {first_name}, спасибо что приняли! 
Занимаемся маркетинговой аналитикой для B2B — помогаем CMO видеть, какие каналы реально приносят лидов, а не просто трафик.
Интересно, как у вас сейчас устроена аналитика маркетинга?
```

**Message 2 (Day 5, if no reply):**
```
{first_name}, поделился бы с вами одним нашим мини-исследованием по attribution в B2B — там есть цифры по вашей отрасли.
Актуально для вас?
```

**Message 3 (Day 12, final soft CTA):**
```
{first_name}, напишу напрямую — проводим 15-минутные экспресс-аудиты маркетинговой аналитики.
Бесплатно, без обязательств. Интересно?
```

**Safety rule:** Maximum 3 messages per accepted connection. Never message someone who didn't accept.

---

## 6. Outreach Execution: Manual Invitations via Patchright

The core outreach engine replaces Expandi/HeyReach/Unipile with direct Patchright automation.

### 6.1 Connection Request Sender

```python
# connection_sender.py
import random
import time
import json
from patchright.sync_api import sync_playwright
from typing import Optional

def send_connection_request(
    profile_url: str,
    note: str,
    session_path: str = "linkedin_session.json",
    proxy: Optional[str] = None
) -> bool:
    """
    Send a LinkedIn connection request with a personalized note.
    Returns True on success, False on failure.
    """
    with sync_playwright() as p:
        launch_args = {
            "channel": "chrome",
            "headless": False,  # NEVER headless for LinkedIn actions
        }
        browser = p.chromium.launch(**launch_args)
        
        context_args = {
            "storage_state": session_path,
            "viewport": {"width": 1280, "height": 720},
        }
        if proxy:
            context_args["proxy"] = {"server": proxy}
        
        context = browser.new_context(**context_args)
        page = context.new_page()
        
        # Navigate to profile with human-like delay
        time.sleep(random.uniform(3.0, 7.0))
        page.goto(profile_url)
        page.wait_for_selector("h1", timeout=20000)
        
        # Scroll down slightly (human behavior)
        page.mouse.wheel(0, random.randint(200, 400))
        time.sleep(random.uniform(1.5, 3.5))
        
        # Find and click "Connect" button
        connect_btn = page.locator('button:has-text("Connect")').first
        if not connect_btn.is_visible():
            # Try "More" dropdown if Connect is hidden
            more_btn = page.locator('button:has-text("More")').first
            if more_btn.is_visible():
                more_btn.click()
                time.sleep(random.uniform(0.5, 1.0))
                page.locator('span:has-text("Connect")').first.click()
            else:
                browser.close()
                return False  # Already connected or profile restricted
        else:
            connect_btn.click()
        
        time.sleep(random.uniform(0.8, 1.5))
        
        # Click "Add a note" in the modal
        add_note_btn = page.locator('button:has-text("Add a note")')
        if add_note_btn.is_visible():
            add_note_btn.click()
            time.sleep(random.uniform(0.5, 1.0))
            
            # Type the note with human-like speed (not instant paste)
            note_field = page.locator('textarea[name="message"]')
            note_field.click()
            for char in note:
                note_field.type(char)
                time.sleep(random.uniform(0.02, 0.08))
        
        # Send the invitation
        time.sleep(random.uniform(0.5, 1.5))
        page.locator('button:has-text("Send")').click()
        page.wait_for_timeout(2000)
        
        # Verify sent (check for success indicator)
        success = page.locator('.artdeco-toast--success').is_visible() or \
                  not page.locator('button:has-text("Connect")').is_visible()
        
        browser.close()
        return success

# Batch runner — called by n8n daily
def run_daily_batch(leads: list, daily_limit: int = 12):
    results = []
    for i, lead in enumerate(leads[:daily_limit]):
        success = send_connection_request(
            profile_url=lead["linkedin_url"],
            note=lead["personalized_note"]
        )
        results.append({"url": lead["linkedin_url"], "sent": success})
        
        # Inter-request delay: 3–8 minutes (safe interval)
        if i < len(leads) - 1:
            delay = random.uniform(180, 480)  # 3–8 minutes
            time.sleep(delay)
    
    return results
```

### 6.2 DM Sender (post-acceptance messages)

```python
# dm_sender.py

def send_dm(
    profile_url: str,
    message: str,
    session_path: str = "linkedin_session.json"
) -> bool:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(storage_state=session_path)
        page = context.new_page()
        
        time.sleep(random.uniform(2.0, 5.0))
        page.goto(profile_url)
        page.wait_for_selector("h1", timeout=20000)
        
        # Click "Message" button
        msg_btn = page.locator('button:has-text("Message")').first
        if not msg_btn.is_visible():
            browser.close()
            return False
        
        msg_btn.click()
        time.sleep(random.uniform(0.8, 1.5))
        
        # Type message
        msg_box = page.locator('.msg-form__contenteditable')
        msg_box.click()
        for char in message:
            msg_box.type(char)
            time.sleep(random.uniform(0.02, 0.06))
        
        # Send
        time.sleep(random.uniform(0.5, 1.0))
        page.keyboard.press("Enter")  # or click Send button
        page.wait_for_timeout(1500)
        
        browser.close()
        return True
```

### 6.3 Acceptance Checker

Run daily to detect new acceptances and trigger follow-up sequence:

```python
# acceptance_checker.py

def check_pending_invitations(session_path: str = "linkedin_session.json") -> list:
    """Returns list of profiles who accepted since last check."""
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(storage_state=session_path)
        page = context.new_page()
        
        page.goto("https://www.linkedin.com/mynetwork/invitation-manager/sent/")
        page.wait_for_selector('.mn-invitation-list', timeout=15000)
        
        # Scan for recently accepted connections (appear in "Connected" state)
        # vs still "Pending" — check LinkedIn notifications instead
        page.goto("https://www.linkedin.com/notifications/")
        page.wait_for_selector('.nt-list', timeout=15000)
        
        accepted = []
        notifications = page.locator('.nt-card').all()
        for notif in notifications:
            text = notif.text_content(timeout=2000)
            if "accepted your invitation" in text or "accepted" in text.lower():
                profile_link = notif.locator('a[href*="/in/"]').get_attribute('href')
                if profile_link:
                    accepted.append(profile_link.split('?')[0])  # clean URL
        
        browser.close()
        return accepted
```

---

## 7. Lead Tracking: Airtable Free Tier

Airtable free tier allows 1,200 records per base with unlimited bases. For outreach at 10–15 leads/day, this lasts approximately 80–120 days before needing rotation.

**Strategy:** Create a new Airtable base every quarter. Or use the Airtable API to archive old records into a Google Sheet (both free).

### Airtable Base Schema

**Table: Leads**

| Field | Type | Description |
|-------|------|-------------|
| LinkedIn URL | URL | Primary key |
| Name | Text | Full name |
| Title | Text | Current job title |
| Company | Text | Current company |
| Source | Select | groups / post_reactions / company_search / event |
| Status | Select | discovered / scraped / note_generated / invite_sent / accepted / replied / meeting / rejected / archived |
| Personalized Note | Long text | AI-generated connection note |
| Invite Sent At | Date | Date invitation sent |
| Accepted At | Date | Date accepted (auto-filled by checker) |
| Message 1 Sent | Checkbox | |
| Message 2 Sent | Checkbox | |
| Message 3 Sent | Checkbox | |
| Last Reply | Long text | Last message received |
| Reply Date | Date | |
| Signal | Text | Why targeted (post reaction, job change, group, etc.) |
| Apollo Email | Email | Filled after enrichment |
| Notes | Long text | Manual operator notes |

### Airtable → n8n Integration

n8n's built-in Airtable node handles all CRUD operations:
- Add new leads (Create Record)
- Update status after invite sent (Update Record)
- Query for "accepted but no message 1" leads (List Records with filter)
- Generate weekly conversion report (List Records + aggregate)

---

## 8. n8n Orchestration: Self-Hosted on Shared VPS

### Architecture

n8n runs in Docker on the shared VPS alongside the Python scraping scripts. n8n serves as the scheduler and coordinator — it does not run the browser directly, but calls Python scripts via SSH or HTTP.

```
VPS (Hetzner CX11, €3.79/mo)
├── Docker
│   └── n8n container (port 5678)
├── Python venv
│   ├── patchright (browser automation)
│   ├── camoufox (optional anti-detect browser)
│   └── browser-use (AI agent browsing)
├── Chrome / Chromium (for Patchright)
├── Xvfb (virtual display for headful Chrome)
└── SQLite (local backup of Airtable data)
```

### Core n8n Workflows

**Workflow 1: Daily Lead Discovery (Schedule: 09:00 Monday, Wednesday, Friday)**
```
[Cron: 09:00 MWF]
  → [Set: today's source = "post_reactions" / "group_members" (alternating)]
  → [Execute Python Script: extract_leads.py --source={source} --limit=30]
  → [Parse JSON output]
  → [Airtable: Create Records (skip duplicates by URL)]
  → [Send Telegram notification: "Added {n} new leads"]
```

**Workflow 2: Daily Scraping + Note Generation (Schedule: 10:00 daily)**
```
[Cron: 10:00]
  → [Airtable: List Records (status = "discovered", limit = 20)]
  → [For each lead]
      → [Execute Python: scrape_profile.py --url={url}]
      → [Claude API: generate personalized note from profile data]
      → [Airtable: Update Record (status = "scraped", note = {note})]
  → [Notify: "Scraped {n} profiles, notes ready"]
```

**Workflow 3: Daily Invite Sender (Schedule: 11:00 daily)**
```
[Cron: 11:00]
  → [Airtable: List Records (status = "scraped", limit = 12)]
  → [Execute Python: connection_sender.py --batch={json_leads}]
  → [For each result]
      → [Airtable: Update Record (status = "invite_sent", invite_sent_at = now)]
  → [Notify: "Sent {n} invitations"]
```

**Workflow 4: Acceptance Checker + Follow-up Trigger (Schedule: 09:30 daily)**
```
[Cron: 09:30]
  → [Execute Python: acceptance_checker.py]
  → [For each accepted URL]
      → [Airtable: Update Record (status = "accepted", accepted_at = now)]
      → [If message_1_sent = false → queue for Message 1]
  → [Airtable: List Records (status = "accepted", message_1_sent = false)]
  → [For each: Execute Python: dm_sender.py --url={url} --message={msg1}]
  → [Airtable: Update (message_1_sent = true)]
```

**Workflow 5: Follow-up Sequences (Schedule: 10:00 daily)**
```
[Cron: 10:00]
  → [Airtable: List Records where:
      (message_1_sent=true AND message_2_sent=false AND accepted_at < 5 days ago)
      OR
      (message_2_sent=true AND message_3_sent=false AND accepted_at < 12 days ago)]
  → [For each: send appropriate follow-up via dm_sender.py]
  → [Update Airtable flags]
```

---

## 9. Proxy Strategy for Russia

### The Problem

LinkedIn is blocked in Russia since 2016 (Roskomnadzor). Operating LinkedIn automation from inside Russia requires a proxy/VPN. The automation VPS is hosted in Europe, but:
- LinkedIn may flag EU-hosted automation accounts that manage profiles appearing to be in Russia
- Russian-registered LinkedIn accounts benefit from matching proxy geography (Russian IP)

### Option A: Cheap Datacenter Proxy ($0–5/mo) — Higher Risk

Free SOCKS5 proxies (e.g., from proxy-list.download) or cheap datacenter proxies:
- LinkedIn detects datacenter IPs more easily than residential IPs
- Acceptance rate impact: ~15–20% lower acceptance on detected datacenter IPs
- Only use for initial testing or if residential proxy unavailable
- **Never use free proxies for sending invitations** — sessions get flagged immediately

### Option B: Residential Proxy ($10–20/mo) — Recommended

Residential proxy with Russian exit nodes is the minimum viable option for safe operation:

**Options in budget:**
- **Webshare Proxy** — starts at $5–10/mo for 10 GB residential bandwidth (exit nodes include Russia)
- **SOAX** — $99/mo unlimited (too expensive), but SOAX offers pay-as-you-go from $6/GB
- **IPRoyal** — residential proxies from $1.75/GB; 5–10 GB/mo ($9–18/mo) sufficient for 200 profiles/month
- **Proxy-Cheap** — rotating residential from $5/mo (basic tier, ~3 GB)

**Recommended setup for ultra-budget:**
- IPRoyal rotating residential, Russian + EU exit nodes, 5 GB/month = ~$9
- Configure Camoufox/Patchright to use this proxy for all LinkedIn operations
- Keep same exit IP for an entire browser session (sticky session, not rotating per request) — rotating IPs mid-session triggers LinkedIn's behavioral anomaly detection

```python
# Proxy configuration for Patchright
proxy_config = {
    "server": "http://proxy.iproyal.com:12321",
    "username": "your_username",
    "password": "your_password_country-ru_session-linkedin1"
    # IPRoyal sticky session syntax — keeps same IP for duration
}
```

### Option C: Self-Hosted Squid Proxy on Russian VPS ($5–10/mo) — Most Reliable

For operators with existing Russian VPS access:

```bash
# On Russian VPS (or any VPS with Russian IP via ISP)
sudo apt install squid3
# Configure squid.conf for CONNECT + HTTP forwarding
# Point Patchright proxy to: http://your-ru-vps-ip:3128
```

- Most reliable approach: full control, no third-party service dependency
- Cost: Russian VPS at Timeweb or REG.RU ≈ 100–200 RUB/mo ($1–3)
- **Combined with Hetzner EU VPS for n8n:** total infra ~$8–10/mo

### Proxy Usage Discipline

| Situation | Proxy setting |
|-----------|--------------|
| Scraping public profiles | EU datacenter proxy or no proxy |
| Sending invitations | Russian residential (sticky session) |
| Reading messages / inbox | Same IP as the session was created on |
| Session creation (first login) | Use the proxy you'll use for all actions from that account |

**Rule:** LinkedIn tracks IP consistency. If account was created in Moscow, all automation sessions should appear to come from Russian IPs. Switching between EU and Russian IPs within one account = anomaly signal.

---

## 10. Complete Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        LEAD DISCOVERY                               │
│                                                                     │
│  LinkedIn Free Search (Boolean strings)                             │
│  ├── "marketing director" OR "CMO" + location filter               │
│  ├── Group member extraction (Patchright scroll)                    │
│  ├── Post reaction harvesting (engagement → warm leads)             │
│  └── Company employee lists ("People" tab scraping)                 │
│                                                                     │
│  Sources: FREE (no Sales Navigator)                                 │
└────────────────────────────┬────────────────────────────────────────┘
                             │ 30–50 new leads / scrape run (3x/week)
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      n8n ORCHESTRATION                              │
│          (self-hosted Docker, Hetzner VPS €3.79/mo)                 │
│                                                                     │
│  ┌─────────────┐  ┌───────────────┐  ┌──────────────────────────┐  │
│  │  Schedule   │  │  Airtable CRM │  │  Python Script Executor  │  │
│  │  Triggers   │  │  (Free tier)  │  │  (via SSH / HTTP)        │  │
│  │  (5 crons)  │  │  Status mgmt  │  │                          │  │
│  └──────┬──────┘  └───────┬───────┘  └───────────┬──────────────┘  │
│         └─────────────────┼───────────────────────┘                 │
│                           │                                         │
└───────────────────────────┼─────────────────────────────────────────┘
                            │
           ┌────────────────┼────────────────┐
           ▼                ▼                ▼
┌──────────────────┐ ┌─────────────┐ ┌───────────────────────────────┐
│  PROFILE SCRAPER │ │   CLAUDE    │ │    PATCHRIGHT ACTIONS         │
│                  │ │  API / sub  │ │                               │
│  Patchright +    │ │             │ │  connection_sender.py         │
│  Camoufox        │ │  Generate   │ │  ├── 10–12 invitations/day   │
│                  │ │  ≤290-char  │ │  ├── 3–8 min between each    │
│  Scrapes:        │ │  connection │ │  └── Human-like typing speed  │
│  - name/title    │ │  notes +    │ │                               │
│  - headline      │ │  follow-up  │ │  dm_sender.py                 │
│  - about         │ │  messages   │ │  ├── Message 1 (Day 1)        │
│  - recent post   │ │             │ │  ├── Message 2 (Day 5)        │
│                  │ └─────────────┘ │  └── Message 3 (Day 12)       │
└──────────────────┘                 │                               │
                                     │  acceptance_checker.py        │
                                     │  └── Daily scan for new 1st  │
                                     │      degree connections       │
                                     └───────────────────────────────┘
                                                  │
                                                  ▼
                                     ┌───────────────────────────┐
                                     │  RESIDENTIAL PROXY        │
                                     │  (Russian exit node)      │
                                     │  IPRoyal / Squid on RU VPS│
                                     │  ~$10–15/mo               │
                                     └───────────────────────────┘
                                                  │
                                                  ▼
                                     ┌───────────────────────────┐
                                     │  ENRICHMENT (free tiers)  │
                                     │  Apollo: 60 leads/mo      │
                                     │  PDL: 100 leads/mo        │
                                     │  Hunter: 25 emails/mo     │
                                     └───────────────────────────┘
                                                  │
                                                  ▼
                                     ┌───────────────────────────┐
                                     │  AIRTABLE CRM (free)      │
                                     │  Tracks full pipeline:    │
                                     │  discovered → accepted    │
                                     │  → replied → meeting      │
                                     └───────────────────────────┘
```

---

## 11. Safety Limits and Ban-Risk Model

### Safe Daily Limits (Free Account, Warmed)

| Action | Safe limit | Rationale |
|--------|-----------|-----------|
| Connection requests sent | **10–12/day** | LinkedIn free weekly cap ~50; spread across 5 days with buffer |
| InMails | 0 | Free account has no InMail credits |
| Profile views from automation | **15–20/day** | High view velocity = detection signal |
| Messages to 1st degree | **20–30/day** | Unlimited by LinkedIn but high volume = spam detection |
| Post likes/comments | **10–15/day** | Engagement bots flagged if too regular |
| Group actions (join/post) | **1–2/day** | Groups have their own anti-spam detection |

### Warning Signs of Impending Restriction

| Signal | Risk level | Action |
|--------|-----------|--------|
| CAPTCHA during normal browsing | MEDIUM | Stop automation 48 hrs, use different IP |
| "Unusual activity" notification | HIGH | Stop all automation for 7 days |
| Connection request disabled temporarily | HIGH | Stop immediately, wait 14 days |
| Account verification email | MEDIUM | Complete verification, reduce volume 50% |
| Invitation withdrawal prompted | LOW | Normal, withdraw old invites |

### Ban Risk Tiers for This Stack

| Component | Risk category | Specific risk |
|-----------|-------------|--------------|
| Patchright profile viewing | MEDIUM | Fingerprint partially detectable; mitigated by cookie session |
| Patchright invitation sending | MEDIUM-HIGH | Most dangerous action; humanize timing |
| Camoufox profile scraping | MEDIUM | Better fingerprint than Patchright for passive reading |
| n8n scheduling | LOW | n8n itself doesn't touch LinkedIn; only calls Python |
| Residential proxy | LOW-MEDIUM | Reduces IP-based signals; residential >> datacenter |
| Voyager API calls (open-linkedin-api) | HIGH | Avoid entirely in ultra-budget stack — use browser only |

### Account Health Scoring

LinkedIn assigns internal trust scores. Factors that increase score (protect from ban):

- Account age (older = more trusted)
- Profile completeness (photo, headline, experience, 500+ connections)
- Consistent IP geography (don't switch country daily)
- Reciprocal engagement (people interact with your posts)
- Paid Premium badge (even LinkedIn Premium $39.99/mo adds significant score)
- SSI (Social Selling Index) ≥ 50

**SSI optimization (free):**
- Complete profile 100%: photo, banner, custom URL, all fields
- Post 1 piece of content per week (improves "Engaging with insights" pillar)
- Connect with colleagues, clients (improves "Building relationships" pillar)
- Use LinkedIn search regularly (improves "Finding the right people" pillar)

---

## 12. What Breaks at What Scale

### Scale Tier 1: 10–12 invites/day (This Stack's Target)

**Status: SAFE**
- Below LinkedIn's soft detection threshold for free accounts
- Patchright with proper delays and residential proxy rarely triggers flags
- Airtable free tier handles ~1,200 leads per base (3–4 months before rotation needed)
- Single Hetzner VPS handles n8n + one Patchright session without issues

**Bottleneck:** Human review of AI-generated notes (15–20 min/day)

### Scale Tier 2: 20–30 invites/day

**Status: RISKY — requires mitigation**
- Exceeds comfortable free account weekly limit (50/week) at 30/day in 2 days
- Detection risk increases significantly
- What breaks: LinkedIn weekly invite limit triggers, CAPTCHA appears
- Fix: Warm-up a second LinkedIn account, alternate days between accounts

**Infrastructure impact:** Single VPS still sufficient; Airtable fills in 6–8 weeks (rotate to new base)

### Scale Tier 3: 50+ invites/day

**Status: BREAKS — requires paid tools or multi-account**
- Free account hard cap: 50 connection requests per week per LinkedIn's policy
- At this volume, even residential proxies don't prevent pattern detection
- Patchright ban probability within 30 days: >60%
- Airtable fills within 3–4 weeks

**What you need at this point:**
- Multiple LinkedIn accounts ($0) + LinkedIn Premium on at least one ($39.99/mo)
- OR switch to HeyReach ($79/mo) which handles multi-account rotation safely
- Budget ceiling has been exceeded — move to Variant 8 (Russian-First LinkedHelper) or Variant 3 (n8n + HeyReach)

### Scale Tier 4: 100+ invites/day

**Status: IMPOSSIBLE without $100+/mo**
- Requires multiple accounts (5+) with Premium
- Requires commercial anti-detection SaaS (Expandi, HeyReach) or residential proxy pool
- Patchright-only stack cannot safely reach this scale
- This is outside the ultra-budget variant's scope by design

### Breaking Points Summary

| Component | Breaks at | Symptom |
|-----------|-----------|---------|
| LinkedIn free invite limit | 50/week (10/day if spread evenly) | Invites disabled temporarily |
| Airtable free tier | 1,200 records | New records rejected |
| Hetzner CX11 RAM | 2 Patchright sessions simultaneous | OOM crash |
| Apollo free credits | 60/month | Enrichment stops |
| PDL free credits | 100/month | Enrichment stops |
| Hunter free credits | 25/month | Email lookup stops |
| Patchright fingerprint | Random (10–60 day sessions) | CAPTCHA / IP block |

---

## 13. Clever Alternatives for Paid Features

### Sales Navigator ($120/mo) → Free Alternatives

| Sales Navigator Feature | Free Alternative | Quality vs Paid |
|------------------------|-----------------|----------------|
| Boolean search | LinkedIn search bar with OR/AND/NOT | 80% equivalent |
| Saved lead lists | Airtable base with LinkedIn URL | Equal |
| Job change alerts | Apollo.io free job change signals (limited) | 30% equivalent |
| InMail | Post-connection DMs (free) | Equal for 1st degree |
| Advanced company filters | Company search + manual filter | 60% equivalent |
| Lead recommendations | Post reaction harvesting | 70% equivalent |
| Profile view tracking | Manual LinkedIn notifications check | 40% equivalent |

**Gap:** Sales Navigator's biggest advantage is volume + filtering precision. The free stack compensates with quality-first targeting (post reactions, groups) rather than quantity.

### Expandi/HeyReach ($79–99/mo) → Patchright

| Feature | Paid SaaS | Patchright equivalent |
|---------|-----------|----------------------|
| Dedicated IP | Yes | Residential proxy ($10/mo) |
| Auto warm-up | Yes (built-in) | Manual warm-up script (§14) |
| Campaign builder | Visual UI | n8n workflow |
| Inbox management | Unified | LinkedIn native + n8n checker |
| Anti-ban throttling | Built-in | Hard-coded delays in Python |
| Multi-account | Yes | Multiple session files (manual) |
| Safety monitoring | Dashboard | Telegram notifications via n8n |

**Key gap:** Paid SaaS platforms guarantee dedicated IP assignment and real-time safety monitoring. Patchright requires self-management of both.

### PhantomBuster ($69/mo) → Self-Hosted Playwright Actors

PhantomBuster's LinkedIn phantoms are pre-built scrapers. Replace with:
- LinkedIn Profile Scraper → `joeyism/linkedin_scraper` (free, Python)
- LinkedIn Company Scraper → `cullenwatson/StaffSpy` (free, Python)
- LinkedIn Post Reactions → custom Patchright script (§2.4)
- LinkedIn Network Booster → connection_sender.py (§6.1)

### Unipile ($55/mo) → Direct Patchright DM

Unipile provides a REST API for LinkedIn messaging. Replace with `dm_sender.py` (§6.2). Limitation: Unipile's API is synchronous and reliable; Patchright DMs can break if LinkedIn changes its UI. Plan for monthly maintenance of CSS selectors.

### Apify LinkedIn actors ($15–30/mo) → Local Playwright

Most Apify actors that scrape LinkedIn can be replaced with local Playwright scripts:
- `linkedin_scraper` library handles profile scraping
- `StaffSpy` handles employee lists
- Custom Patchright scripts handle post reactions and group members

Total replacement cost: $0 (but 8–12 hours of setup time).

### Clay ($149+/mo) → n8n + Claude API

Clay provides AI-enriched lead qualification. Replace with:
- n8n HTTP node → Claude API
- Prompt: given profile data, score ICP fit 1–10 and explain why
- Cost: near-zero with Claude subscription
- Quality: comparable for simple ICP matching; Clay has more data integrations

---

## 14. Account Warm-Up Protocol

A new LinkedIn account cannot immediately run 10–12 invitations/day. This triggers immediate restriction. Follow this 4-week protocol:

### Week 1: Gentle Foundation (Days 1–7)

- Day 1: Complete profile 100% (photo, banner, headline, about, experience, education)
- Day 1: Add profile URL in bio of any existing social profiles
- Days 2–7: Send 5–8 connection requests to real-life contacts (colleagues, friends, existing clients)
- Manually like and comment on 5–7 posts per day in your feed
- Do NOT use automation at all in Week 1
- Join 3–5 relevant LinkedIn Groups

### Week 2: Controlled Expansion (Days 8–14)

- Days 8–10: 8–10 connection requests/day to warm contacts (colleagues of colleagues, alumni)
- Days 11–14: Begin sending to cold ICP targets, maximum 10/day
- Continue manual engagement: 5 comments/day, 10 likes/day
- Post 1 piece of content (article or update)
- Still no automation — all actions manual or semi-manual

### Week 3: Automation Introduction (Days 15–21)

- Begin running Patchright invitation sender, maximum 8/day
- Run at consistent times (10:00 AM, 2:00 PM) — randomized but within those windows
- Enable n8n workflows at half capacity
- Monitor: LinkedIn sends "review your activity" prompts? → Reduce 30%

### Week 4: Full Operation (Days 22–30)

- Scale to full 10–12 invitations/day via Patchright
- All n8n workflows active
- Continue posting 1–2 times/week to maintain feed activity (trust signal)
- Check acceptance rate: target ≥ 35%. Below 25% → messages not resonating, revise templates

### Ongoing Maintenance

- Post content every 7–10 days (LinkedIn algorithm rewards active accounts with higher trust)
- Do not leave invitation queue empty for more than 14 days (inactivity = lower trust score)
- Withdraw pending invitations older than 21 days (unanswered invitations hurt conversion rate and waste weekly quota)

---

## 15. Weekly Operating Routine

**~3 hours/week total (vs 1 hour for paid SaaS, vs 5–8 hours for enterprise custom)**

### Monday (45 min)

- Review Airtable: acceptances over the weekend → check if Message 1 was sent
- Review n8n execution logs for failed runs
- Identify 15–20 new lead sources for the week (LinkedIn group, competitor post, or topic post)
- Withdraw invitations older than 21 days (Airtable filter: invite_sent_at < 21 days ago AND status = "invite_sent")

### Tuesday–Thursday (automated, 0 manual time)

- n8n runs daily: lead discovery, scraping, invitation sending, follow-up checks
- Telegram notifications confirm each workflow completion
- Only intervene if n8n sends an error alert

### Friday (30 min)

- Review weekly pipeline metrics:
  - Invitations sent (target: 50–60)
  - Acceptance rate (target: ≥35%)
  - Reply rate (target: ≥10% of accepted)
  - Meetings booked
- Adjust ICP targeting if acceptance rate <25%
- Update personalized note templates if needed
- Airtable: archive leads in "rejected" or "archived" status to free space

### Monthly (2 hours)

- Test all Patchright CSS selectors — LinkedIn UI updates break selectors approximately monthly
- Update `patchright` and `camoufox` pip packages (LinkedIn detection arms race)
- Review proxy: change proxy exit IP if same IP used >30 days
- Rotate Airtable base if approaching 1,000 records (200 buffer before 1,200 limit)
- Replenish: Apollo credits reset, PDL credits reset, Hunter credits reset

---

## 16. Budget Breakdown

### Scenario A: Absolute Zero ($0/mo)

Feasible only if:
- Automation VPS already paid for other purposes
- Russian access via personal VPN (not a proxy service)
- Accepting higher ban risk from datacenter IPs

| Item | Cost |
|------|------|
| VPS | $0 (existing) |
| Proxy | $0 (personal VPN) |
| Tools | $0 (all open source) |
| Enrichment | $0 (free tiers only) |
| LLM | $0 (subscription) |
| **Total** | **$0** |

**Trade-offs:** Higher ban risk (30–40% vs 10–15%), no dedicated Russian exit IP, VPN IPs often flagged by LinkedIn.

### Scenario B: Minimal Safe ($15–20/mo) — Recommended

| Item | Cost |
|------|------|
| Hetzner CX11 VPS | €3.79/mo (~$4.50) |
| IPRoyal residential proxy (5 GB/mo, Russian exit) | $9–12 |
| Enrichment (all free tiers) | $0 |
| LLM API (subscription) | $0 |
| Airtable free | $0 |
| **Total** | **$13–17/mo** |

### Scenario C: Comfortable Ultra-Budget ($30–50/mo)

| Item | Cost |
|------|------|
| Hetzner CX21 VPS (extra RAM for stability) | €5.77/mo (~$7) |
| Residential proxy (10 GB/mo, Russian + EU nodes) | $18–22 |
| LinkedIn Premium Career (optional trust boost) | $39.99 |
| Enrichment | $0 |
| **Total (without Premium)** | **$25–30/mo** |
| **Total (with Premium for trust)** | **$63–70/mo** ← exceeds ceiling; skip Premium |

**Recommendation:** Scenario B ($15–17/mo) with dedicated residential proxy is the optimal ultra-budget configuration. The proxy is the only non-negotiable paid component when operating from Russia.

---

## 17. Upgrade Path

When this stack generates enough pipeline to justify investment, upgrade in this order:

### Stage 1 → $50–100/mo (increase volume 2–3×)

- Add LinkedIn Premium Career ($39.99/mo): adds InMail, profile view details, higher trust score, ~100 weekly invite capacity vs free's 50
- Upgrade VPS to Hetzner CX21 ($5.77/mo): run 2 parallel Patchright sessions
- Total: ~$55–60/mo → 20–25 invitations/day safely

### Stage 2 → $100–150/mo (add multi-account rotation)

- Add second LinkedIn account + warm up (6 weeks)
- Optional: n8n.cloud ($20/mo) to eliminate VPS dependency
- Total: ~$120–140/mo → 30–40 invitations/day

### Stage 3 → $150–250/mo (move to Variant 1 or 4)

- Replace Patchright with Dripify Pro ($59/mo): cloud-based, dedicated IP, no maintenance
- OR replace with Unipile API ($55/mo): REST API, more reliable than browser automation
- Keep n8n (self-hosted or cloud) for orchestration
- This is **Variant 1** or **Variant 4** from the main architecture research

### Stage 4 → $250+/mo (agency scale)

- Switch to Variant 3 (n8n + HeyReach multi-account): 1,000–3,000 leads/month
- Full team collaboration, agency-grade safety, multi-seat management

---

## Quick-Reference: Safety Rules Summary

1. **Never exceed 12 connection requests per day** on a free account (hard ceiling for safety)
2. **Always use residential proxy** — never datacenter IPs for sending actions
3. **Never run headless Chrome** for any LinkedIn action — always headful with Xvfb
4. **3–8 minute delays between invitations** — not seconds, not 30 minutes
5. **One consistent IP per LinkedIn account** — do not mix Russian and EU IPs on same account
6. **Withdraw pending invitations after 21 days** — unanswered invites waste quota and hurt score
7. **Warm up 4 weeks** before starting automation on a new account
8. **Post content weekly** — active accounts get more latitude than passive ones
9. **Never send more than 3 messages** to a 1st-degree connection without reply
10. **Stop immediately** if any of: CAPTCHA, "unusual activity" email, invite sending disabled

---

*Document: 07-ultra-budget-variant.md*  
*Version: 1.0, April 2026*  
*Part of: 02-linkedin-outreach/research/ series*
