Communication Patterns

Amazon SDE II — System Design Cheat Sheet [System Design]

COMMUNICATION PATTERNS OVERVIEW

| Pattern | Direction | Connection type | Best for |
| --- | --- | --- | --- |
| Long Polling | Client → Server (pulls) | HTTP request held open | Notifications (legacy) |
| WebSockets | Bidirectional | Persistent TCP | Chat, live collab, gaming |
| SSE | Server → Client (push) | HTTP stream (one-way) | Live feeds, stock prices |
| Webhooks | Server → Server (push) | HTTP POST on event | Payment events, CI/CD |
| WebRTC | Peer-to-Peer | UDP (direct, no server) | Video calls, P2P transfer |
| Message Queue | Async (producer/consumer) | Broker-mediated | Order processing, email |
| Pub/Sub | Async (1 → N broadcast) | Topic-based broker | Event fan-out, analytics |
| CDC | DB → stream (async) | Binlog/WAL capture | DB sync, cache invalidation |

REAL-TIME COMMUNICATION PATTERNS

|  | Long Polling | WebSockets | Server-Sent Events |
| --- | --- | --- | --- |
| Protocol | HTTP (hold open) | WS (TCP upgrade) | HTTP (text/event-stream) |
| Direction | Client pulls | Full-duplex (both ways) | Server pushes only |
| Connection | New req each time | One persistent connection | One long-lived HTTP stream |
| Overhead | High (many reconnects) | Low (persistent) | Low (one connection) |
| Browser support | All browsers | All modern browsers | All modern (no IE) |
| Latency | Medium (reconnect delay) | Very low | Low |
| Use cases | Notifications (legacy apps) | Chat, gaming, collab | Live feeds, dashboards |
| Tools/libs | Native XHR/fetch | Socket.io, native WS API | EventSource API |

Rule of thumb WebSockets for bidirectional (chat, gaming). SSE for server-to-client only (live feeds). Both beat Long Polling for new systems.

WEBHOOKS & WEBRTC

|  | Webhooks | WebRTC |
| --- | --- | --- |
| What it is | HTTP POST sent by server when an event occurs | P2P connection for media/data streams between browsers |
| Direction | Server → Your server (push on event) | Peer → Peer (direct, no relay) |
| Setup | Register callback URL. 3rd party calls it on events. | Signaling server for handshake, then direct UDP stream |
| Pros | No polling. Event-driven. Simple HTTP. | Ultra-low latency. No media relay server needed. |
| Cons | Must handle retries + idempotency. Validate signature. | Complex ICE/STUN/TURN. NAT traversal tricky. |
| Use cases | Stripe payments, GitHub push, Slack events | Zoom/Meet video calls, P2P file transfer, voice chat |

SYNCHRONOUS VS ASYNCHRONOUS COMMUNICATION

|  | Synchronous | Asynchronous |
| --- | --- | --- |
| Caller blocks? | YES — waits for full response | NO — returns immediately after enqueue |
| Coupling | Tight — both services must be up | Loose — producer/consumer independent |
| Failure impact | Downstream failure = caller fails | Queue buffers messages, consumer retries later |
| Latency | Bounded by slowest service in chain | Near-instant for producer. Consumer processes later. |
| Use cases | User-facing reads, login, payment confirm | Email, notifications, image processing, analytics |
| Examples | REST API calls, gRPC, database queries | Kafka, SQS, RabbitMQ, Celery tasks |

Key insight Use async for anything not in the critical path. Email, notifications, analytics, image resize — all should be async. Don’t block users for things they don’t need to wait for.

PUB/SUB PATTERN

Message Queue vs Pub/Sub critical distinction

| Property | Message Queue | Pub/Sub |
| --- | --- | --- |
| Consumers | One consumer processes each message | ALL subscribers receive EVERY message |
| Pattern | Work queue / task distribution | Event broadcast / fan-out |
| Coupling | Producer knows consumers exist | Publisher knows nothing about subscribers |
| Use case | Load distribution, task queues | Event-driven architecture, notifications |
| Example | SQS: one worker processes order | SNS/Kafka: email + analytics + inventory all get it |
| Tools | RabbitMQ (queues), SQS, ActiveMQ | Kafka topics, AWS SNS, Redis Pub/Sub, Google Pub/Sub |

