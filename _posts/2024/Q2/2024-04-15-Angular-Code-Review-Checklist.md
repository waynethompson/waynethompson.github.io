---
layout: post
title:  "An Angular Code Review Checklist"
date:   2024-04-15 12:00:00 +1000
categories: [angular]
tags: [angular, code review, technical debt]
permalink: /blog/Angular-Frontend-Code-Review-Checklist/
image:
  path: /assets/images/og/angular-code-review-checklist.png
  width: 1200
  height: 630
---

This checklist is for reviewing Angular code. It's a list of questions rather than rules, and not every item applies to every pull request. For the general, framework-independent points, see my [code review checklist](/blog/The-Art-of-the-Code-Review/).

## 1. Components

- Does each component have a single responsibility?
- Is there a clear split between container components, which fetch data, and presentational ones, which only display it?
- Are components kept small?

## 2. Templates

- Are templates easy to read?
- Are `@if` and `@for` blocks, or `*ngIf` and `*ngFor` in older code, used appropriately?
- Is there logic in the template that belongs in the component class?

## 3. Data Binding

- Are property binding `[]` and event binding `()` used correctly?
- Is two-way binding `[(ngModel)]` used sparingly?

## 4. Dependency Injection

- Are services injected rather than created manually?
- Are providers declared at the right level: component, route or root?

## 5. Structure

- Are standalone components, or feature modules in older code, used to group related functionality?
- Are large features lazy loaded to keep the initial bundle small?

## 6. Routing

- Is the route configuration easy to follow?
- Are guards such as `canActivate` and `canDeactivate` used where needed?
- Are resolvers and route data used sensibly?

## 7. Forms

- Is the project consistent about reactive versus template-driven forms?
- Do validations work, and are validation errors clear to the user?

## 8. State Management

- If the app uses NgRx, NGXS or signals-based state, is it used consistently?
- Are actions, reducers and effects small and well named?

## 9. RxJS

- Are subscriptions cleaned up, or avoided by using the `async` pipe?
- Are operators used appropriately, for example `switchMap` for requests that should cancel the previous one?

## 10. Performance

- Is `OnPush` change detection used where possible?
- Are expensive calculations moved into pure pipes or computed signals?
- Do long lists use `track` (or `trackBy` with `*ngFor`)?

## 11. Error Handling

- Are HTTP errors handled, not just logged?
- Is there a global error handler?
- Are error messages shown to users clear and helpful?

## 12. Testing

- Do components, services and pipes have unit tests?
- Are critical user flows covered by integration or end-to-end tests?
- Is `TestBed` set up correctly, without unnecessary imports?

## 13. Styling

- Is the styling approach consistent across the project?
- Are component styles scoped, without leaking into other components?

## 14. Internationalisation

- Are all user-facing strings translatable, using Angular i18n or the project's chosen library?

## 15. Accessibility

- Is semantic HTML used, with ARIA attributes only where needed?
- Can the feature be used with a keyboard alone, with sensible focus handling?

## 16. Style and Formatting

- Does the code follow the Angular style guide and the project's formatter, such as Prettier?
- Are names clear and consistent?

## 17. Documentation

- Is complex logic commented?
- Are the public APIs of shared services and components documented?

## 18. Build Configuration

- Are environment-specific settings kept in configuration rather than code?

## 19. Security

- Is user input kept away from `bypassSecurityTrust...` methods unless there's a good reason?
- Is sensitive data kept out of local storage and logs?

## 20. Dependencies

- Is every new dependency needed, maintained and up to date?
