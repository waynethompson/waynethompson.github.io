---
layout: post
title:  "A Completely Free .NET SaaS Template: Introducing the LibreSharp SaaS Starter"
date:   2026-11-30 12:00:00 +1000
categories: [dotnet, open-source]
tags: [dotnet, open-source, saas, wolverinefx, marten, react, postgresql, stripe, dotnet-new, libresharp]
permalink: /blog/2026/LibreSharp-SaaS-Starter/
---

Every SaaS app starts with the same few months of work that has nothing to do with the product: sign-up and login, email confirmation, password resets, organisations and invitations, roles, plans and trials, Stripe webhooks, an admin back office, background jobs, and a deployment that doesn't cost a fortune. None of it is what your customers pay for, and all of it has to be there on day one.

In the .NET world, the usual way to skip that work has been a starter kit. The problem is that most of the good ones are paid, and even the free ones are often built on libraries that have since [gone commercial](/blog/2026/Introducing-LibreSharp/). So I built one that isn't: the **[LibreSharp SaaS Starter](https://github.com/LibreSharp/saas-starter)**, a `dotnet new` template for SaaS apps with no commercial licences anywhere in the stack.

<!--more-->

---

## Why .NET Needs This

Other ecosystems have plenty of free, opinionated SaaS starters. .NET has fewer, and the gap has got worse over the last couple of years for two reasons.

**Paid starter kits fill the space.** There are good commercial .NET SaaS boilerplates, and if one suits you, buying it is a perfectly reasonable choice. But a student, a solo founder testing an idea, or a non-profit shouldn't need a licence before writing their first line of product code.

**The "default" .NET stack went commercial.** The architecture most .NET templates and tutorials taught for years was MediatR for in-process messaging, MassTransit for the message bus and outbox, AutoMapper for mapping, and FluentAssertions in the tests. All four now have commercial licences. A template built on that stack can't really call itself free, even if its own code is MIT licensed, because the moment you go past a revenue limit or need a security patch, you're paying for dependencies you never chose.

What was missing was a template that is:

- **Comprehensive:** it covers the real SaaS plumbing, not just a login page and a to-do list.
- **Completely free:** MIT licensed, and every dependency is free and open source too.
- **Production-minded:** security, observability, tests, and a cheap deployment path are built in rather than left as an exercise.

## What's in the Stack

The starter is a single deployable ASP.NET Core host with a React frontend. In the README's own words, it *"does the jobs often given to MediatR (in-process messaging) and MassTransit (message bus and transactional outbox) with Wolverine, on a stack of free, open-source libraries."*

