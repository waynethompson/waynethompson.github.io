---
layout: post
title:  "Asking Your Analytics: Cloudflare Web Analytics with MCP and Claude Skills, and Where Google Analytics Fits"
date:   2026-12-07 12:00:00 +1000
categories: [ai, tooling]
tags: [cloudflare, analytics, web-analytics, google-analytics, ga4, mcp, claude-code, skills, ai, privacy, seo]
permalink: /blog/2026/Cloudflare-Analytics-With-MCP-And-Skills/
---

While tidying up this blog's SEO last week, I found something embarrassing in the page header: a Universal Analytics tag. Google stopped processing Universal Analytics data in July 2023, so for more than three years this site has been sending page views nowhere. I had to choose what replaces it, and the way I'd actually use the data has changed since I last set up analytics.

I no longer want to open a dashboard and click through filters. I want to ask "which posts did people read this week, and where did they come from?" and get an answer in the terminal where I'm already working. With MCP servers and Claude skills, that's now a realistic setup. Cloudflare Web Analytics is the best fit for a site like this one. Google Analytics still has a place, though, and it's mostly about AI. It's now the easiest way to see how many people reach you from ChatGPT, Gemini and Claude.

<!--more-->

## Why Cloudflare Web Analytics for a Small Site

This domain already sits behind Cloudflare, which makes the choice easy. Cloudflare Web Analytics is:

- **Free**, with no traffic tiers to worry about for a blog.
- **Cookie-free.** It doesn't fingerprint visitors or track them across sites, so there's no consent banner to add.
- **One line to install**, or no lines at all. For a proxied domain you can switch it on in the dashboard and Cloudflare injects the beacon for you.
- **Light.** The beacon is small and doesn't slow the page, and it reports Core Web Vitals as well as visits.

What you give up is depth. There are no conversion funnels, no audiences, no ad integration and no user-level journeys. For a blog, I don't miss any of that. I want page views, top posts, referrers, countries and whether pages load quickly.

## Analytics You Can Ask Questions

The part that changes how I use it is the API. Cloudflare's analytics, Web Analytics included, sit behind a single GraphQL API. Web Analytics data lives in account-level datasets such as `rumPageloadEventsAdaptiveGroups` and `rumWebVitalsEventsAdaptive`.

