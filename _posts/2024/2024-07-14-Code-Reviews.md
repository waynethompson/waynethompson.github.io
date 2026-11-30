---
layout: post
title:  "What to Look For in a Code Review"
date:   2024-07-14 17:55:00 +1000
categories: [engineering]
tags: [engineering, code review, collaboration]
permalink: /blog/The-Art-of-the-Code-Review/
image:
  path: /assets/images/og/code-reviews.png
  width: 1200
  height: 630
---

Code reviews catch bugs, but that's not their only job. They spread knowledge of the codebase across the team, keep the style consistent, and are one of the main ways developers learn from each other.

This is a general checklist. There are also stack-specific versions for [React](/blog/React-Code-Review-Checklist/) and [Angular](/blog/Angular-Frontend-Code-Review-Checklist/).

## Start With the Purpose

Before reading the code, understand what the change is for:

- Is the intent clear from the pull request title and description?
- Does it solve a real problem, and is this the simplest way to solve it?

If you can't answer those, ask the author before reviewing anything else.

## The Checklist

### Correctness

- Does the code do what it's meant to? What about edge cases and error paths?
- Is the logic easy to follow?
- Are there tests, and do they cover the cases that matter?

### Readability

- Does it follow the team's style and match the surrounding code?
- Do names make the purpose of variables, functions and classes clear?
- Are comments explaining *why* where the code can't, rather than repeating *what* it does?

### Design

- Is the code split into pieces with one clear job each?
- Could a change here cause unexpected problems somewhere else?
- Is related code kept together?

### Performance

- Is there anything obviously wasteful, such as repeated database calls in a loop?
- Will it still work under realistic load?

### Security

- Is user input validated, and are queries safe from SQL injection and cross-site scripting?
- Are passwords and personal data handled and stored properly?

## How You Give Feedback

The checklist covers the code. How you write the review matters just as much:

- **Comment on the code, not the person.** "This query runs once per item" lands better than "you've made this slow".
- **Ask questions.** "What happens if this list is empty?" starts a discussion and often teaches more than a direct instruction.
- **Separate must-fix from nice-to-have.** Mark small preferences as optional so the author knows what's blocking the merge.
- **Treat it as two-way learning.** Reviewers learn from the code they read, not just authors from the feedback.

A good review leaves the code better and the author more confident, and over time it's how a team builds a shared sense of quality. Rushed or skipped reviews are one of the main ways [technical debt](/blog/Technical-Debt-the-hidden-cost/) gets in.

---

Next: [What Technical Debt Is, and How to Pay It Down](/blog/Technical-Debt-the-hidden-cost/)
