# Unbound Books

## Architecture

Ports and adapters. Think from the client's point of view: the core holds only what a client can ask for. How we provide it (storage, third parties, loading data) is an adapter's business.

The core has a domain, use cases and ports. Everything technical is an adapter.

## Dependency rules

- Dependencies point inwards. The core never depends on adapters, frameworks, storage or formats.
- The domain depends on nothing else in the project.
- Use cases depend only on the domain and ports.
- Adapters don't depend on each other. Only the application's entry point knows the concrete classes.
- Use cases receive their ports and never create them.
- Adapters deal with the application (use cases and ports). They see only the domain types it offers there, and nothing depends on how it is arranged inside.

## Responsibilities

- Business rules live in the domain. Use cases only orchestrate.
- One use case does one thing. Use cases don't call each other, shared rules move into the domain.
- Ports are described in domain words and expose only what a client needs.
- Technical models stay inside their adapter and get translated to domain types.
- Don't invent rules or layers to make the core look bigger.

## Code

- Comments are rare and say why, never what. If code needs a comment to be understood, make the code clearer instead. A comment never refers to the task, the conversation or what comes later, so no "for now" or "until".

## Naming

- Use cases are a verb and a noun, with no suffix, and are run with `execute()`.
- Ports are named after their role.
- Implementations are named after the technology, then the role.

## Testing

- Use cases are tested with in-memory implementations of their ports. No mocking library.
- Adapters that store data are tested against a real database, never a mock.
- Driving adapters, such as the API, are tested with in-memory implementations behind the core.
- An in-memory implementation and the real one pass the same basic tests.
- Check results, not which methods were called.
- Keep end-to-end tests few.
- Use test containers only if we come to depend on a server.