CDC + DELIVERY SEMANTICS + DEAD LETTER QUEUE

Delivery Semantics — Choose Carefully

| Semantic | Guarantee | Risk | Requirement |
| --- | --- | --- | --- |
| At-Most-Once | Delivered 0 or 1 times | Message may be LOST | Fast, idempotency not needed |
| At-Least-Once | Delivered 1+ times | DUPLICATES possible | Consumer must be idempotent |
| Exactly-Once | Delivered exactly 1 time | None (hardest to achieve) | Kafka transactions / 2PC |

Change Data Capture (CDC)

→ Captures every INSERT / UPDATE / DELETE from DB transaction log (binlog/WAL)

→ Streams changes to Kafka in real time using Debezium (most popular CDC tool)

→ Consumers react to data changes without polling the database

→ Use cases: DB→Elasticsearch sync, cache invalidation, audit logs, event sourcing

Flow MySQL/Postgres → Debezium reads binlog → publishes to Kafka topic → consumers update search, cache, analytics.

Dead Letter Queue (DLQ)

→ Messages that fail processing after N retries go to the DLQ

→ Prevents bad messages from blocking the main queue indefinitely

→ Engineers inspect DLQ, fix the bug, then replay the messages

→ Every production queue should have a DLQ configured

| Why messages land in DLQ | DLQ best practices | Tools |
| --- | --- | --- |
| Malformed/invalid payload Consumer code bug Dependency unavailable Schema mismatch Timeout exceeded | Alert when DLQ receives msgs Set retention ≥7 days Include original msg + metadata Build replay tooling Review DLQ in daily ops | AWS SQS DLQ (native) Kafka dead-letter topics RabbitMQ dead-letter exchange Spring @DltHandler |

PATTERN SELECTION DECISION GUIDE

| If you need... | Use this pattern |
| --- | --- |
| Real-time bidirectional updates (chat, collab) | WebSockets (Socket.io / native WS) |
| Server to client data stream (live dashboard, stock feed) | Server-Sent Events (SSE) |
| Notified when 3rd party event fires (payment, push event) | Webhooks (register callback URL) |
| Video/voice calls between browsers | WebRTC (with STUN/TURN for NAT) |
| Decouple services, absorb traffic spikes | Message Queue (Kafka / SQS / RabbitMQ) |
| Broadcast 1 event to many consumers | Pub/Sub (Kafka topics / AWS SNS) |
| Sync DB changes to search/cache without polling | CDC (Debezium + Kafka) |
| Never lose a failed message, debug processing failures | Dead Letter Queue (DLQ) |
| Need exactly-once processing (financial transactions) | Kafka exactly-once semantics / idempotency key |
| User-facing API requiring immediate response | Synchronous REST / gRPC |

QUICK RECALL — 8 RULES

01 WS = bidirectional TCP. SSE = server-push HTTP. Long Polling = repeated HTTP requests. WS wins for chat/gaming.

02 Webhooks = 3rd party calls YOUR URL on event. No polling. Must validate signature + be idempotent.

03 WebRTC = peer-to-peer UDP. Signaling server for handshake only. Lowest latency for video/voice.

04 Async = producer returns immediately. Use for email, notifications, image resize — anything not in critical path.

05 Queue = 1 msg, 1 consumer. Pub/Sub = 1 msg, N subscribers. Know when to fan-out vs distribute work.

06 CDC = capture DB changes via binlog (Debezium) → stream to Kafka. No polling. Sync to search/cache in real-time.

07 At-Most-Once = fast, may lose. At-Least-Once = retry, may dup (needs idempotency). Exactly-Once = hardest.

08 Every queue needs a DLQ. Failed messages after N retries go there. Alert on DLQ. Build replay tooling.

Amazon SDE II Interview Prep | System Design | Communication Patterns

