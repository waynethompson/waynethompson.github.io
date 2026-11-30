---
layout: post
title:  "Choosing Your JavaScript Package Manager in 2026: npm vs. Yarn vs. pnpm vs. Bun vs. Lerna"
date:   2026-08-05 12:00:00 +1000
categories: [javascript, tooling]
tags: [javascript, typescript, npm, yarn, pnpm, bun, lerna, monorepo, nodejs]
permalink: /blog/2026/Choosing-Your-JavaScript-Package-Manager/
image:
  path: /assets/images/og/choosing-your-javascript-package-manager.png
  width: 1200
  height: 630
---
Every JavaScript or TypeScript project starts with the same small question: `npm install`, `yarn`, `pnpm install` or `bun install`? It seems trivial until you're six months into a monorepo with a huge `node_modules` folder, a CI pipeline that spends twelve minutes installing dependencies, and a junior developer asking why there are three different lockfiles in the repo.

I went through this again recently while setting up a new monorepo, and it was a good excuse to compare where each tool stands in 2026 instead of relying on opinions from a few years ago.

<!--more-->

One thing first: **Lerna isn't an alternative to the other four**. npm, Yarn, pnpm and Bun are package managers. They resolve, download and link your dependencies. Lerna is a monorepo tool for versioning, publishing and running tasks across packages, and it sits on top of one of the package managers rather than replacing it. I've included it because "should we use Lerna?" tends to come up in the same conversation, but it answers a different question.

## 1. npm

npm ships with Node.js, and it has improved a lot since the days of slow, unpredictable installs. Modern npm (v10 and later) has a reliable lockfile, built-in workspaces, and is fast enough for most projects.

```bash
npm install
npm install lodash --save
npm install --workspace=packages/api express
```

Its biggest advantage is that it's already there. Every machine with Node has it, it has the largest community, and every CI template and tutorial assumes it. `package-lock.json` is understood by every tool in the ecosystem.

The weakness is its flat, hoisted `node_modules` layout, which allows "phantom dependencies": your code can import a package you never declared, just because another dependency pulled it in. Installs are also slower and use more disk than pnpm or Bun on larger projects.

npm is the right choice for small to mid-sized projects, teams that want the least friction, and environments where you can't be sure a second tool will be installed on every machine and CI runner.

## 2. Yarn

Yarn was created to fix npm's early reliability problems, and Yarn Classic (v1) is still what most people picture. But the project has moved on. Yarn Berry (v2 and later) is a different tool, built around Plug'n'Play (PnP), which skips `node_modules` entirely and resolves packages straight from a cache.

```bash
yarn add lodash
yarn workspaces foreach run build
```

With PnP there's no `node_modules` tree to write to disk, so installs and cold starts can be very fast. Yarn also pioneered workspaces, and "zero-installs", where you commit the cache to the repo, gives fully reproducible CI without downloading anything.

The move from Classic to Berry split the community, though. A lot of tooling and older tutorials still assume Yarn 1, which is no longer maintained. PnP also doesn't work with every package that does unusual things with the filesystem, so some teams run Berry with the `node-modules` linker anyway, which gives up most of the benefit.

Yarn makes sense if your team is already invested in it, or you specifically want PnP and zero-installs and are prepared to deal with the occasional compatibility issue.

## 3. pnpm

pnpm has become the most common recommendation for new projects. It keeps one content-addressable store on disk and links packages into `node_modules` with hard links and symlinks instead of copying files.

```bash
pnpm install
pnpm add lodash --filter api
pnpm -r run build
```

Each version of a dependency is stored once on disk, however many projects use it, which saves a lot of space. Installs are fast. Most importantly, its `node_modules` layout is strict, so phantom dependencies fail straight away instead of working by accident. Its workspace support (`pnpm-workspace.yaml` and `--filter`) is widely regarded as the best of the four, which is why Vue, Vite and Prisma use it.

That strictness has a cost when migrating an existing project. Packages that relied on npm or Yarn's looser hoisting can break, usually with a confusing "module not found" error the first time you switch. And unlike npm, it's a separate install on top of Node.

pnpm suits almost any new project, and especially monorepos. If you don't have a specific reason to choose something else, it's the safest default in 2026.

## 4. Bun

Bun is more than a package manager. It's a JavaScript runtime, bundler and test runner as well, written in Zig. Its package manager is a near drop-in replacement for npm that reads `package.json`. Since Bun 1.2 it writes a text lockfile, `bun.lock`, instead of the older binary `bun.lockb`.

```bash
bun install
bun add lodash
bun run build
```

