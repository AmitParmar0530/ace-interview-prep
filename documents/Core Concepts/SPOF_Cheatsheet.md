Single Point of Failure (SPOF)

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

A SPOF is any component whose failure brings down the entire system. Goal: minimize SPOFs to improve reliability and availability. Failures are inevitable — design so they don't cascade.

Bridge analogy: If only one bridge connects two cities and it collapses, the cities are cut off. The bridge is the SPOF. Same logic applies to every component in your system.

COMMON SPOFS IN A TYPICAL SYSTEM

| Component | SPOF? | Impact if it fails | Fix |
| --- | --- | --- | --- |
| Load Balancer | YES ✔ | All traffic stops. Clients can't reach any server. | Add standby LB with virtual IP / use cloud-managed LB |
| Database | YES ✔ | Data unavailable. Full downtime + potential data loss. | Replication + automatic failover (Patroni, MHA) |
| Cache Server | PARTIAL | Doesn't crash system, but DB gets hammered. Severe slowdown. | Redis Cluster / consistent hashing across nodes |
| App Server (x2) | NO ✖ | Other server absorbs traffic. LB reroutes automatically. | Already redundant — maintain ≥2 instances |
| DNS | YES ✔ | Name resolution fails. Entire system unreachable by domain. | Multiple DNS providers + Anycast routing |
| Network Link | YES ✔ | Network partition isolates entire service. | Multiple network paths + redundant switches |

HOW TO IDENTIFY SPOFS IN A DISTRIBUTED SYSTEM

| # | Method | How to do it | Output |
| --- | --- | --- | --- |
| 1 | Map the Architecture | Draw a full diagram: all components, services, dependencies, data flows. Look for components with no backup. | Visual SPOF candidates |
| 2 | Dependency Analysis | Find components required by multiple services without backups. If it disappears, what breaks? | Dependency risk map |
| 3 | Failure Impact Assessment | "What if" analysis per component. If the answer is system stops or degrades badly → it's a SPOF. | Risk-ranked component list |
| 4 | Chaos Testing | Tools like Chaos Monkey (Netflix) randomly kill instances. Observe what breaks. Fix what shouldn't break. | Proven resilience gaps |

Chaos Engineering Netflix's Chaos Monkey randomly kills production instances. If it hurts, that component was a SPOF. Fix it before it fails for real.

STRATEGIES TO ELIMINATE SPOFS

| 1. Redundancy | 2. Load Balancing |
| --- | --- |
| Multiple components that can take over if one fails. | Distribute traffic across servers. Auto-reroute around failures. |
| → Active redundancy: all components run simultaneously → Passive redundancy: standby takes over on failure | → Health checks auto-remove failed servers → Add standby LB to avoid LB becoming the SPOF |

3. Data Replication never store data in a single location

| Type | How it works | Trade-off |
| --- | --- | --- |
| Synchronous Replication | Data replicated in real-time. Write confirmed only after replica ACKs. | Zero data loss. Higher write latency. |
| Asynchronous Replication | Data replicated with a small delay. Primary confirms write immediately. | Lower latency. Small risk of data loss on primary failure. |

4. Geographic Distribution survive regional failures

| Approach | What it does | Use case |
| --- | --- | --- |
| CDN | Distributes static content globally. Serves from nearest edge node. | Images, JS/CSS, videos, static pages |
| Multi-Region Deploy | Entire app stack in multiple regions. Outage in one region doesn't affect others. | Global apps, financial services, SaaS platforms |
| Availability Zones | Separate DCs in same region. Low-latency sync replication between AZs. | Most production systems — sweet spot of isolation + low latency |

| 5. Graceful Failure Handling | 6. Monitoring & Alerting |
| --- | --- |
| Design apps to handle failures without crashing. Degrade, don't die. | Detect failures before they become outages. Fix proactively. |
| → Non-critical feature fails → show "limited features" message → Implement failover to auto-switch to backup on failure → Circuit breaker prevents cascade from one bad service | → Health checks: automated, regular, per component → Automated alerts on failure or abnormal behaviour → Self-healing: auto-scaling replaces failed servers |

SPOF ELIMINATION CHECKLIST — SYSTEM DESIGN REVIEW

|  | Ask this | If NO → action needed |
| --- | --- | --- |
| [ ] | Do all entry points (DNS, LB) have redundant instances? | Add standby LB + multiple DNS providers |
| [ ] | Is the database replicated with auto-failover configured? | Set up primary + replica + Patroni/MHA |
| [ ] | Can the app tier scale horizontally and handle node loss? | Ensure stateless design + auto-scaling group |
| [ ] | Is the cache clustered (not a single Redis node)? | Deploy Redis Cluster or use ElastiCache |
| [ ] | Are services deployed across ≥2 availability zones? | Multi-AZ deployment in cloud config |
| [ ] | Is Chaos Testing or failure injection part of your process? | Add Chaos Monkey or equivalent to CI/CD pipeline |
| [ ] | Are health checks and auto-healing configured for all components? | Enable auto-scaling health check replacement |
| [ ] | Are all network paths redundant (no single link or switch)? | Add redundant network paths and switches |

QUICK RECALL — 5 RULES

01 SPOF = any component whose failure brings down the entire system. 1 instance = 1 SPOF.

02 Identification method: Map → Dependency analysis → What-if assessment → Chaos test.

03 Cache failure is NOT a true SPOF — it degrades performance but doesn't crash the system.

04 The load balancer itself can be a SPOF. Always add a standby LB or use a cloud-managed one.

05 Geographic distribution (CDN + Multi-Region + AZs) is the final line of defense against SPOFs.

Amazon SDE II Interview Prep | System Design | Single Point of Failure (SPOF)

