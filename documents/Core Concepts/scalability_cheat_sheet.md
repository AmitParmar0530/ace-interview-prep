Scalability

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

Scalability = ability to handle increased load by adding resources — without a full architectural overhaul. Measure first, then scale the bottleneck.

VERTICAL VS HORIZONTAL SCALING

| Vertical (Scale Up) bigger machine | Horizontal (Scale Out) more machines |
| --- | --- |
| + No code changes — just resize | + No hard limit — keep adding servers |
| + Low latency, no network hops | + Fault tolerant — no SPOF |
| + No distributed complexity | + Geographic distribution possible |
| - Hard ceiling — largest machine wins | - Requires stateless services |
| - Single point of failure | - Data consistency is complex |
| - Cost curve is superlinear | - Network overhead between nodes |
| Best for: early stage \| databases \| predictable growth | Best for: high traffic \| Google/Netflix scale \| fault tolerance |

MAKING SERVICES STATELESS (REQUIRED FOR HORIZONTAL SCALING)

| Sessions | Auth Tokens | File Uploads |
| --- | --- | --- |
| Move from server-local to shared Redis / Memcached store | Use JWT instead of server-side sessions | Store in S3 / object storage, not local disk |

DATABASE SCALING STRATEGIES

| Read Replicas read-heavy | Sharding write-heavy | NoSQL flexible scale |
| --- | --- | --- |
| Primary handles writes, replicas serve reads. Use when read:write >= 10:1. | Split data by partition key across multiple DBs. Range / hash / directory. | Cassandra / DynamoDB / MongoDB. Built-in sharding, eventual consistency. |
| + Simple to set up (managed) | + Scales reads AND writes | + Auto distribution baked in |
| - Replication lag (stale reads) | - Cross-shard queries expensive | - No joins — denormalize data |
| - No help for write bottlenecks | - Rebalancing is painful | - Eventual consistency only |

PERFORMANCE UNDER LOAD — WHAT GOOD SCALING LOOKS LIKE

| Load | Latency | Behaviour | Degradation | Status |
| --- | --- | --- | --- | --- |
| 1x | 50ms | Baseline | █ | normal |
| 2x | 55ms | Excellent | ██ | sublinear |
| 5x | 70ms | Good | ████ | efficient |
| 10x | 150ms | Acceptable | ████████ | linear |
| 10x | 500ms | Concerning | ██████████████ | bottleneck |
| 10x | TIMEOUT | Critical | ████████████████████ | breaking pt. |

SCALING JOURNEY — 0 TO 10M+ USERS

| Users | What You Add | Bottleneck After |
| --- | --- | --- |
| 0 – 10K | Single server | App + DB compete for CPU / RAM |
| 10K – 100K | Separate DB server | Database read load |
| 100K – 500K | Redis cache layer | Single app server |
| 500K – 2M | Load balancer + N app servers | Database write / read volume |
| 2M – 10M | Read replicas | Write throughput on primary |
| 10M+ | Sharding | Operational complexity |

KEY LOAD METRICS TO KNOW

| Metric | Example Value |
| --- | --- |
| Requests per second (RPS) | 10,000 RPS |
| Concurrent users | 50,000 |
| Throughput | 1 GB/s |
| DB queries per second (QPS) | 50,000 QPS |
| Message rate (Kafka) | 100K msg/s |
| Redis ops/sec (single node) | 100K+ ops |

5 RULES TO REMEMBER

01 Vertical first — simple, fast, and often enough for years. Don't over-engineer early.

02 Stateless app servers are a prerequisite for horizontal scaling. Session store -> Redis.

03 DBs are the hardest to scale — identify read vs write bottleneck before choosing replicas vs sharding.

04 Cache aggressively — Redis handles 100K ops/sec; your DB does not.

05 Always identify the bottleneck first. Adding app servers doesn't help if the DB is choking.

Amazon SDE II Interview Prep | System Design | Scalability