Installs are much faster than the other three, often by an order of magnitude on a warm cache, because resolution and linking happen in native code rather than in Node. If you also adopt the Bun runtime, you get native TypeScript execution, a test runner and a bundler, which removes several tools from your stack.

The Bun runtime is still catching up on Node.js API and native addon compatibility, so complex backend projects can hit edge cases in production. You can use `bun install` purely as a package manager and keep running Node in production, which avoids most of that risk, but then you lose much of the reason to adopt it.

Bun is a good fit for greenfield projects, CLIs, scripts and frontend tooling where install and iteration speed matter most. It's becoming viable for Node backends too, but check compatibility first if you depend on native modules.

## 5. Lerna

Lerna predates modern workspaces. It was built to manage versioning and publishing for multi-package repos, and Babel and Jest both used it. It nearly died when npm and Yarn workspaces made its original purpose redundant, but the Nx team took it over in 2022. It now leaves dependency installation to npm, Yarn or pnpm, and focuses on versioning, changelogs, publishing and, with Nx, cached and parallel task running.

```bash
npx lerna version --conventional-commits
npx lerna publish
npx lerna run build --parallel
```

For coordinated versioning and publishing across many packages, it's still the best tool: independent or fixed versions, generated changelogs, and publishing packages in the right order. With Nx enabled, `lerna run build` only rebuilds what changed.

But it solves a problem most application monorepos don't have. If you're building one deployable app split across `apps/` and `libs/`, rather than publishing a set of npm packages, plain workspaces with Nx or Turborepo give you the task running without the extra layer. Lerna is for monorepos that publish independently versioned packages, such as component libraries, SDKs and internal tool suites.

## The Comparison at a Glance

| | npm | Yarn (Berry) | pnpm | Bun | Lerna |
|---|---|---|---|---|---|
| **Category** | Package manager | Package manager | Package manager | Runtime and package manager | Monorepo orchestrator |
| **Install speed** | Moderate | Fast (PnP) | Fast | Very fast | N/A (uses a package manager) |
| **Disk efficiency** | Low (duplicated) | Moderate | Very high (shared store) | Moderate | N/A |
| **Prevents phantom deps** | No | Yes (PnP) | Yes (strict by default) | Partly | N/A |
| **Workspaces** | Basic | Good | Excellent | Improving | Excellent for versioning and publishing |
| **Compatibility** | Highest | High (PnP has edge cases) | High (strictness can expose bugs) | Improving, some Node API gaps | Depends on the package manager |
| **Ships with** | Node.js | Separate install | Separate install | Bun | Separate install |
| **Known for** | Being everywhere | Plug'n'Play | Speed, strictness, disk savings | All-in-one speed | Multi-package publishing |

## By Project Type

- **Angular:** The Angular CLI defaults to npm and is tested most heavily against it, but pnpm works well and is common in larger Angular monorepos, especially Nx-based ones. Avoid Yarn PnP with Angular unless you've checked your Angular version and plugins work with it, because some code generation still expects a real `node_modules` tree.
- **React (Vite, Next.js):** The tooling doesn't mind which package manager you use. pnpm is a good default for a single app, and Bun is worth trying for faster local development if nothing depends on native bindings.
- **Express or another Node backend:** npm is the safest choice if you deploy to a locked-down environment where you can't be sure pnpm or Bun are available. If you control the pipeline, pnpm gives faster installs and cleaner dependencies. Bun makes sense if you're comfortable running it in production, not just for installs.
- **A monorepo that publishes packages** (component library, SDK, internal npm packages): use pnpm or Yarn workspaces for dependencies, with Lerna on top for versioning and publishing. This is what Lerna is for.
- **A monorepo with one deployable app** (frontend, backend and shared libraries, nothing published): use pnpm workspaces with Nx or Turborepo for task running and caching, and skip Lerna.

## What I'd Pick

Start with pnpm for new projects. Its strict dependency resolution catches real bugs before they ship, and its workspace support is the strongest for monorepos. Stay on npm where compatibility with constrained environments matters more than speed, or for small projects and teams that have never used anything else. Choose Yarn Berry only if you want Plug'n'Play and zero-installs and have checked your dependencies work with them. Use Bun when install and iteration speed come first and you're not relying on Node-specific native modules. Add Lerna only when you publish several independently versioned packages.

For my own projects, I've settled on **pnpm workspaces**, with **Nx** for task orchestration rather than Lerna, since I'm building applications rather than publishing packages. I keep an eye on Bun for greenfield, speed-sensitive work, but in a shared Angular and Express monorepo, pnpm's strictness has already saved me from a few "works on my machine" phantom dependency bugs that npm would have let through.
