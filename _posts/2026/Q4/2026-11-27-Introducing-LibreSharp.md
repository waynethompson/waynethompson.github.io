---
layout: post
title:  "Why I Built LibreSharp: Keeping .NET Open as Its Packages Go Commercial"
date:   2026-11-27 12:00:00 +1000
categories: [dotnet, open-source]
tags: [dotnet, open-source, licensing, nuget, automapper, mediatr, masstransit, fluentassertions, libresharp]
permalink: /blog/2026/Introducing-LibreSharp/
---

If you've built anything in .NET in the last ten years, you've probably used AutoMapper, MediatR, FluentAssertions, or MassTransit. They were so standard that people added them to new projects without a second thought. As of 2026, all four have moved to commercial licences.

I'm not writing this to complain about that. But it has left a lot of teams in an awkward spot, and there was nowhere to go to see the whole picture. So I built one: **[LibreSharp](https://libresharp.github.io/)**, a free list of .NET packages that went commercial, along with the free alternatives for each.

<!--more-->

---

## What Changed

This trend isn't new, but it has sped up. IdentityServer went commercial in 2020. ImageSharp and QuestPDF added revenue limits in 2023. Then 2025 and 2026 brought a wave: AutoMapper, MediatR, FluentAssertions, and MassTransit all moved to commercial licences, and projects like NPOI, Verify, WiX, and json-everything introduced maintenance fees.

The packages on the list have **billions of downloads** between them. These aren't niche libraries. They sit underneath a large share of the .NET code running in production today.

The changes aren't all the same, and the difference matters. LibreSharp groups them into a few categories:

- **Relicensed:** new versions are no longer open source. Older versions keep their original licence.
- **Free under a revenue limit:** new versions are free only for smaller organisations, for example those under $1M revenue.
- **Maintenance fee:** the source is still open source, but large organisations are asked to pay for the official packages.
- **Abandoned:** the project is no longer maintained (SpecFlow, which the community picked up as Reqnroll).
- **Trust issue:** the licence didn't change, but a maintainer decision drove users away (Moq).

A maintenance fee and a full relicense are very different situations, and treating them as the same thing is unfair to the maintainers who chose to stay open source.

## Why a List Was Needed

The problem isn't that these packages went commercial. It's **how teams find out**.

Most teams only notice when a routine `dotnet outdated` bump changes the licence, or when a security fix is only released in the paid version. By then the package is used throughout the codebase, there's no budget line for it, and someone has to make a decision quickly.

What you need at that moment is simple:

1. What changed, and when?
2. What was the last free version?
3. What are my free alternatives?

That information was spread across GitHub issues, blog posts, Reddit threads, and README changes. LibreSharp puts it in one table. For example:

| Package | What changed | Last free version | Free alternatives |
|---|---|---|---|
| AutoMapper | Now commercial | 14.0.0 (Jul 2025) | Mapperly, Mapster, manual mapping |
| MediatR | Now commercial | 12.5.0 (Jul 2025) | Mediator, Wolverine, Brighter |
| FluentAssertions | Now commercial | 7.2.2 (Jan 2025) | AwesomeAssertions, Shouldly |
| MassTransit | Now commercial | 8.x (Jan 2026) | Wolverine, Rebus, Brighter |
| IdentityServer4 | Now commercial | 4.1.2 (Oct 2020) | OpenIddict, Keycloak, ASP.NET Core Identity |
| SpecFlow | Abandoned | 3.9.74 (Dec 2024) | Reqnroll |

