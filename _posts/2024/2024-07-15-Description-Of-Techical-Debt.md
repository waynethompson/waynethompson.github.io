---
layout: post
title:  "What Technical Debt Is, and How to Pay It Down"
date:   2024-07-15 17:55:00 +1000
categories: [engineering]
tags: [engineering, code review, technical debt]
permalink: /blog/Technical-Debt-the-hidden-cost/
image:
  path: /assets/images/og/description-of-techical-debt.png
  width: 1200
  height: 630
---

Technical debt is the extra work you create later by choosing a quicker or easier solution now. Like financial debt, it isn't always a mistake. Borrowing can be the right call, as long as you know you're doing it and plan to pay it back.

## Where It Comes From

- **Deliberate debt.** The team knowingly takes a shortcut to hit a deadline or test an idea quickly. This is often reasonable, provided someone records it and plans when to fix it.
- **Accidental debt.** It comes from inexperience, misunderstanding the problem, or requirements that changed after the code was written. Code that was fine for the original need becomes awkward for the new one.
- **Bit rot.** Code that nobody touches still decays. Dependencies go out of date, platforms change, and code that was well written five years ago becomes harder to work with.

## The Interest

The cost of debt shows up as interest you pay on every change:

- **Slower development.** Simple changes take longer because the code is tangled and hard to follow.
- **More bugs.** Fragile code breaks in places nobody expected.
- **Lower morale.** Developers get frustrated working in code they don't trust, and the best ones leave.

## Paying It Down

- **Refactor as you go.** Improve the structure of code you're already changing, without changing its behaviour. Small, regular refactoring is cheaper than a big clean-up later.
- **Rewrite when it's truly beyond repair.** Sometimes starting again is cheaper, but rewrites take longer than expected and lose hard-won fixes, so this should be the exception.
- **Prevent it.** Code review, automated tests and clear standards stop a lot of debt from being added in the first place.

## Deciding What to Fix

You'll never pay off all of it, and you shouldn't try. Prioritise debt in the code that changes most often or causes the most incidents. Debt in a module nobody touches costs almost nothing, so it can wait.

Keep a visible list of known debt, and reserve some capacity in each sprint or quarter for working through it. That way it's a planned cost rather than a surprise.

---

Next: [Seven Common Forms of Technical Debt](/blog/Technical-Debt-Real-World-Examples/)
