Geo-Redundancy

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

Geo-redundancy = copies of your database running in multiple geographic regions so that if an entire region goes down, your system keeps running from another. Goal: survive full regional failures with minimal data loss and downtime.

BASIC REPLICATION FLOW

Write → Primary → Replicas (via WAL)

→ Write happens at Primary (e.g. US-East)

→ Change captured as WAL entry (Write-Ahead Log)

→ WAL shipped to replicas in other regions

→ Each replica replays the log and matches the primary (eventually)

Key insight WAL = sequential log on disk. PostgreSQL, MySQL, CockroachDB all use this.

SYNCHRONOUS VS ASYNCHRONOUS REPLICATION

| Synchronous | Asynchronous |
| --- | --- |
| Client waits for replica ACK before success | Client gets success immediately; replica catches up in background |
| Zero data loss (RPO = 0) | Risk of data loss if primary dies mid-lag |
| Higher latency (+100–200ms per write) | Low latency — fast client response |
| Replication lag: none | Replication lag: seconds to minutes behind |
| Use for: Banking, financial transactions, payments | Use for: Social media, e-commerce, content platforms |

REPLICATION TOPOLOGIES

| Topology | How it works | Trade-off |
| --- | --- | --- |
| Single Primary + Replicas | All writes to one primary. Replicas serve reads from nearby region. | Primary = bottleneck + SPOF for writes. Simplest to operate. |
| Multi-Primary (Active-Active) | Every region accepts writes and replicates to all others. | Must handle write conflicts. Complex but highest availability. |
| Cascading Replication | Primary → Replica A → Replica B → Replica C in chain. | Reduces load on primary but increases lag down the chain. |

CONFLICT RESOLUTION (MULTI-PRIMARY)

Problem: Two regions update the same row at the same millisecond. Who wins?

| Strategy | How it works | Watch out for |
| --- | --- | --- |
| Last Write Wins (LWW) | Whichever write has the latest timestamp survives | Can silently lose data if clocks drift |
| Version Vectors | Track a version per region, merge intelligently | Complex to implement correctly |
| Application-Level | App code decides winner based on business logic | Must be coded per use-case |
| CRDTs | Data structures that merge automatically without conflict | Limited data model applicability |

FAILOVER — WHEN A REGION DIES

Automatic Failover Steps

Health checks detect primary is unreachable

New primary is elected from replicas (Raft / Paxos consensus)

DNS or load balancer updated to point to new primary

Old primary comes back online as a replica, not primary

RTO vs RPO — The Two Key Metrics

| Metric | Definition | Example target |
| --- | --- | --- |
| RTO | Recovery Time Objective — max acceptable downtime | System must recover in < 30 seconds |
| RPO | Recovery Point Objective — max acceptable data loss | Can lose at most 5 seconds of writes |
| Sync replication | RPO = 0 (zero data loss) | RTO depends on election speed |
| Async replication | RPO = replication lag (seconds/minutes) | RTO similar, but data may be lost on failover |

HOW MAJOR DATABASES HANDLE GEO-REDUNDANCY

| Database | Approach | Consistency model |
| --- | --- | --- |
| PostgreSQL | Streaming replication (sync or async), logical replication | Strong (sync) / Eventual (async) |
| MySQL | Binlog replication, Group Replication for multi-primary | Eventual by default |
| DynamoDB (AWS) | Global Tables — active-active multi-region, LWW | Eventual (Last Write Wins) |
| Cassandra | Multi-master by design, tunable consistency (QUORUM) | Tunable: eventual ↔ strong |
| CockroachDB | Distributed SQL, Raft consensus across regions | Strong consistency |
| Spanner (GCP) | TrueTime API for globally consistent timestamps | External consistency (strongest) |

AMAZON SDE II INTERVIEW ANSWER FRAMEWORK

Structure your answer in exactly this order to signal system design depth:

| # | Point | What to say |
| --- | --- | --- |
| 1 | State the goal | Geo-redundancy = surviving full regional failures with minimal data loss and downtime. |
| 2 | Explain mechanism | WAL + log shipping + replica replay cycle. Primary writes to log, log ships to replicas. |
| 3 | Call out trade-off | Sync = zero data loss but adds latency. Async = fast writes but risk of lag on failover. |
| 4 | Talk failover | Health check → Raft election → DNS cutover. Mention RTO / RPO targets explicitly. |
| 5 | Conflict resolution | If multi-primary: mention LWW, vector clocks, or CRDT depending on use case. |
| 6 | Map to AWS | DynamoDB Global Tables for active-active. RDS Multi-AZ + cross-region read replicas for single-primary. |

Pro tip Mapping to AWS (step 6) is what separates a good SDE II answer from a great one at Amazon.

QUICK RECALL — 5 RULES

01 WAL is the heartbeat of replication. Every DB uses it. Know it.

02 Sync = RPO 0 but slower. Async = faster but RPO = lag. Choose based on data criticality.

03 RTO and RPO are the two numbers your interviewer wants to hear. Always mention them.

04 Multi-primary needs conflict resolution. LWW is simplest but can lose data silently.

05 Always end with the AWS mapping: DynamoDB Global Tables or RDS cross-region replicas.

Amazon SDE II Interview Prep | System Design | Geo-Redundancy & Database Replication

