---
layout: post
title:  "Seven Common Forms of Technical Debt"
date:   2024-07-16 12:00:00 +1000
categories: [engineering]
tags: [engineering, code review, technical debt]
permalink: /blog/Technical-Debt-Real-World-Examples/
image:
  path: /assets/images/og/technical-debt-real-world-examples.png
  width: 1200
  height: 630
---

[Technical debt](/blog/Technical-Debt-the-hidden-cost/) is easy to describe in the abstract. It's more useful to recognise it in a codebase. These are some of the most common forms, with what causes them and what they cost.

## 1. The Legacy System

A system that has been in use for years, growing through patches and quick fixes. Nobody fully understands it any more.

**What it costs:** every new feature takes longer than it should, and bugs keep coming back. Eventually the business starts working around the system instead of improving it.

## 2. Tangled Code

Code written under deadline pressure, where everything depends on everything else and modules don't have a clear job.

**What it costs:** changing one thing breaks something unrelated. Debugging takes longer, and developers become nervous about touching it.

## 3. Unmaintained Dependencies

The project relies on a library or framework that's no longer maintained, or is several major versions behind.

**What it costs:** security fixes stop arriving, and upgrading other parts of the stack becomes harder because of compatibility problems. The longer it waits, the bigger the eventual upgrade.

## 4. Missing Documentation

How the system works, and why it was built that way, lives only in a few people's heads.

**What it costs:** new developers take weeks to become productive, and the team is at risk if those few people leave.

## 5. Missing or Outdated Tests

There are too few tests, or the tests that exist no longer reflect how the code is meant to behave.

**What it costs:** nobody can change the code with confidence, so people avoid changing it. Improvements stop and bugs reach production.

## 6. Hard-coded Values

Configuration such as URLs, limits and feature switches is written directly into the code.

**What it costs:** a simple change to an environment or setting needs a code change and a release, with all the risk that brings.

## 7. Copy-and-Paste Code

The same logic is duplicated in several places because copying it was quicker than sharing it.

**What it costs:** a bug has to be fixed everywhere it was copied. Some copies get missed, and the behaviour slowly drifts apart.

## Spotting It Early

Most of these start small. A single copied function or one hard-coded URL does little harm. The cost comes from letting them build up unnoticed. Code review is the cheapest place to catch them, and a short list of known debt, reviewed every few weeks, keeps the rest visible.

Some debt is a sensible trade-off. The goal isn't to have none, but to know what you've taken on and decide when to pay it back.
