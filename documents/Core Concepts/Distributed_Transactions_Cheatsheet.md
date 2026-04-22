Distributed Transactions

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

A distributed transaction must ensure atomicity across multiple services or databases. Unlike a single-DB ACID transaction, there is no single ROLLBACK — each service has its own DB. The challenge: guarantee all-or-nothing when parts can fail independently.

THE PROBLEM WITH DISTRIBUTED TRANSACTIONS

| Single DB (easy) | Distributed (hard) |
| --- | --- |
| BEGIN / UPDATE / UPDATE / COMMIT in one transaction | Each service has its own DB. No shared transaction scope. |
| ACID guaranteed: rollback on any failure | Service 2 succeeds, Service 3 crashes → partial state |
| One commit, one log, one source of truth | Network timeout: did it succeed? Unknown. |

TWO-PHASE COMMIT (2PC)

Phase 1: PREPARE

→ Coordinator sends PREPARE to all participants

→ Each participant writes intent to WAL, locks resources, votes YES or NO

→ Any single NO vote → coordinator sends ROLLBACK to all

Phase 2: COMMIT

→ All participants voted YES → coordinator sends COMMIT

→ All participants commit, release locks, send ACK

→ Coordinator marks transaction complete on receiving all ACKs

| Strengths | Weaknesses |
| --- | --- |
| Strong consistency (ACID guarantees) | BLOCKING: coordinator crash = all locked forever |
| All-or-nothing atomicity | Single point of failure (coordinator) |
| Well-understood, widely implemented | Slow: 2 round trips + WAL fsync per participant |
| Used in: MySQL XA, PostgreSQL | Not suitable for microservices or high availability |

Key insight 2PC is suitable for tightly coupled systems (same data center, reliable network). Avoid for microservices — use SAGA instead.

THREE-PHASE COMMIT (3PC)

How 3PC Improves on 2PC

→ Adds a PRE-COMMIT phase between PREPARE and COMMIT

→ Introduces a timeout: if no response in pre-commit phase → ABORT (not block forever)

→ Participants can make progress even if coordinator fails mid-flight

| Phase 1: CAN-COMMIT | Phase 2: PRE-COMMIT | Phase 3: DO-COMMIT |
| --- | --- | --- |
| Coordinator asks: can you commit? Participants check resources, respond YES/NO | All said YES → send PRE-COMMIT. Participants ack. Timeout here = ABORT (not block). | All acked pre-commit → final COMMIT. Participants apply and release locks. |

Why not used widely 3PC adds complexity without fully solving the split-brain problem under network partition. Most teams choose SAGA over 3PC for microservices.

SAGA PATTERN

SAGA breaks a distributed transaction into a sequence of local transactions, each publishing an event or message. On failure, compensating transactions undo the previous steps.

|  | Choreography | Orchestration |
| --- | --- | --- |
| How it works | Services react to events. Each publishes the next event. | A central saga orchestrator sends commands to each service. |
| Coupling | Loose — services don’t know each other | Tighter — orchestrator knows the full flow |
| Visibility | Hard to see overall flow across events | Easy — flow is explicit in orchestrator code |
| Failure handling | Each service listens for failure events, compensates independently | Orchestrator detects failure, sends compensate() command |
| Complexity | Harder to debug (distributed event chain) | Easier to trace (single orchestrator handles logic) |
| Use when | Simple flows, highly decoupled teams | Complex multi-step workflows, clear ownership |
| Tools | Kafka events, AWS EventBridge | Temporal, Conductor, AWS Step Functions |

Compensating Transactions the SAGA undo mechanism

→ Each forward step has a compensating step that semantically undoes it

→ Order created → compensating: cancel order

→ Payment charged → compensating: issue refund

→ Inventory reserved → compensating: release reservation

Important Compensating transactions are NOT the same as a database ROLLBACK. They are new forward transactions that undo the effect. They must be idempotent.

OUTBOX PATTERN

The Outbox Pattern solves the dual-write problem: when you need to write to your DB AND publish an event atomically. Without it, a crash between write and publish = lost event.

How the Outbox Pattern Works

Write to your domain table AND insert into an outbox table in the SAME local transaction.

The outbox table row acts as a pending event: {id, event_type, payload, sent=false}.

A Message Relay process (or Debezium CDC) reads the outbox table and publishes to the broker.

On successful publish, mark the outbox row sent=true (or delete it).

If relay crashes before marking sent, it retries — consumer must be idempotent (at-least-once).

-- Step 1: Single atomic transaction

BEGIN;

INSERT INTO orders (id, item, status) VALUES ('ord-1', 'laptop', 'pending');

INSERT INTO outbox (id, type, payload, sent)

VALUES ('evt-1', 'order.created', '{"orderId":"ord-1"}', false);

COMMIT;

-- Step 2: Relay publishes outbox events (Debezium or polling)

-- Step 3: Mark sent after successful publish

UPDATE outbox SET sent=true WHERE id='evt-1';

| Problem it solves | How to implement relay |
| --- | --- |
| Without outbox: DB write succeeds, service crashes before publishing. Event LOST. No retry possible. This is the dual-write problem. | CDC relay: Debezium reads binlog, publishes outbox inserts to Kafka. Polling relay: background job queries WHERE sent=false every 1s. |

PATTERN COMPARISON AT A GLANCE

| Pattern | Consistency | Complexity | Blocking? | Best for | Avoids |
| --- | --- | --- | --- | --- | --- |
| 2PC | Strong (ACID) | Medium | YES | Legacy, XA, same DC | Data loss |
| 3PC | Strong | High | No | Rarely used in practice | Blocking |
| SAGA Choreo | Eventual | Low | No | Loose microservices | SPOF |
| SAGA Orch | Eventual | Medium | No | Complex workflows | Hidden flow |
| Outbox | Eventual | Low | No | Event publishing | Lost events |

QUICK RECALL — 6 RULES

01 Distributed transactions are hard because there's no single ROLLBACK across multiple DBs. Each service owns its data.

02 2PC: Phase 1 = PREPARE (vote). Phase 2 = COMMIT. Strong consistency but BLOCKING if coordinator crashes.

03 3PC adds PRE-COMMIT + timeout to unblock. Still complex, rarely used. Most teams skip straight to SAGA.

04 SAGA = sequence of local transactions + compensating transactions for rollback. Choreography (events) or Orchestration (commands).

05 Compensating transactions are NOT rollbacks — they are new forward transactions. Must be idempotent.

06 Outbox Pattern: write to domain table + outbox table in ONE transaction. Relay publishes events. Solves dual-write / lost events.

Amazon SDE II Interview Prep | System Design | Distributed Transactions

