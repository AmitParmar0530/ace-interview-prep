Reliability

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

Reliability = probability a system performs its intended function CORRECTLY over time, under specified conditions. Not just responding — responding right.

| Correctly | Producing the RIGHT output, not just any output |
| --- | --- |
| Over time | Reliability is measured over a period, not at a single instant |
| Under conditions | We define what normal operation looks like — baseline matters |

RELIABILITY VS RELATED CONCEPTS

| Concept | Question it answers | Example |
| --- | --- | --- |
| Availability | Is the system responding? | System returns HTTP 200 |
| Reliability | Is the response correct? | The balance returned is accurate |
| Fault Tolerance | Does it keep working when components fail? | Works with one database replica down |
| Durability | Is data preserved despite failures? | Data survives disk failure |

Critical A payment system that charges twice is AVAILABLE (processes requests) but UNRELIABLE (processes incorrectly).

MEASURING RELIABILITY

| MTBF — Mean Time Between Failures | MTTR — Mean Time To Recovery |
| --- | --- |
| MTBF = Total Operating Time / Number of Failures | MTTR = Total Downtime / Number of Failures |
| Higher MTBF = failures less frequent. Goal: MAXIMIZE. | Lower MTTR = faster recovery. Goal: MINIMIZE. |
| 2,000 hr MTBF → one failure ~every 83 days. 100 servers = ~1 failure/day. | Includes: detection + diagnosis + repair + verification time. |
| Improve by: better hardware, redundancy, preventive maintenance | Improve by: better monitoring, runbooks, automation, on-call practice |

Key insight Reducing MTTR often has MORE impact than reducing failure rate. If you cannot prevent failures, recover fast.

| Error Rate | Data Correctness |
| --- | --- |
| Error Rate = Failed Requests / Total Requests × 100% | Correctness = Correct Responses / Total Responses × 100% |
| Critical systems: < 0.01% (1 in 10,000 fails) Standard systems: < 0.1% (1 in 1,000 fails) Tolerant systems: < 1% (1 in 100 fails) | Often-overlooked metric. A system can have 99.99% availability and 0.01% error rate — but if 1% of successful responses contain wrong data, you have a reliability problem. |

WHY SYSTEMS BECOME UNRELIABLE

| Cause | What happens | Key fact |
| --- | --- | --- |
| Hardware Failures | Disks, memory, CPUs, NICs wear out and fail | Predictable statistical patterns. With enough hardware, failures are daily. |
| Software Bugs | Buggy code paths silently produce wrong results | Most dangerous: bugs that don't crash but quietly return wrong data. |
| Configuration Errors | Typo in config file brings down entire service | AWS S3 2017 outage: wrong server count in a remove command. |
| Human Error | Mistyped commands, bad deploys, wrong diagnosis | Leading cause of outages. Automate. Add guardrails. |
| Overload / Cascade | Slow component → queues fill → timeouts → retries multiply load | Cascading failures: one slow service can bring down the entire system. |

TECHNIQUES TO ENHANCE RELIABILITY

| 1. Redundant Architectures | 2. Data Replication |
| --- | --- |
| Have MORE components than you need. If one fails, others continue. | Never store data in a single location. Replicate across DBs and data centers. |
| Web servers behind load balancer. LB auto-routes around failed nodes. | If one DB fails, system reads from replica. Zero data loss path. |

3. Graceful Degradation keep core functionality when parts fail

Instead of complete failure, provide reduced service. Users still get value even when non-critical features are offline.

| Level | State | E-commerce example |
| --- | --- | --- |
| Full Service | All features available | Personalized recs + real-time inventory + all payment options |
| Partial Service | Non-critical features disabled | Generic recs + cached inventory + primary payment options only |
| Core Only | Only essential functions | Browse products + checkout with basic payment |
| Emergency Mode | Minimal functionality | Display cached product pages + accept orders for later processing |

4. Circuit Breaker prevents cascading failures in microservices

| State | Behaviour | Transition | Why it helps |
| --- | --- | --- | --- |
| CLOSED | Normal. All requests pass. Track failure count. | → OPEN: failures exceed threshold (e.g. 5 in 30s) | Happy path operation |
| OPEN | Fail immediately. NO calls to failing dependency. | → HALF-OPEN: after timeout (e.g. 30s) | Saves resources, lets dep recover |
| HALF-OPEN | Limited test requests allowed through. | → CLOSED if success → OPEN if fail | Probes recovery safely |

5. Idempotency safe retries without duplicate side effects

Idempotent operations produce the same result regardless of how many times they are executed. Critical when network failures make it unclear if a request succeeded.

| Concept | How it works | Real-world usage |
| --- | --- | --- |
| Idempotency Key | Client sends a unique ID (e.g. abc123) with each request. Server stores the key on first execution. Retries with same key return stored result without re-executing. | Stripe, PayPal, and all major payment processors REQUIRE idempotency keys for money-moving operations. |
| Without idempotency | Network failure → client retries → operation executes TWICE → customer charged twice. | This is a reliability failure even though the system was technically available. |
| HTTP methods | GET, PUT, DELETE → idempotent (safe to retry) POST → NOT idempotent by default (needs key) | Design APIs to be idempotent wherever possible, especially for state-changing operations. |

KEY PRINCIPLES SUMMARY

| Principle | What it means in practice |
| --- | --- |
| Redundancy | More components than needed. Single copy = single point of failure. |
| Failover | Automatic switch to backup on failure. No human intervention required. |
| Load Balancing | Distribute traffic. Prevents any single server becoming a bottleneck or SPOF. |
| Monitoring | Constant health tracking + alerting. Find problems before users do. |
| Graceful Degradation | Partial failure → reduced service, not zero service. Core features always work. |

QUICK RECALL — 6 RULES

01 Reliability ≠ Availability. Available = up. Reliable = correct. You need BOTH.

02 MTBF measures how often failures happen. MTTR measures how fast you recover. Reducing MTTR often wins more than reducing failure rate.

03 The most dangerous bugs don't crash the system — they silently return wrong data. Add data correctness metrics.

04 Circuit Breaker: CLOSED → OPEN (fail fast) → HALF-OPEN (probe). Prevents one slow service from cascading into full outage.

05 Graceful degradation: 4 levels — Full → Partial → Core Only → Emergency. Define each level upfront.

06 Idempotency keys = safe retries. POST + unique key = no duplicate charges. Stripe requires them. So should you.

Amazon SDE II Interview Prep | System Design | Reliability