There are 22 packages on the list at the moment. (If you're weighing up MediatR specifically, I compared it with ServiceStack and Wolverine in an [earlier post](/blog/2026/Choosing-Your-DotNet-API-Strategy/).)

## The Principles Behind It

It would be easy to make a site like this angry. I deliberately didn't, and the site's principles say so:

- **Respect maintainers.** LibreSharp never criticises a maintainer for changing their licence, and it always credits the original authors. Maintaining open source is real work, often unpaid, and people are allowed to decide they need to get paid.
- **Be accurate and fair.** Every fact needs a source. Anything not yet confirmed is marked "Needs checking" rather than stated as fact.
- **Maintenance fees are different.** Those projects are still open source. If you can afford the fee, pay it.
- **Point to healthy alternatives first.** A well-maintained existing library is usually a better bet than a brand-new fork.
- **Support existing forks instead of competing with them.** Where the community has already forked something (AwesomeAssertions from FluentAssertions, Reqnroll from SpecFlow), LibreSharp points people to that fork rather than starting another.

The home page sums it up: *"We are not against maintainers getting paid. If a paid licence is right for your team, buy it. This list exists so everyone, including students, small teams and non-profits, knows their options."*

## Open Source Needs to Be Supported

This is the part I care about most.

Every package on that list started as someone giving their time away for free. Companies built businesses on top of that work, often worth far more than any licence fee, and very few of them gave anything back. Commercial licensing is what happens when maintainers burn out, or realise they're doing a full-time job for nothing. Relicensing is a symptom; lack of support is the cause.

If we want a .NET ecosystem that stays open, swapping one free library for another isn't enough. The alternatives on the LibreSharp list will face exactly the same pressure if everyone uses them and nobody supports them. Mapperly, Wolverine, Shouldly, and OpenIddict are maintained by people too.

So here's what I'd ask of every team, and especially every company, using .NET open source:

- **Pay the maintenance fees.** If a project chose to stay open source and asks larger organisations to pay, and you're one of them, pay it. That's the model we *want* to work.
- **Sponsor what you depend on.** Run `dotnet list package` on your main solution and pick the three packages you'd miss most. Most have GitHub Sponsors or Open Collective. Even a small monthly amount from every company using a library would change things for its maintainers.
- **Contribute back.** Fix the bug you hit instead of working around it. Write the docs page you wish existed. Answer the issue you already know the answer to.
- **Budget for it.** If your organisation has a budget for commercial tools, open source dependencies belong in it too.
- **Buy the licence if it's the right call.** If a commercial package is the best tool for your team, paying for it is a perfectly good outcome. LibreSharp exists so that you get to *choose*, not to talk you out of it.

## How You Can Help LibreSharp

LibreSharp is a non-profit community project, it isn't affiliated with any of the packages it lists, and it doesn't ask for donations. It does need contributions:

- **Fix or add an entry.** Each package is a single YAML file in [`data/packages`](https://github.com/LibreSharp/LibreSharp.github.io/tree/main/data/packages). Every page has an "Edit this page on GitHub" link, or you can open a pull request with a new `data/packages/<slug>.yml`. Every fact needs a source, the tone stays neutral, and alternatives must be free and open source or built into .NET.
- **Help confirm "Needs checking" entries.** Several entries are still waiting for someone to verify their status against a primary source.
- **Not sure?** [Open an issue](https://github.com/LibreSharp/LibreSharp.github.io/issues/new).
- **Reuse the data.** The list is published as JSON under CC BY 4.0, so you can build tooling on it, such as a CI check that flags dependencies that have gone commercial.

There's also a **[LibreSharp SaaS Starter](https://github.com/LibreSharp/saas-starter)**: a free `dotnet new` template for SaaS apps using WolverineFx, React, and PostgreSQL. It includes accounts, organisations, billing, and cheap Docker deployment, all without a single commercial licence. It's MIT licensed and open for contributions.

---

## Wrapping Up

The .NET ecosystem is going through a correction. A lot of the libraries we treated as free infrastructure were really a few people's spare time, and that was never going to last forever.

LibreSharp is there so no team gets caught out by a licence change and everyone knows their options. But the long-term fix isn't a list. It's a community that pays for, sponsors, and contributes to the open source it depends on. Check your dependencies, support the ones you rely on, and if you spot something missing from the list, [send a pull request](https://github.com/LibreSharp/LibreSharp.github.io).

*Licences change. Always check a package's own licence before relying on the list.*
