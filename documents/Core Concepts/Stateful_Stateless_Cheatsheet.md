Stateful vs Stateless Architecture

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

State = any data that persists across requests (sessions, carts, auth details). The choice between stateful and stateless affects scalability, performance, complexity, and cost.

| Stateful | Stateless |
| --- | --- |
| Server remembers client data across requests | Server treats every request as independent |
| Session stored on server (in-memory or Redis) | All needed data sent with every request |
| Example: Shopping cart, chat apps, online banking | Example: REST APIs, public APIs, microservices |

ARCHITECTURE OVERVIEW

STATEFUL ARCHITECTURE — DEEP DIVE

Pattern 1: Sticky Sessions fragile

→ Load balancer routes client A to Server A — always

→ Session data stored in Server A's memory only

→ Problem: Server A fails → session LOST, user forced to re-login

→ Problem: Cannot easily redistribute traffic — load imbalance

When to use Only for legacy apps you cannot refactor. Avoid for new systems.

Pattern 2: Centralized Session Store (Redis) robust

→ Session data stored in shared Redis, not on any individual server

→ Any server can handle any request — no sticky routing needed

→ Server fails → session survives in Redis, user unaffected

→ Trade-off: Network hop to Redis on every request + Redis must be HA

This is the right pattern Centralized session store keeps app servers stateless while preserving session continuity.

| Advantages of Stateful | Challenges of Stateful |
| --- | --- |
| Personalized experiences (user prefs, history) | Scalability — session data grows with users |
| Contextual continuity — resume where left off | Complexity — sync state across servers |
| Fewer round trips — server has context already | Failure points — server holding state crashes |

STATELESS ARCHITECTURE — DEEP DIVE

Pattern 1: Token-Based Auth (JWT) most common

→ Client logs in once → server issues signed JWT

→ Every request includes: Authorization: Bearer <token>

→ Server validates signature and reads payload — NO DB lookup needed

→ Token contains: userId, role, expiry time (self-contained)

Key benefit JWT validation is pure computation. Server needs no session store, no DB round-trip per request.

Pattern 2: Idempotent APIs

→ Stateless systems need idempotent operations — retries are safe

→ PUT /users/123 with same payload = same result every time

→ Prevents inconsistencies from network retries or client errors

→ GET, PUT, DELETE are naturally idempotent. Use idempotency keys for POST.

| Advantages of Stateless | Challenges of Stateless |
| --- | --- |
| Horizontal scaling — add servers freely | Less context — no native personalization |
| Simplicity — no session sync across servers | Client complexity — must store & send token |
| Resilience — server failure doesn't lose session | Larger payloads — all data sent each request |
| Lower memory footprint — no sessions per server | Token revocation — hard to invalidate JWT early |
| CDN-friendly — responses cacheable | Token size overhead on every HTTP request |

WHEN TO CHOOSE EACH APPROACH

| Choose STATEFUL when... | Choose STATELESS when... |
| --- | --- |
| Personalization is critical (user prefs, history) | High volume + horizontal scalability needed |
| Real-time interactions (chat, multiplayer gaming) | No client-specific data between requests |
| Multi-step workflows (banking, checkout process) | Fast distributed processing, no server dependency |
| Session must be retained for security/convenience | Reliability + failover is top priority |
| Example: Shopping cart, WhatsApp, Netflix watch progress | Example: Weather API, REST APIs, mobile apps |

HYBRID APPROACH — BEST OF BOTH WORLDS

Most modern production systems blend both. Stateless APIs for core functionality + stateful session stores for personalization. App servers remain stateless; state lives in Redis/DB.

| Layer | What it does | Real example |
| --- | --- | --- |
| Stateless API servers | Handle requests independently with JWT. Scale horizontally. | Netflix microservices (auth, billing, search) |
| Redis (stateful data) | Stores sessions, cache, user preferences. Shared across APIs. | Netflix watch history, recommendations |
| PostgreSQL (stateful data) | Persistent user data, orders. ACID transactions. | Amazon order history, payment records |
| CDN (stateless caching) | Caches stateless API responses. Serves static content. | Netflix video delivery, image CDN |

Netflix example Uses stateless streaming APIs for video delivery + stateful user sessions for watch history and recommendations. The backend is hybrid by design.

FULL COMPARISON AT A GLANCE

| Property | Stateful | Stateless |
| --- | --- | --- |
| Server memory | Stores session data per user | No user data stored on server |
| Scalability | Harder — sessions must follow the user | Easy — add servers freely, no sticky routing |
| Fault tolerance | Session lost if server fails (unless Redis) | Server failure transparent to user |
| Request payload | Smaller — server has context | Larger — all data sent every request |
| Auth mechanism | Server-side session + session ID cookie | JWT / OAuth token in Authorization header |
| CDN compatibility | Harder — responses are user-specific | Easy — responses can be cached by CDN |
| Personalization | Native — server knows user context | Requires external store (Redis, DB) |
| Horizontal scaling | Complex (sticky sessions or shared store) | Trivial — any server handles any request |
| Use cases | E-commerce, banking, chat, gaming | REST APIs, microservices, mobile apps |

QUICK RECALL — 6 RULES

01 Stateful = server remembers you. Stateless = server treats every request as brand new.

02 Sticky sessions are fragile — if the server dies, the session dies. Use centralized Redis store instead.

03 JWT = self-contained token. Server validates signature without any DB lookup. Pure computation.

04 Stateless = easy horizontal scaling. Any server handles any request. No routing constraints.

05 JWT cannot be easily revoked before expiry. Use short TTL (15 min) + refresh tokens for sensitive systems.

06 Production systems are usually hybrid: stateless APIs + stateful Redis/DB for sessions and personalization.

Amazon SDE II Interview Prep | System Design | Stateful vs Stateless Architecture

