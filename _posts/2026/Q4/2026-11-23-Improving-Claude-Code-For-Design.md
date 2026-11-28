---
layout: post
title:  "Designing Without Figma: Making Claude Code a Better Designer"
date:   2026-11-23 12:00:00 +1000
categories: [ai, tooling, design]
tags: [claude, claude-code, design, ui, mcp, playwright, shadcn, developer-tools]
permalink: /blog/2026/Improving-Claude-Code-For-Design/
---

Ask Claude Code to "build a landing page" with nothing else to go on and you'll get something that works and looks like every other AI-generated landing page: a centred hero, a gradient, three feature cards, and a lot of raw Tailwind `div`s. It isn't wrong. It just has no taste, because nothing in its setup gave it any.

The usual fix is to design in Figma first and have the model translate the mockup. But designing directly in code is where Claude Code is actually strongest. You don't need it to translate mockups. You need two things: **good building blocks** so it isn't starting from a blank canvas, and **eyes** so it can see what it rendered and fix it.

<!--more-->

This post covers the non-Figma stack I'd set up for that, with the install commands, followed by a workflow for taking a new design from nothing to finished.

The stack has three layers:

- **Component registries** (MCP servers) give Claude polished primitives to pull in instead of writing them from scratch.
- **Visual canvas and reference skills** give it ways to explore options, critique its own work, and borrow good patterns.
- **A browser feedback loop** lets it look at the rendered output and correct itself.

---

## 1. Code-First Component MCP Servers (Skip the Blank-Canvas Boilerplate)

Left alone, Claude writes every component from first principles. That's how you get the generic look: it's averaging every button it has ever seen. Connect it to a production component registry and it pulls in components that are already polished, with consistent spacing, sensible states, and up-to-date props.

### 21st.dev MCP