**Backend**
- **.NET 11**, with [WolverineFx](https://wolverinefx.net/) HTTP endpoints organised as vertical slices
- Wolverine for messaging as well: durable local queues, a transactional outbox, and scheduled messages
- **PostgreSQL** through either **Marten** (the default, with event sourcing) or **EF Core**, chosen when you create the project
- FluentValidation, SignalR via Wolverine, and a Scalar API reference in development

**Frontend**
- **React + Vite + TypeScript**, with **Tailwind CSS** and **shadcn/ui**
- React Router in framework mode, with public pages such as pricing pre-rendered
- TanStack Query, plus a typed API client generated from the backend's OpenAPI spec (`npm run gen:api`)

**Everything else**
- **Auth:** ASP.NET Core Identity with short-lived JWTs, rotating refresh tokens with reuse detection, Google and GitHub sign-in, and passkeys
- **Billing:** Stripe via Stripe.net, behind an `IPaymentProvider` interface
- **Email:** MailKit, sent through the outbox, with Mailpit for local development
- **Observability:** OpenTelemetry traces, metrics, and logs, health checks, and an optional Aspire dashboard
- **Testing:** xUnit, Alba, and Testcontainers against real Postgres for the backend; Vitest, React Testing Library, and MSW for the client; Playwright for end-to-end tests
- **Production:** container publishing, plus docker-compose with PostgreSQL and Caddy for automatic HTTPS

The roadmap explicitly keeps out *"paid tooling and commercial UI kits"*.

## What You Get Out of the Box

This is the part that makes it a SaaS template rather than a web app template.

**Accounts.** Email confirmation, password reset, confirmed email changes, account settings, lockout, notifications (in-app via SignalR and by email, with one-click unsubscribe), account deletion, and a "Download your data" export.

**Organisations.** Every account gets its own organisation. Users can create more, invite people by email, and switch between them in the header. Roles are Owner, Admin, and Member, and there's always at least one owner. Tenancy is handled by Wolverine's conjoined tenancy with Marten or a global query filter with EF Core.

**Billing.** A plan catalogue in code with versioned prices per currency, so existing customers keep their price when you change it. There's a public pricing page, a reverse trial (14 days on the top plan, then the free plan), plan limits enforced in the API with a warning at 80%, Stripe Checkout and the customer portal, and signed webhooks processed from a durable queue. Downgrades never delete data.

**Back office.** An `/admin` area with users, roles, sessions, and an audit log, a dead-letter queue you can replay from, a customer dashboard (MRR, trials ending, failed payments), per-organisation management, and feature flags.

**Integrations.** Per-organisation API keys (hashed, scoped, rate limited, rotatable), outgoing signed webhooks with retries and logs, incoming Standard Webhooks, encrypted per-organisation secrets, and an MCP endpoint so AI agents can work with your app.

**Security.** A strict Content Security Policy, security headers, HSTS, rate limiting on auth endpoints, and startup checks that refuse to run in production with a weak signing key.

And because it's a template rather than a framework, all of this is just code in your repo, which you can change or delete.

## Getting Started

You need the .NET 11 SDK, Node.js 22.22 or later, and Docker. Install the template from NuGet:

```bash
dotnet new install LibreSharp.Templates.SaasStarter
```

Create a project and start the database and local mail server:

```bash
dotnet new saas-starter -n MyApp
cd MyApp
docker compose up -d          # starts Postgres and Mailpit
cd src/Client && npm install
cd ../MyApp && dotnet run
```

Then, in a second terminal, start the frontend:

```bash
cd MyApp/src/Client
npm run dev                    # http://localhost:5173, proxies /api/* to the API
```

In development you can sign in with `demo@example.com` / `Demo123!`.

The template has three options, so you only generate what you need:

| Option | Values | Default |
|---|---|---|
| `--Persistence` | `marten`, `efcore` | `marten` |
| `--Auth` | `none`, `identity`, `saas` | `saas` |
| `--IncludeTests` | `true`, `false` | `true` |

For example, a simpler app with EF Core and accounts but no organisations or billing:

```bash
dotnet new saas-starter -n MyApp --Persistence efcore --Auth identity
```

CI generates and tests all 12 option combinations on every push, including integration tests against Postgres, a container build, Playwright end-to-end tests, and a production publish-and-start check. Each generated app also gets its own `docs/` folder covering only the options you picked, along with `CLAUDE.md` and `AGENTS.md` files so AI coding assistants understand the project from the start.

## Where It's Up To

It's early. Version 0.5.0 is the latest release, and it's a community template, not an official WolverineFx/JasperFx package. The README is upfront about the current limitations:

- Tokens are signed with an HS256 shared secret; RS256/JWKS isn't included yet.
- Tokens are kept in memory, so reloading the page signs you out.
- There's no TOTP two-factor authentication yet (passkeys are supported).
- The app runs as a single instance; scaling out needs a SignalR backplane and shared rate limits.

The roadmap for v0.6 includes file uploads to S3-compatible storage, an `--aspire` option, and an option to keep tokens in session storage, with translations and extension points to follow. One open question is which cheap host the deployment guide should target first: a VPS with Docker Compose and Caddy, or a platform like Fly.io or Railway.

## Free Isn't the Same as Unsupported

As I wrote in the [LibreSharp post](/blog/2026/Introducing-LibreSharp/), the long-term fix for .NET's licensing churn isn't another list or another template. It's a community that supports the open source it depends on.

This template stands on the work of a lot of people: the Wolverine and Marten maintainers at JasperFx, the shadcn/ui and React Router teams, and the authors of Alba, Testcontainers, MailKit, and every other library in the stack. If the starter saves you a few months, consider passing some of that value on to them by sponsoring them, contributing, or paying for commercial support where they offer it.

And if you want to help the starter itself:

- **Try it and open issues.** Suggestions are welcome as [GitHub issues](https://github.com/LibreSharp/saas-starter/issues), especially from anyone who has shipped a real SaaS app on .NET.
- **Send pull requests.** `docs/CONTRIBUTING.md` covers the repo layout, how conditional template code works, and how to test a change across the option combinations.
- **Star the repo.** It helps other .NET developers find a free option before they reach for a paid one.

---

## Wrapping Up

Building a SaaS product is hard enough without first rebuilding auth, organisations, billing, and an admin panel, or paying for the privilege of skipping it. The LibreSharp SaaS Starter gives .NET developers a comprehensive, MIT-licensed starting point on a stack where every dependency is free and open source.

```bash
dotnet new install LibreSharp.Templates.SaasStarter
dotnet new saas-starter -n MyApp
```

Go build the part your customers actually pay for.
