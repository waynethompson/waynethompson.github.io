---
layout: post
title:  "Lazy Loading and Caching HTTP Requests in Angular with BehaviorSubject"
date:   2025-07-03 12:00:00 +1000
categories: [angular, frontend]
tags: [lazy loading, http, angular, performance]
permalink: /blog/2025/Lazy-Loading-HTTP-Requests-in-Angular/
image:
  path: /assets/images/og/lazy-loading-http-requests-in-angular.png
  width: 1200
  height: 630
---

Angular services often fetch data that doesn't change much, such as settings or lookup tables. You don't want to call the API when the app starts if nobody needs the data yet, and you don't want to call it again every time another component asks for it.

This post shows a small pattern for fetching data only when it's first needed, caching it, and reusing the same helper across several endpoints.

<!--more-->

## The Problem

You want to:

* Trigger an HTTP request only when data is needed.
* Cache the result to avoid unnecessary network calls.
* Share the same data across multiple subscribers.
* Support more than one endpoint without duplicating logic.

## The Approach

The pattern uses:

* `BehaviorSubject<T | null>` to hold the cached data.
* `switchMap()` and `tap()` to lazily fetch from HTTP.
* A generic helper method, so each endpoint needs only one line.

## The Service

This service exposes two endpoints, both going through the same helper:

```ts
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable, of } from 'rxjs';
import { finalize, shareReplay, switchMap, tap } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class MyDataService {

  private dataSubject = new BehaviorSubject<any | null>(null);
  private data2Subject = new BehaviorSubject<any | null>(null);

  // Requests currently in flight, keyed by URL
  private loading = new Map<string, Observable<unknown>>();

  constructor(private http: HttpClient) {}

  // Lazy-loads and caches /api/my-data
  getData(): Observable<any> {
    return this.lazyLoad(this.dataSubject, '/api/my-data');
  }

  // Lazy-loads and caches /api/another-data
  getData2(): Observable<any> {
    return this.lazyLoad(this.data2Subject, '/api/another-data');
  }

  // Generic lazy loading and caching method
  private lazyLoad<T>(subject: BehaviorSubject<T | null>, url: string): Observable<T> {
    return subject.pipe(
      switchMap((cached) => {
        if (cached !== null) {
          return of(cached); // Return cached value
        }

        // Reuse a request that's already in flight, so subscribers that arrive
        // before the first response share one HTTP call
        let request = this.loading.get(url) as Observable<T> | undefined;
        if (!request) {
          request = this.http.get<T>(url).pipe(
            tap(response => subject.next(response)), // Cache the response
            finalize(() => this.loading.delete(url)),
            shareReplay(1)
          );
          this.loading.set(url, request);
        }
        return request;
      })
    );
  }
}
```

The `loading` map is what makes the sharing work. Without it, two components that subscribe before the first response arrives both see an empty cache, and each sends its own request. `shareReplay(1)` lets every early subscriber share the one request, and `finalize` removes it from the map once it completes or fails, so a failed request can be retried.

## Using It in a Component

```ts
@Component({
  selector: 'app-my-component',
  template: `
    <div *ngIf="data$ | async as data; else loading">
      {{ data | json }}
    </div>
    <ng-template #loading>Loading...</ng-template>
  `
})
export class MyComponent {
  data$ = this.dataService.getData();

  constructor(private dataService: MyDataService) {}
}
```

For a second component:

```ts
export class AnotherComponent {
  data2$ = this.dataService.getData2();
}
```

## Why It Works

| Feature      | How it Works                                                |
| ------------ | ----------------------------------------------------------- |
| **Lazy**     | No HTTP call until `getData()` is first subscribed          |
| **Cached**   | `BehaviorSubject` holds the result for reuse                |
| **Shared**   | Early subscribers share the in-flight request, so there's one call |
| **Reactive** | Multiple components can subscribe and receive the same data |
| **Reusable** | `lazyLoad()` can be used for any number of endpoints        |

## Refreshing the Data

To force a fresh fetch:

```ts
refreshData(): void {
  this.http.get('/api/my-data').subscribe(data => this.dataSubject.next(data));
}
```

Or, make it generic:

```ts
private refresh<T>(subject: BehaviorSubject<T | null>, url: string): void {
  this.http.get<T>(url).subscribe(data => subject.next(data));
}
```

## When to Use It

It suits:

* Caching static or rarely changing data
* Settings, metadata, or lookup tables
* Reusing data across multiple components

Avoid it for:

* Real-time or frequently updated data
* Parameterized calls where each param has different data
* Streaming APIs (use `Subject` or `WebSocket` instead)