GraphQL is a good fit for an AI agent. The schema describes itself, so an agent can look up the fields it needs instead of guessing. Cloudflare publishes a [GraphQL MCP server](https://developers.cloudflare.com/changelog/2025-05-23-graphql-api-explorer/) that does exactly this. It explores the schema, builds a query and runs it against your account. It's a remote server with an OAuth sign-in, so there's no API token to paste into a config file. In Claude Code, adding it is one command:

```bash
claude mcp add --transport http cloudflare-graphql https://graphql.mcp.cloudflare.com/mcp
```

Once it's connected, you can ask questions in plain English:

- "What were the ten most-read pages on waynethompson.com.au last week?"
- "Which referrers sent the most visits in November?"
- "Has the Largest Contentful Paint for the home page got worse this month?"

Behind the scenes, the agent writes a query like this:

```graphql
query TopPages($accountTag: string!, $siteTag: string!) {
  viewer {
    accounts(filter: { accountTag: $accountTag }) {
      rumPageloadEventsAdaptiveGroups(
        filter: { siteTag: $siteTag, date_geq: "2026-11-30", date_leq: "2026-12-06" }
        orderBy: [count_DESC]
        limit: 10
      ) {
        count
        sum { visits }
        dimensions { requestPath }
      }
    }
  }
}
```

You don't have to write that, but it helps to know what it's doing. If an answer looks wrong, ask the agent to show you the query, and check the date range and site filter first.

Cloudflare also publishes a set of agent skills and a Claude Code plugin (`cloudflare/skills`). They cover the wider platform, including Workers, the `cf` CLI and web performance audits. They're worth installing if you use Cloudflare for more than DNS.

## Turning a Question Into a Skill

Asking ad hoc questions is useful. The bigger win is turning the questions you ask every week into a skill. I wrote about [the difference between instructions, skills and agents](/blog/2026/Instructions-Skills-and-Agents/) earlier this year. A weekly traffic report is a textbook skill: a repeatable task with a known shape that Claude should only load when it's needed.

A minimal version looks like this:

```markdown
---
name: weekly-traffic
description: Weekly traffic report for waynethompson.com.au from Cloudflare Web Analytics. Use when asked how the blog is doing, which posts are popular, or where readers come from.
---

1. Use the cloudflare-graphql MCP server. Query rumPageloadEventsAdaptiveGroups
   for the last 7 full days (Monday to Sunday, Australia/Brisbane), and for the
   7 days before that.
2. Report:
   - total visits and page views, with the change from the previous week
   - the top 10 pages by visits
   - the top 10 referrer hosts, with AI assistants (chatgpt.com, gemini.google.com,
     claude.ai, perplexity.ai, copilot.microsoft.com) grouped together
   - any page whose LCP p75 is over 2.5 seconds
3. Compare the top pages with the posts in _posts/ and flag any post published
   in the last 30 days with fewer than 20 visits.
4. Keep the report under 25 lines. Don't speculate about causes.
```

The skill holds the decisions I'd otherwise repeat every time: which date range, which time zone, how to group referrers, what counts as slow. Step 3 is the part a dashboard can't do. Because the skill runs inside the repo, it can join the traffic numbers with the posts themselves. It can tell me which new posts nobody has found yet, which is exactly the list I need for deciding what to share again.

A few practical notes:

- **Give the agent read-only access.** The analytics API only needs read permission. Don't sign in with credentials that can also change DNS or firewall rules when all you want is a report.
- **Sampling is normal.** The "adaptive" datasets sample at high volume. For a small blog the numbers are effectively exact, but don't treat a busy site's figures as accounting data.
- **Write the output somewhere.** I have the skill append a short summary to my promotion notes, so I can see the trend over months without re-running old queries.

## Where Google Analytics Fits Into AI

So why not stop there? Because the way people find content is changing, and Google Analytics has moved to cover it in a couple of ways that matter.

### It now counts visitors sent by AI assistants

In May 2026, GA4 added an [**AI Assistant** channel](https://www.searchenginejournal.com/google-analytics-adds-ai-assistant-as-default-channel-group/574974/) to its default channel group. Visits referred by assistants such as ChatGPT, Gemini and Claude now get their own channel automatically, instead of being lost in "Referral". If you want to know whether AI answers are citing your posts and sending readers, this is the easiest place to see it.

It isn't perfect. Coverage of smaller assistants varies, and [some analysts argue it undercounts](https://searchenginejournal.com/ga4s-ai-assistant-channel-undercounts-your-ai-traffic-how-to-build-one-that-doesnt/580133). The usual fix is a custom channel group that matches on source alone. Many AI visits also arrive with no referrer at all, so they show up as direct traffic in any tool. Treat the number as a floor, not a total.

You can get a rough version of the same thing from Cloudflare by grouping referrer hosts, which is what the skill above does. GA does it for you, and keeps doing it as new assistants appear.

### It has its own MCP server

Google publishes an official [Google Analytics MCP server](https://developers.google.com/analytics/devguides/MCP). It's read-only by default and wraps the Admin API and the Data API. Its `run_report` tool gives an agent the same reporting you'd build in the GA interface. It runs locally as a Python package and uses your Google Cloud credentials:

```json
{
  "mcpServers": {
    "analytics-mcp": {
      "command": "pipx",
      "args": ["run", "analytics-mcp"],
      "env": { "GOOGLE_CLOUD_PROJECT": "your-project-id" }
    }
  }
}
```

The setup takes longer than Cloudflare's. You need a Google Cloud project with the Analytics APIs enabled, and application default credentials with the Analytics read-only scope. Once it's running, the same skill pattern works. You could even write one skill that queries both sources and compares them.

### What neither tool shows you: AI crawlers

There's a third kind of AI traffic, and it's the one JavaScript analytics can't see at all: the crawlers. GPTBot, ClaudeBot, PerplexityBot and the rest fetch your pages to train models or answer questions, but they don't run your analytics script. To GA, and to Cloudflare's beacon, they don't exist.

Cloudflare sees them at the edge, because every request passes through it. Its AI Crawl Control view shows which AI crawlers visit, how often, and which pages they read, and lets you allow or block each one. For a blog that *wants* to be cited by AI answers, this is the other half of the picture. Crawling is the input, and the AI Assistant channel is the output.

## What I'd Recommend

| If you... | Use |
|---|---|
| Run a blog or docs site and want simple, private stats | Cloudflare Web Analytics |
| Want to ask an agent about your traffic | Either; Cloudflare's MCP server is quicker to set up |
| Need conversions, funnels, ads or audiences | Google Analytics |
| Want to measure visits from AI assistants | Google Analytics' AI Assistant channel, or group referrers yourself |
| Want to know which AI crawlers read your content | Cloudflare (AI Crawl Control); no JavaScript tool can see them |

For this blog, I'm replacing the dead Universal Analytics tag with Cloudflare Web Analytics and a weekly-traffic skill. It's free, needs no cookie banner, and the answers come to me instead of me going to a dashboard. I'll keep GA4 in mind for the [LibreSharp SaaS Starter](/blog/2026/LibreSharp-SaaS-Starter/), where sign-ups and trial conversions matter, and where seeing AI referrals in one place would be worth the cookie banner.

The bigger shift is less about which tool you pick and more about how you use it. Analytics used to mean a dashboard you checked when you remembered. With an MCP server and a skill, it becomes a question you can ask at any time, answered with context from your own code and content. That's worth more than any chart I've ever clicked through.
