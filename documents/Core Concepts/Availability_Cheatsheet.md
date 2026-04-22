Availability

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

Availability = how often your system is operational and accessible. A highly available system continues functioning even when individual components fail.

Key distinction Availability (always up) ≠ Reliability (always correct). A system can be up but give wrong answers.

MEASURING AVAILABILITY

Formula

Availability = Uptime / (Uptime + Downtime)

→ Example: Up 364 days, down 1 day → 364/365 = 99.73% (below three nines!)

The Nines of Availability

| Availability | Per Year | Per Month | Per Week |
| --- | --- | --- | --- |
| 99% (two nines) | 3.65 days | 7.3 hours | 1.68 hours |
| 99.9% (three nines) | 8.76 hours | 43.8 minutes | 10.1 minutes |
| 99.99% (four nines) | 52.6 minutes | 4.38 minutes | 1.01 minutes |
| 99.999% (five nines) | 5.26 minutes | 26.3 seconds | 6.05 seconds |
| 99.9999% (six nines) | 31.5 seconds | 2.63 seconds | 0.6 seconds |

SERIES VS PARALLEL AVAILABILITY

| Components in Series (all must work) | Components in Parallel (any can work) |
| --- | --- |
| Availability MULTIPLIES — gets worse | Failure probability MULTIPLIES — gets dramatically better |
| 99.9% × 99.9% × 99.9% = 99.7% | Failure: 0.1% × 0.1% = 0.0001% → 99.9999% availability |
| Every component in the chain reduces overall availability | Two 99.9% servers in parallel → nearly SIX nines. This is the power of redundancy. |

COMMON FAILURE MODES

| Category | What fails | Key fact |
| --- | --- | --- |
| Hardware | HDDs, SSDs, servers, switches, power supplies | HDD: 2-4%/yr failure rate. 10K servers = hundreds of failures/yr. Routine, not exceptional. |
| Software | Bugs, memory leaks, deadlocks, cascading failures | Hardware breaks randomly. Software breaks creatively. |
| Network | Packet loss, latency spikes, partition, DNS failures | Intermittent and painful to debug. |
| Human Error | Config mistakes, bad deploys, accidental deletions, capacity errors | 70-80% of outages are caused by human error. Automate everything. |

REDUNDANCY — THE FOUNDATION OF AVAILABILITY

If you have only one of something, when it fails you have zero. If you have two, when one fails you still have one. Redundancy = backup components that take over when primary fails.

| Active-Passive (Standby) | Active-Active |
| --- | --- |
| One handles traffic, one waits idle. On failure, standby promotes. | All nodes handle traffic simultaneously. No failover process needed. |
| + Simple to reason about + Single source of truth + Standby uses fewer resources | + No failover delay + All nodes tested under real load + Better resource utilization |
| - Failover takes time (detect + promote + reroute) - Standby untested under real load - Split-brain risk | - More complex - Data consistency across nodes - Requires stateless design or shared state |
| Use for: Databases, stateful services, single-leader systems | Use for: Stateless services, web servers, API layers |

Standby Readiness Types (Active-Passive)

| Type | State | Failover Time | Cost | Use when |
| --- | --- | --- | --- | --- |
| Cold Standby | Powered off, needs to boot | 5-15 minutes | Lowest | DR only |
| Warm Standby | Running, not in load balancer, receiving data | Seconds–mins | Medium | Non-critical |
| Hot Standby | Fully synced, ready to serve immediately | Seconds | Highest | Production |

GEOGRAPHIC REDUNDANCY

Redundancy within a single data center is not enough. Geographic redundancy protects against entire data center or regional failures (power outages, natural disasters, fiber cuts).

| Level | What it is | Protects against | Latency impact |
| --- | --- | --- | --- |
| Availability Zones | Separate DCs in same region, low-latency links | Single data center failure | Minimal (1-2ms) |
| Regions | Geographically separate areas (US-East vs EU) | Regional disasters, outages | Significant (50-100ms+) |
| Multi-Cloud | Different cloud providers (AWS + GCP) | Cloud provider outages | Variable |

Sweet spot Availability Zones: meaningful isolation (separate power/cooling/network) with low enough latency for synchronous replication.

HIGH AVAILABILITY PATTERNS

Pattern 1 — Load Balancer + Multiple Backends most common

→ Load balancer continuously health-checks all backends

→ Failed servers automatically removed from rotation within seconds

→ Traffic redistributes to healthy servers — zero manual intervention

→ New servers can be added with zero downtime

Important The load balancer itself is a SPOF. Use cloud-managed LBs (AWS ALB, GCP LB) with built-in redundancy, or keepalived + virtual IP on-prem.

Pattern 2 — Database Replication + Automatic Failover

| Type | How it works | Data loss | Performance | Use for |
| --- | --- | --- | --- | --- |
| Synchronous | Write confirmed after replica ACKs | Zero (RPO=0) | Higher latency | Failover target |
| Asynchronous | Write confirmed, replica catches up later | Possible (secs-mins) | No impact | Read replicas |
| Semi-synchronous | Wait for one replica, others async | Minimal | Moderate impact | Balance both |

Pattern 3 — Queue-Based Load Leveling

→ Queue decouples producers from consumers — each scales independently

→ Buffers traffic spikes (flash sale 100x traffic → queue absorbs, workers drain steadily)

→ Workers fail and restart without losing messages

→ Scale workers independently based on queue depth

Tools Kafka (high-throughput, ordered), SQS (managed, simple), RabbitMQ (flexible routing)

Pattern 4 — Circuit Breaker prevents cascading failures

| State | Behaviour | Transitions TO | Purpose |
| --- | --- | --- | --- |
| CLOSED | Normal operation. All requests pass through. Track failure rate. | → OPEN: failure rate exceeds threshold | Happy path |
| OPEN | Fail fast. All requests rejected immediately with error. | → HALF-OPEN: after timeout period | Stop hammering failing service |
| HALF-OPEN | Testing. Allow limited requests through to check recovery. | → CLOSED: if test succeeds → OPEN: if test fails | Probe recovery |

REDUNDANCY ACROSS ALL LAYERS

A chain is only as strong as its weakest link. True HA requires redundancy at EVERY layer. A redundant app tier with a single DB is still a single point of failure.

| Layer | How to make redundant | Failure mode if not done | Difficulty | Cost |
| --- | --- | --- | --- | --- |
| DNS | Multiple DNS providers, Anycast routing | Name resolution fails globally | Low | Low |
| Load Balancer | Cloud-managed LB or keepalived + virtual IP | All traffic stops at entry point | Low | Low |
| App Servers | Active-active, stateless, auto-scaling group | No compute to handle requests | Medium | Medium |
| Cache | Redis Cluster, consistent hashing across nodes | DB overwhelmed on cache miss | Medium | Medium |
| Database | Replication + automatic failover (Patroni/MHA) | Total data layer outage | High | High |

QUICK RECALL — 6 RULES

01 Availability = Uptime / (Uptime + Downtime). One day of downtime = 99.73% (below 3 nines).

02 Series multiplies failure. Parallel multiplies availability. Always push toward parallel.

03 70-80% of outages are human error. Automate deployments, enforce guardrails.

04 Hot standby = fastest failover (seconds). Cold standby = cheapest (minutes). Choose based on RTO.

05 Circuit Breaker: CLOSED (normal) → OPEN (fail fast) → HALF-OPEN (probe). Prevents cascading failures.

06 Availability ≠ Reliability. A system can be always up but give wrong answers. Don't conflate them.

Amazon SDE II Interview Prep | System Design | Availability

