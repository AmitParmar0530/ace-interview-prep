Load Balancer

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

A load balancer is a single entry point that distributes incoming traffic across multiple servers. Goal: no single server is overwhelmed, failures are transparent to users, and capacity scales horizontally.

| What it does | What it prevents | What it enables |
| --- | --- | --- |
| Distributes requests evenly Routes around failed servers Performs health checks Terminates SSL/TLS | Single point of failure Server overload Cascading failures Downtime during deploys | Horizontal scaling Zero-downtime deploys A/B testing & canary Session persistence |

LAYER 4 VS LAYER 7 LOAD BALANCING

|  | Layer 4 (Transport) | Layer 7 (Application) |
| --- | --- | --- |
| Operates at | TCP / UDP level | HTTP / HTTPS / WebSocket level |
| Can see | IP address, port, protocol | URL, headers, cookies, method, body |
| Routing basis | IP + port only | Content-aware: URL path, host, header |
| Performance | Faster — no packet inspection | Slightly slower — deep packet inspection |
| SSL termination | Cannot terminate SSL (passes through) | Can terminate SSL, inspect & re-encrypt |
| Use case | Raw TCP load balancing, non-HTTP | HTTP microservices, API routing, auth |
| Examples | AWS NLB, HAProxy TCP mode | AWS ALB, Nginx, Traefik, Envoy |

Rule Choose L7 for HTTP microservices (path-based routing, auth, SSL). Choose L4 for raw performance or non-HTTP protocols.

LOAD BALANCING ALGORITHMS

| Algorithm | How it works | Best for | Watch out for |
| --- | --- | --- | --- |
| Round Robin | Requests sent to each server in order, cycling | Stateless, equal-spec servers | Ignores server load |
| Weighted Round Robin | Like round robin but servers get proportional share | Mixed server specs | Needs manual weight tuning |
| Least Connections | Route to server with fewest active connections | Long-lived connections (WebSocket) | Needs connection tracking |
| Least Response Time | Route to server with lowest avg response time | Latency-sensitive APIs | Overhead of timing each server |
| IP Hash | hash(client IP) % N → same IP always same server | Sticky sessions without session store | Uneven if few client IPs |
| Random | Pick a random server each request | Simple, stateless, equal servers | No load awareness |
| Resource Based | Route to server with most available CPU / memory | Variable workload (ML inference) | Requires agent on each server |

HEALTH CHECKS — AUTO-REMOVING FAILED SERVERS

Types of Health Checks

| Type | How it works | Use when |
| --- | --- | --- |
| HTTP / HTTPS | GET /health endpoint. Expect 200 OK within timeout. | Web servers, REST APIs, microservices |
| TCP Ping | Open TCP connection. Server must accept it. | Non-HTTP services, databases, TCP apps |
| Custom Script | Run a script. Exit 0 = healthy, exit 1 = unhealthy. | Complex checks (DB query, cache warm) |
| gRPC | Call a gRPC health-check method (standard protocol). | gRPC microservices |

Key Health Check Parameters

| Parameter | Typical value | What it controls |
| --- | --- | --- |
| Interval | 5–30 seconds | How often the LB pings each server |
| Timeout | 2–5 seconds | Max wait for response before marking as failed check |
| Healthy threshold | 2–3 successes | Consecutive passes before marking server healthy again |
| Unhealthy threshold | 2–3 failures | Consecutive fails before removing server from rotation |

LOAD BALANCER REDUNDANCY (AVOID LB AS SPOF)

The load balancer itself can be a SPOF. If the single LB goes down, ALL traffic stops regardless of how many healthy servers exist.

| Approach | How it works | Example |
| --- | --- | --- |
| Active-Passive (keepalived) | Primary LB handles all traffic. Standby monitors via heartbeat. Takes over on failure. | HAProxy + keepalived + virtual IP (on-prem) |
| Active-Active | Both LBs handle traffic simultaneously behind DNS. DNS round-robins between them. | Two Nginx instances behind Route53 |
| Cloud-managed LB | Cloud provider runs redundant LB fleet internally. No SPOF to manage yourself. | AWS ALB/NLB, GCP Load Balancer, Azure LB |
| Anycast DNS | Multiple IPs behind same domain. Traffic routes to nearest healthy instance automatically. | Cloudflare, AWS Global Accelerator |

Best practice In production, always use cloud-managed load balancers (AWS ALB/NLB) — they handle redundancy, scaling, and health checks automatically.

STICKY SESSIONS (SESSION PERSISTENCE)

Sticky sessions ensure the same client always hits the same server. Needed when session state is stored locally on the server (not in a shared store).

| With Sticky Sessions | Without Sticky Sessions |
| --- | --- |
| LB sets a cookie (e.g. SERVERID=s2). Client sends cookie back. LB routes to same server. | No cookie. Any server can handle any request. Requires shared session store (Redis). |
| + Simple — no shared session store needed | + Better load distribution |
| - If server fails, session is lost - Uneven load if some users are heavier | - Requires Redis or DB for shared sessions - More infrastructure |
| Use for: Legacy apps, short-lived sessions | Use for: Modern stateless microservices (preferred) |

COMMON LOAD BALANCERS IN PRODUCTION

| LB | Type | Best for | Key feature |
| --- | --- | --- | --- |
| AWS ALB | L7 (managed) | HTTP microservices, path/host routing | Native integration with ECS, EKS, Lambda |
| AWS NLB | L4 (managed) | Ultra-low latency, static IP, TCP/UDP | Millions of RPS, preserve client IP |
| Nginx | L4 + L7 | Web serving + reverse proxy + LB | Highly configurable, widely supported |
| HAProxy | L4 + L7 | High-performance on-prem TCP/HTTP LB | Best-in-class performance metrics |
| Envoy | L7 | Service mesh, gRPC, microservices | Dynamic config via xDS API (used in Istio) |
| Traefik | L7 | Docker/Kubernetes native auto-discovery | Auto-configures from container labels |
| Cloudflare LB | L7 (managed) | Global, multi-region, DDoS protection | Anycast, health checks across regions |

AMAZON SDE II INTERVIEW ANSWER FRAMEWORK

| # | Point | What to say |
| --- | --- | --- |
| 1 | Identify the need | Any system with multiple servers needs a load balancer as the single entry point. |
| 2 | Choose the layer | L7 for HTTP/microservices (path routing, SSL). L4 for TCP or ultra-low latency. |
| 3 | Pick the algorithm | Round Robin for stateless. Least Connections for long-lived. IP Hash for sticky. |
| 4 | Handle health checks | HTTP /health endpoint, 5s interval, remove after 2 failures, re-add after 2 successes. |
| 5 | Avoid LB as SPOF | Use cloud-managed LB (AWS ALB/NLB) or Active-Passive with virtual IP on-prem. |
| 6 | Address session state | Prefer stateless servers + Redis session store. Use sticky sessions only for legacy. |

QUICK RECALL — 6 RULES

01 LB = single entry point. Distributes traffic, hides failures, enables horizontal scaling.

02 L4 sees IP+port only. L7 sees URL/headers/cookies — enables content-aware routing. Default to L7 for HTTP.

03 Least Connections > Round Robin for long-lived connections (WebSocket, streaming).

04 The LB itself can be a SPOF. Use cloud-managed (AWS ALB) or Active-Passive with VIP on-prem.

05 Health checks: interval=5s, timeout=3s, unhealthy threshold=2 fails, healthy threshold=2 passes.

06 Sticky sessions = server stores session locally. Avoid for new systems — use Redis for shared session state.

Amazon SDE II Interview Prep | System Design | Load Balancer

