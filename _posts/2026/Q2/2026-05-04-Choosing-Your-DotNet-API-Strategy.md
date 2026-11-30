---
layout: post
title:  "Choosing Your .NET API Strategy in 2026: MediatR vs. ServiceStack vs. WolverineFX"
date:   2026-05-04 12:00:00 +1000
categories: [dotnet, architecture]
tags: [dotnet, cqrs, mediatr, servicestack, wolverinefx, architecture, webapi]
permalink: /blog/2026/Choosing-Your-DotNet-API-Strategy/
image:
  path: /assets/images/og/choosing-your-dotnet-api-strategy.png
  width: 1200
  height: 630
---
Building a .NET web API in 2026 involves more than choosing between controllers and Minimal APIs. You also have to decide how requests flow through to your business logic. Three approaches come up again and again: **MediatR with CQRS**, **ServiceStack**, and **WolverineFX**.

This post came out of research I was doing while starting a few new projects and evaluating .NET 10 and React templates. The more I dug in, the more I realised that how you handle requests shapes the codebase as much as any other early decision.

<!--more-->

## The Comparison at a Glance

| | CQRS + MediatR | ServiceStack | WolverineFX |
|---|---|---|---|
| **Approach** | Mediator pattern, Clean Architecture | Message-based services, all-in-one framework | Convention-based handlers plus durable messaging |
| **Boilerplate** | High: a request, handler and often a validator per operation | Low | Very low |
| **Async messaging** | Needs another library, such as MassTransit | Built-in service clients and MQ support | Built in, with inbox and outbox |
| **Performance** | Fine for most apps; some reflection and allocation per call | High | High: handler code is generated, not reflected |
| **Licence** | Commercial since July 2025 (12.5.0 was the last free version) | Commercial beyond the free tier | Open source (MIT) |

## CQRS + MediatR

MediatR implements the mediator pattern. An endpoint sends a request object and gets a response back without knowing which handler deals with it.

```csharp
// Command
public record CreateOrderCommand(string CustomerId, List<OrderItem> Items) 
    : IRequest<OrderResult>;

// Handler
public class CreateOrderHandler : IRequestHandler<CreateOrderCommand, OrderResult>
{
    public async Task<OrderResult> Handle(CreateOrderCommand request, CancellationToken ct)
    {
        // Business logic lives here, not in the controller
        return new OrderResult(Guid.NewGuid());
    }
}

// Minimal API endpoint
app.MapPost("/orders", async (CreateOrderCommand cmd, IMediator mediator) =>
    Results.Ok(await mediator.Send(cmd)));
```

Its strength is structure. Business logic stays out of controllers, and every operation has one handler you can find by name. That's why it became the default in Clean Architecture and Domain-Driven Design codebases, and why almost every .NET developer has used it.

The cost is ceremony. A real application ends up with a command or query class, a handler and usually a validator for every operation, and you'll still need something like MassTransit for anything asynchronous. The other change is the licence: MediatR [went commercial in July 2025](/blog/2026/Introducing-LibreSharp/), so new projects either pay or stay on 12.5.0, the last free version. MassTransit followed in January 2026.

It still makes sense where a large team already knows it, the codebase is built around it, and a licence fee is a non-issue.

## ServiceStack

ServiceStack is a whole framework rather than a library. A single request DTO defines the route, the input and the response type.

```csharp
// One class defines the request, response, and route
[Route("/orders", "POST")]
public class CreateOrder : IReturn<OrderResponse>
{
    public string CustomerId { get; set; }
    public List<OrderItem> Items { get; set; }
}

// The service handles it
public class OrderService : Service
{
    public OrderResponse Post(CreateOrder request)
    {
        // ServiceStack handles serialisation, validation, auth, and caching
        return new OrderResponse { Id = Guid.NewGuid() };
    }
}
```

You get authentication, validation, caching and auto-generated typed clients without assembling them yourself. The generated TypeScript and C# clients save a lot of glue code for full-stack teams, because the client always matches the API.

The trade-offs are the licence and the learning curve. It's a commercial product beyond the free tier, and it has its own way of doing things that differs from standard ASP.NET Core. Developers coming from MVC need time to adjust. It suits small to mid-sized teams that want one consistent framework from the API through to the client, and are happy to pay for it.

## WolverineFX

Wolverine, from the JasperFx family that also maintains Marten, works as both an in-process command bus and a message broker integration. Handlers are found by naming convention, with no interfaces to implement.

```csharp
// No interface needed - Wolverine finds handlers by convention
public static class CreateOrderHandler
{
    // Convention: method named "Handle" with a matching command type
    public static async Task<OrderResult> Handle(
        CreateOrder command, 
        IDocumentSession session)
    {
        var order = new Order(command.CustomerId, command.Items);
        session.Store(order);
        await session.SaveChangesAsync();
        return new OrderResult(order.Id);
    }
}

// Minimal API wired directly to Wolverine
app.MapPost("/orders", (CreateOrder cmd, IMessageBus bus) => bus.InvokeAsync(cmd));
```

Rather than resolving handlers through reflection on every call, Wolverine generates the code that wires each handler together, either at startup or ahead of time as part of the build. It also has durable messaging built in, with an inbox and outbox, so messages aren't lost if the process crashes. With MediatR that needs a second library.

The downside is a smaller community. There are fewer guides and Stack Overflow answers, and patterns are still settling. It fits best when you're building event-driven systems or need reliable background processing, and you're comfortable learning from the docs and the JasperFx Discord rather than from blog posts.

## What I Chose

For a large team already standardised on MediatR, staying put is reasonable, as long as the licence cost is accepted. ServiceStack is the strongest option if you want one framework to cover the API and its clients. Wolverine is the one to look at if you need messaging and background work, or if you're starting fresh and don't want a licence fee.

For my new projects, I chose **WolverineFX**. The generated handler code and built-in durable messaging won me over, especially as I build more event-driven systems. I still have a soft spot for MediatR and a lot of respect for ServiceStack, and old habits are hard to break. But it's good to see new tools in the .NET ecosystem challenging the defaults.
