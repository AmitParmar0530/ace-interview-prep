Idempotency

Amazon SDE II — System Design / Reliability Cheat Sheet [System Design / Reliability]

CORE CONCEPT

Idempotency = executing the same operation multiple times produces the same result as executing it once. Critical for safe retries in distributed systems where network failures make it unclear if a request succeeded.

| Idempotent | NOT Idempotent | Why it matters |
| --- | --- | --- |
| user.status = 'active' SET — same final state always DELETE /items/123 Delete twice = still deleted \|x\| (absolute value) \|\|−5\|\| = \|−5\| = 5 | user.login_count += 1 Grows with every call POST /orders New resource each call balance -= amount Decrements each call | Safe to retry on failure Network timeout? Retry freely No duplicate side effects No double charges Predictable system state Fault tolerance built-in |

THE RETRY PROBLEM — WHY IDEMPOTENCY EXISTS

Real example Stripe, PayPal, and all major payment processors REQUIRE an idempotency key for every money-moving operation. Without it, a network hiccup = a double charge.

IDEMPOTENT VS NON-IDEMPOTENT OPERATIONS

HTTP METHODS — IDEMPOTENT VS NON-IDEMPOTENT

| Method | Idempotent | Safe | Practical rule |
| --- | --- | --- | --- |
| GET | YES | YES | Never has side effects. Always safe to retry freely. |
| PUT | YES | NO | Full resource replace. PUT /users/45 twice = same user data. Safe to retry. |
| DELETE | YES | NO | Delete twice = same result (gone). Return 200 or 404, both acceptable. |
| HEAD | YES | YES | Like GET but no body. Headers only. Always safe. |
| POST | NO | NO | Creates NEW resource each call. Add idempotency key header to make it safe. |
| PATCH | NO | NO | Usually non-idempotent (append/increment). Design carefully or add key. |

IDEMPOTENCY KEY — SERVER-SIDE IMPLEMENTATION FLOW

Implementation Steps

Client generates a unique idempotency key (UUID v4) per logical operation and attaches it to the request header.

Server receives request. Checks if this key already exists in the idempotency store (Redis, DB).

If key EXISTS: return the stored response immediately. Do NOT re-execute the operation.

If key NOT found: execute the operation, store the key + response, then return the response.

Set a TTL on the key (24 hours for payments, 7 days for orders). Expire after the retry window.

4 STRATEGIES TO IMPLEMENT IDEMPOTENCY

| Strategy | How it works | Best for |
| --- | --- | --- |
| Unique Request ID (Idempotency Key) | Client sends UUID with request. Server checks store before executing. Return cached result on duplicate. | Payments, order creation, any POST |
| Upsert (INSERT ... ON CONFLICT) | Database-level idempotency. If record exists, update. If not, insert. Single atomic operation. | Inventory sync, user creation, config |
| Messaging Deduplication | Store processed messageIds in a set. Skip if already processed. Natural fit for Kafka/SQS consumer. | Event-driven systems, message queues |
| Conditional Writes (Versioning) | Use optimistic concurrency: WHERE version=X. Only update if version hasn't changed. Prevents stale overwrites. | Concurrent updates, distributed DB |

Strategy 1 — Idempotency Key (Java)

// Client sets header:

headers.set("Idempotency-Key", UUID.randomUUID().toString());

// Server checks store:

String key = request.getHeader("Idempotency-Key");

if (idempotencyStore.exists(key)) {

return idempotencyStore.getResult(key); // return cached

}

Response result = executeOperation(request);

idempotencyStore.save(key, result, TTL_24H); // store result

return result;

Strategy 2 — Database Upsert (SQL)

-- Insert if new, update if exists — single atomic operation

INSERT INTO inventory (item_id, stock)

VALUES (:item_id, :new_stock)

ON CONFLICT (item_id)

DO UPDATE SET stock = inventory.stock + :new_stock;

-- Same statement run twice = idempotent result

Strategy 3 — Message Deduplication (Java)

Set<String> processedIds = new HashSet<>(); // or Redis SET

void processMessage(Message msg) {

if (processedIds.contains(msg.getId())) {

return; // duplicate — skip silently

}

doProcess(msg);

processedIds.add(msg.getId());

}

CHALLENGES & CONSIDERATIONS

| Challenge | What it means | Mitigation |
| --- | --- | --- |
| Performance overhead | Checking/storing keys on every request adds latency | Use Redis (sub-ms). Only for state-changing ops. |
| State management | Stateless architectures resist storing idempotency state | Centralized Redis store shared across instances |
| Distributed systems | Two nodes may process same key simultaneously | Distributed locking (Redis SETNX) or DB unique constraint |
| Time window (TTL) | How long to keep keys? Forever is expensive, short = gap risk | 24hr for payments, 7 days for orders, 1hr for reads |
| Partial failures | Operation partly executed before crash — what to store? | Transactional writes: store key + result atomically |

BEST PRACTICES

| # | Practice | Details |
| --- | --- | --- |
| 1 | Use UUID v4 keys | Client generates a universally unique key per logical operation. Never reuse keys. |
| 2 | Design idempotent from start | Retrofitting idempotency is painful. Build it into POST/PATCH APIs from day one. |
| 3 | Retry with exponential backoff | Retry: 1s, 2s, 4s, 8s... Prevents thundering herd on failures. |
| 4 | Prefer idempotent HTTP methods | Use PUT over PATCH for full replaces. GET/DELETE are free. |
| 5 | Document idempotent operations | Mark in API spec which endpoints accept idempotency keys and their TTL. |
| 6 | Test duplicate scenarios | Write tests that send same request twice. Assert side effect happens only once. |
| 7 | Use locks or versioning | For concurrent updates: Redis SETNX for locking, or optimistic version field. |

QUICK RECALL — 6 RULES

01 Idempotent = same result regardless of how many times called. SET is idempotent. INCREMENT is not.

02 GET, PUT, DELETE, HEAD are idempotent. POST and PATCH are NOT — add idempotency key header to make them safe.

03 Idempotency key flow: check store → if exists return cache → if not execute + store + return.

04 Stripe/PayPal require idempotency keys for all payment APIs. Network timeout ≠ retry freely without key.

05 4 strategies: Unique request ID, DB Upsert (ON CONFLICT), Message deduplication, Conditional writes.

06 TTL for keys: 24hr for payments, 7 days for orders. Store key + result atomically to handle partial failures.

Amazon SDE II Interview Prep | System Design | Idempotency

