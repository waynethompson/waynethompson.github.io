---
layout: post
title:  "Instructions vs. Skills vs. Agents: Knowing the Difference Will Save You Tokens"
date:   2026-07-29 12:00:00 +1000
categories: [ai, tooling]
tags: [claude, github-copilot, ai-agents, prompt-engineering, developer-tools, context-window]
permalink: /blog/2026/Instructions-Skills-and-Agents/
image:
  path: /assets/images/og/instructions-skills-and-agents.png
  width: 1200
  height: 630
---
I keep running into the same setup when I look at how people configure their coding assistants: one giant instructions file with everything crammed into it. Coding standards, one-off workflows, edge-case rules that only apply once a month, all loaded into context on every request whether it's needed or not.

That's a habit, not a strategy, and an expensive one. Instructions, skills and agents solve three different problems. Mix them up and you either fill your context window with things you didn't need this turn, or you expect something to happen automatically that was never going to trigger.

<!--more-->

The difference comes down to *when* content enters the model's context and *how long* it stays there:

- **Instructions** load every turn, relevant or not.
- **Skills** sit off to the side as a name and a one-line description until the model decides it needs them.
- **Agents** take the work away entirely. A separate context does the digging, and you only see what comes back.

Get the boundaries wrong and you'll notice in one of two ways. Either your system prompt is so large there's little room left for the actual problem, or the assistant ignores a convention you were sure it would pick up.

## 1. Instructions

Instructions are static and always on. They go into every request no matter what you're asking, whether they live in `CLAUDE.md`, `.github/copilot-instructions.md` or a system prompt.

```markdown
# CLAUDE.md
- Use tabs, not spaces
- Never commit directly to main
- All API responses must use the ApiResult<T> wrapper
```

Their strength is certainty. If a rule is in the instructions, it's in the prompt every time, and there's no chance the model decided it wasn't relevant.

The cost is that every token is paid for on every turn, including the many turns where it does nothing. A 3,000-token instructions file isn't a one-off cost. It takes 3,000 tokens from every exchange in a long session, and that adds up quickly against the code and history you actually need in context.

So instructions should hold only the rules that apply to every task in the repo: coding standards, hard safety constraints ("never force-push"), and things you'd be annoyed to see ignored even once. If a rule matters one time in ten, it doesn't belong here.

## 2. Skills

Skills flip that around. The model sees a short list of names and descriptions up front, and only loads a skill's full content when it looks relevant to the request.

```markdown
---
name: deploy-checklist
description: Use when deploying to production. Runs the pre-deploy verification steps
---

1. Run the full test suite
2. Check the changelog is updated
3. Confirm the feature flag is behind a gate
...
```

When a skill isn't being used, it costs you its one-line description and nothing more. The full content loads only on the turn it's needed, so you can build up dozens of specialised workflows without them eating into your always-on budget.

The catch is that nothing guarantees a skill fires. The model has to judge relevance from that short description, and a vague one means a useful skill never comes up, or the wrong one does. The name and description matter far more for skills than for instructions.

Skills suit things you reach for often but not constantly: a deployment checklist, a review rubric, a migration procedure that only applies to one repo. Anything conditional rather than universal.

## 3. Agents

Agents are about delegation. An agent can have its own instructions, so a frontend agent might already know where the app lives, its component conventions and its build tooling, the same way `CLAUDE.md` primes your main session. The difference is *where* that context lives. It sits in the agent's own window, not yours, and all you get back is a summary. Context still gets loaded; it just loads into someone else's window.

```
"Research how the auth middleware handles token refresh
across the codebase, then report back in under 200 words."
→ a fresh agent does the digging in its own context (the file
  reads, the grep results, the dead ends), and you only see
  the summary at the end
```

That keeps the mess out of your main thread. Dozens of file reads and dead-end searches stay in the sub-agent's context, and you only pay for the answer. It's what makes a long, complicated session last without hitting the context limit.

But an agent starts cold on *your conversation*. It doesn't know what you've already tried or ruled out unless you tell it, so a thin prompt gets a shallow, generic result. Agents also cost time and tokens to start, so sending one to answer something you could look up in ten seconds is usually slower and more expensive.

Use agents for open-ended digging that would otherwise flood your context, such as broad codebase searches and multi-file investigations, and for independent sub-tasks you can run in parallel. Don't use them for something you need answered before your very next step.

## The Comparison at a Glance

| | Instructions | Skills | Agents |
|---|---|---|---|
| **When loaded** | Every request | On demand, when judged relevant | Never into your context |
| **Context cost when unused** | Full cost, every turn | A one-line description | None |
| **Context cost when used** | Same as always | Full skill content, that turn only | Just the summary that comes back |
| **Reliability** | Guaranteed | Depends on the model judging relevance | Depends on how well you briefed it |
| **Best for** | Rules that apply to everything | Workflows you use sometimes | Exploration and parallel sub-tasks |
| **How it fails** | Bloated context crowds out real work | Silently never triggers | Slow and costly for trivial lookups; shallow if the prompt is thin |

## Claude vs. GitHub Copilot

The three-layer split holds for both tools, but the details differ.

**Instructions** work much the same in both. Claude Code reads `CLAUDE.md` at a global (`~/.claude/CLAUDE.md`) and a project level, both loaded automatically. Copilot uses `.github/copilot-instructions.md` in the repo, plus personal custom instructions in VS Code or GitHub settings. Different file names, same always-injected behaviour.

**Skills** started as a Claude feature, but Copilot now supports them too. Copilot loads skills from `.github/skills` in the repo or `~/.copilot/skills` for personal ones, and it also reads `.claude/skills`, so one set of skills can serve both tools. Support varies by surface and IDE version, so check that the Copilot client your team uses picks them up before relying on it. Copilot's older reusable prompt files (`.github/prompts/*.prompt.md`) are still there, but you invoke those yourself, slash-command style, rather than the model finding them.

**Agents** are where the tools differ most. Copilot's headline agent is the **cloud agent**: assign it a GitHub issue, it works in a cloud sandbox and eventually opens a pull request. That's a different shape from Claude's sub-agents, which run within a session, mostly for research and parallel digging, rather than owning an issue end to end. Copilot's in-editor agent mode is closer to Claude's main agentic loop, with one shared context throughout, than to Claude's sub-agent delegation.

## How I Use Them

- **Instructions** only get a rule if I'd be annoyed to see it ignored on *any* task in the repo. I keep the file short, because every line is a recurring cost.
- **Skills** get anything that's a real, repeated workflow but isn't needed every time. I spend the extra five minutes on the name and description, because that's all the model has to find it by.
- **Agents** get the open-ended questions that would otherwise fill my context with search noise, and work that can be split up and run at the same time. I don't use one for something a single file read would answer.

My own setup ended up small on purpose: a short `CLAUDE.md` with only hard rules, a growing set of skills for anything workflow-shaped, and agents for the "go and figure out how this works across the whole codebase" questions that used to use up half my context window. In another post I'll cover how I use agent orchestration to keep a long-running session going without hitting the context limit.