[21st.dev](https://21st.dev/mcp) gives Claude searchable access to thousands of modern, animated React/Tailwind components: hero sections, pricing tables, feature grids, testimonials, even SVG logos. You describe what you want and Claude searches the registry and drops a real component into your repo, instead of inventing one.

Create an API key at [21st.dev/mcp](https://21st.dev/mcp), then generate the Claude Code config from your project directory:

```bash
npx @21st-dev/cli@latest init --client claude --write
```

Without `--write` the CLI just prints the config so you can paste it in yourself. Either way, put your key in place of the placeholder and restart Claude Code. Searching the registry and logos is free; pulling full component code and AI generation count against your plan's limits.

**Best for:** marketing pages and anything where "looks premium" matters more than strict consistency with an existing design system.

### Official shadcn/ui MCP

The [shadcn/ui MCP server](https://ui.shadcn.com/docs/mcp) lets Claude browse, search, and install official shadcn components and full blocks, such as dashboards, auth screens, and sidebars. The main win is accuracy. Claude reads the current registry instead of remembering props from an older version, so you don't end up debugging a `variant` that was renamed two releases ago.

Run this in your project directory:

```bash
npx shadcn@latest mcp init --client claude
```

**Best for:** application UI (dashboards, settings pages, forms) where you want a coherent, accessible component set you own and can theme.

---

## 2. Visual Canvas & Reference Skills (No Design Tool Required)

Components solve the building blocks. The next problem is taste: exploring options, judging which is better, and tightening the details. These tools give Claude a design vocabulary and a way to work visually.

### Built-in `/design` (Claude Design)

Type `/design` inside Claude Code, give it a brief, and it produces a canvas of editable UI artboards using the same editor as [Claude Design](https://claude.com/design). Instead of committing to the first layout Claude thinks of, you get several variations side by side, for example light vs. dark mode or three different landing-page concepts. You can tweak text and elements on the canvas, then tell Claude to implement the version you like in your project's stack. If you already have a design system in code, `/design-sync` pulls it into Claude Design so the artboards use your real components and styles.

At the time of writing `/design` is a research preview and needs a paid Claude plan (Pro, Max, Team or Enterprise).

This replaces the main thing Figma was doing for you: **comparing options before you commit**.

### Impeccable

[Impeccable](https://github.com/pbakaus/impeccable) gives Claude 23 targeted design commands, all run through `/impeccable <command>`. The ones I use most:

- `/impeccable critique`: a UX design review of hierarchy, clarity and layout, with concrete issues
- `/impeccable audit`: technical checks for accessibility, performance and responsive behaviour
- `/impeccable polish`: a final pass on typography, spacing, alignment and design-system consistency before shipping
- `/impeccable typeset`, `layout`, `colorize`, `bolder` / `quieter`: targeted fixes for one dimension of the design

There's also `/impeccable live`, a visual variant mode that lets you iterate on elements directly in the browser instead of describing pixel nudges in chat (run `/impeccable init` first to configure it).

Install it into your project from the project root:

```bash
npx impeccable skills install
```

Or install it as a Claude Code plugin:

```text
/plugin marketplace add pbakaus/impeccable
```

### `/remix`

`/remix` is a skill from Builder.io's [agent-native](https://github.com/BuilderIO/agent-native) repo. You point it at an effect on a live website you admire (a scroll animation, a hover treatment, an interactive hero) and it rebuilds that effect in your codebase. It writes a behaviour spec first, then implements it with **original code** rather than copying the source, restyles it to your brand, and exposes the tuning knobs as props or CSS custom properties. `/remix explain` describes how an effect works without building it.

It's focused on *effects and interactions*, not whole-page layout. For studying a reference site's type scale or grid, ask Claude to look at it directly (see the Playwright section below). ([Builder.io's write-up](https://www.builder.io/blog/claude-skills-for-designers) covers this and the next skill in more depth.)

### Emil Kowalski's Motion Skills

When your static layout looks clean but interactions feel stiff, this is the fix. Emil Kowalski's [skills pack](https://aiforui.dev/skills), based on his animations.dev course, teaches Claude proper easing and spring physics, micro-interactions, and purposeful animation timing. Without it you tend to get `transition: all 0.3s ease` on everything. With it, you get motion that explains what's happening: a menu that springs open from its trigger, a list item that settles into place, feedback that feels instant.

```bash
npx skills@latest add emilkowalski/skills
```

The pack has around 19 skills. The useful starting points are `emil-design-eng` (the core design-engineering guidance), `animate` (build an animation with the right curve, duration and properties), `review-animations` (a strict review of motion code), and `improve-animations` (audit a whole codebase's motion and plan fixes).

---

## 3. The "Eyes" Loop: Playwright MCP (Crucial Without Figma)

This is the piece that makes the rest work. Without a Figma mockup to compare against, the only source of truth is the rendered page, and by default Claude never sees it. It writes CSS, assumes it looks right, and moves on.

[Playwright MCP](https://github.com/microsoft/playwright-mcp) fixes that. Claude can launch your dev server, open the page, click through states (hover, open menus, error states, empty states), capture desktop and mobile screenshots, and then fix the visual problems it finds on its own.

```bash
claude mcp add playwright -- npx -y @playwright/mcp@latest
```

Once it's installed, you can give Claude a visual acceptance test:

> "Start the local dev server, take screenshots at 1440px and 390px using Playwright, inspect them for alignment or hierarchy issues, and fix anything that looks off."

That one prompt catches most of what used to need a designer's second look: overflowing text on mobile, misaligned columns, buttons that wrap, and low-contrast labels.

---

## The Quick "Zero-Figma" Loop

Once the stack is installed, the core loop is short:

1. **Scaffold fast:** pull base blocks from shadcn or 21st.dev. *"Use 21st to add a dark-mode SaaS pricing grid and hero section."*
2. **Refine taste and motion:** run `/impeccable polish` or `/design` to explore visual directions and tighten typography, contrast, and spacing.
3. **Self-audit visually:** have Claude screenshot the result at desktop and mobile widths with Playwright and fix what it sees.

That's enough for iterating on an existing page. Starting a **new** design from scratch needs a bit more structure.

---

## Workflow: Creating a New Design

The biggest mistake with a new design is letting Claude start building straight away. The first thing it builds becomes the design by default. Here's the order I'd follow instead.

### Step 1: Write a design brief before any code

Create a `DESIGN.md` in the repo root and reference it from `CLAUDE.md`. Keep it short. It's a rulebook, not a spec:

```markdown
# DESIGN.md

## Product & audience
B2B analytics dashboard for finance teams. Users are in it all day: favour density and clarity over flair.

## Personality
Calm, precise, trustworthy. Not playful. No gradients, no glassmorphism.

## Constraints
- Framework: Next.js + Tailwind + shadcn/ui
- Must support light and dark mode
- WCAG AA contrast minimum
- Breakpoints we test: 1440px, 1024px, 390px

## References
- linear.app (density, keyboard-first feel)
- stripe.com/docs (typography, information hierarchy)
```

This gives every later step something to be judged against. "Does this look good?" is a vague question. "Does this feel calm and dense enough for someone in it all day?" is one Claude can actually answer.

### Step 2: Study your references

Have Claude open the two or three sites in your references list with Playwright and **extract patterns, not pages**:

> "Open linear.app with Playwright. Summarise its type scale, spacing rhythm, and navigation structure into a short list of patterns. Don't generate any components yet."

Add the useful findings to `DESIGN.md`. If one of those sites has a specific effect you want, such as a scroll reveal or an animated hero, note it down for `/remix` later.

### Step 3: Explore directions with `/design`

Now generate options. Ask for three distinct directions for your single most important screen (usually the home page or main dashboard), all following the brief:

> "Using DESIGN.md, create three visually distinct directions for the main dashboard screen in /design. Vary density, colour use, and navigation placement."

Compare them side by side, pick one (or combine pieces of two), and pull it back into code. This step is the reason you don't need Figma: you're choosing between real options instead of accepting the first one.

### Step 4: Lock in design tokens

Before building more screens, turn the chosen direction into tokens: colours, type scale, spacing scale, radii, and shadows, defined as CSS variables or in your Tailwind theme. Ask Claude to record them in `DESIGN.md` too.

> "Extract the colours, type sizes, spacing, and radii from the chosen direction into CSS variables in globals.css and document them in DESIGN.md. Replace any hard-coded values with the tokens."

From here on, every screen draws from the same small set of values. This does more for consistency than any other single step.

### Step 5: Scaffold the remaining screens from the registries

With tokens in place, build the rest of the UI from shadcn or 21st.dev components instead of raw markup:

> "Using shadcn, build the settings page and the transactions table. Use only the tokens in DESIGN.md. No new colours or font sizes."

Because the components come from a registry and the styling comes from tokens, new screens match the first one without much effort.

### Step 6: Add motion deliberately

Use the motion skills for the interactions that matter: navigation, opening and closing panels, list changes, and feedback on actions. This is also when to `/remix` any effects you noted from your references. Ask for motion with a purpose:

> "Add motion only where it explains a state change: the sidebar collapse, dialog open/close, and new rows appearing in the table. Use spring physics and respect prefers-reduced-motion."

### Step 7: Run the visual QA loop

Now let Claude check its own work with Playwright, against the brief:

> "Start the dev server. For each page, take screenshots at 1440px, 1024px and 390px in both light and dark mode. Check them against DESIGN.md for alignment, hierarchy, contrast and overflow. List the issues, fix them, and re-screenshot to confirm."

Repeat until a pass comes back clean. Make sure to include states, not just the default view: empty tables, error messages, loading skeletons, and long text.

### Step 8: Critique, polish, and record what you learned

Finish with a design review pass:

```text
/impeccable critique
/impeccable polish
/impeccable audit
```

Fix what's worth fixing, then add any new rules that came out of the review to `DESIGN.md` (for example, "table rows are 40px, never taller"). The next screen you build starts from a stronger brief than this one did.

### Optional: a dedicated visual-critic agent

If you're doing this often, move step 7 into a sub-agent at `.claude/agents/visual-critic.md`. Its only job is to screenshot pages with Playwright and report issues against `DESIGN.md`. Because it runs in its own context, all those screenshots don't fill up your main session's context, and you get back a short list of problems to fix.

---

## Wrapping Up

Claude Code doesn't produce generic UI because it can't design. It produces generic UI because, by default, it has no components to start from, no taste to follow, and no way to see the result. Fix those three things and the output changes a lot:

- **Component MCPs** (21st.dev, shadcn) give it polished building blocks.
- **Design skills** (`/design`, Impeccable, `/remix`, motion skills) give it a design vocabulary and a way to compare options.
- **Playwright MCP** gives it eyes.

For anything new, write the brief first, explore before committing, lock in tokens, and let Claude check its own screenshots before you ever look at them.
