---
layout: post
title:  "A React Code Review Checklist"
date:   2024-07-13 12:00:00 +1000
categories: [engineering, react]
tags: [react, code review, technical debt]
permalink: /blog/React-Code-Review-Checklist/
image:
  path: /assets/images/og/react-code-review-checklist.png
  width: 1200
  height: 630
---

I put this checklist together for my own use when reviewing React frontends. Some items are firm rules, such as the size limits and no `console.log`, and the rest are questions worth asking on every pull request. It sits alongside my [general code review checklist](/blog/The-Art-of-the-Code-Review/).

## 1. Component Structure

- Does each component have one clear job?
- Components over 200 lines should be split into smaller ones.
- JSX markup should be no more than 50 lines.

## 2. Props and State

- Are props used consistently, with no unused props passed down?
- Is state kept as local as possible, using `useState` or `useReducer`?
- Is anything re-rendering because state lives in the wrong place?

## 3. Performance

- Are expensive calculations wrapped in `useMemo`, and callbacks passed to children wrapped in `useCallback` where it helps?
- Is `React.memo` used where it actually prevents re-renders, rather than everywhere?
- Are long lists virtualised?

## 4. Style and Conventions

- No linter errors, and formatting matches the project.
- Naming conventions are followed for variables, files and translation keys.
- Every function has a comment explaining its purpose, inputs and outputs.
- No hard-coded values or magic numbers and strings. Use named constants.
- Related values are grouped in an enum or object.
- No `console.log` or `debugger` statements.

## 5. Error Handling

- Are errors caught and handled, not just logged?
- Are error boundaries in place around parts of the UI that can fail?
- Are error messages shown to users clear and helpful?

## 6. Testing

- Do components and functions have unit tests?
- Are the critical user flows covered by integration tests?
- Are external dependencies mocked properly?

## 7. Accessibility

- Is semantic HTML used, such as `button` for buttons rather than a clickable `div`?
- Do interactive elements have accessible names and the right ARIA attributes?
- Does keyboard navigation work, in a sensible tab order?

## 8. Security

- Is user input sanitised, and is `dangerouslySetInnerHTML` avoided or justified?
- Is sensitive data kept out of local storage and logs?

## 9. Dependencies

- Is every new dependency needed, maintained and free of known vulnerabilities?

## 10. Documentation

- Is complex logic commented?
- Is each shared component's API (its props) documented?

## 11. Hooks and React Rules

- Are hooks only called at the top level of components and custom hooks?
- Do list items have stable `key` props, not array indexes?
- Do `useEffect` hooks have correct dependency arrays and clean up after themselves?

## 12. Duplication

- Can repeated logic move into a custom hook or utility function?

## 13. Responsive Layout

- Does the UI work at phone, tablet and desktop widths?

## 14. Internationalisation

- Are all user-facing strings translatable rather than hard-coded?

## 15. Profiling

- For anything performance-sensitive, has it been checked with the React DevTools profiler?
