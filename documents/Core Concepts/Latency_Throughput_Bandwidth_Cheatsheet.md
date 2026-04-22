Latency, Throughput & Bandwidth

Amazon SDE II — System Design Cheat Sheet [System Design]

THE THREE CONCEPTS AT A GLANCE

| Latency | Throughput | Bandwidth |
| --- | --- | --- |
| Time for ONE request to travel from source to destination and back | Amount of work completed per unit of time | Maximum rate at which data CAN be transferred |
| Measures: DELAY | Measures: VOLUME | Measures: CAPACITY |
| Unit: milliseconds (ms) | Unit: RPS / TPS / MB/s | Unit: bps, Mbps, Gbps |
| Highway: time for ONE car to travel A → B | Highway: cars passing through per hour | Highway: number of lanes available |

Key insight These move INDEPENDENTLY. High bandwidth ≠ low latency. 4-lane highway with an accident: high bandwidth, low throughput, high latency.

LATENCY — DEEP DIVE

Components of Latency (total = sum of all)

| Component | What causes it | Example |
| --- | --- | --- |
| Propagation delay | Time for signal to travel through medium. Speed of light in fiber = ~200,000 km/s. | Cross-Atlantic (6,000 km) = ~30ms min |
| Transmission delay | Time to push bits onto the wire. Depends on packet size + link bandwidth. | Large file on slow link |
| Processing delay | Time for routers, LBs, servers to process packets. | Complex query = high processing time |
| Queuing delay | Time waiting in buffers when components are busy. | Spiky traffic causes queue buildup |

Measuring Latency — Always Use Percentiles, NOT Average

| Metric | Meaning | Why it matters |
| --- | --- | --- |
| p50 (median) | 50% of requests are faster than this | "Typical" user experience |
| p95 | 95% of requests are faster than this | Catches most slow outliers. Good SLA target. |
| p99 | 99% of requests are faster than this | 1 in 100 users hits this. Critical for high-traffic systems. |
| p99.9 | 99.9% of requests are faster than this | 1 in 1,000 users. SDE II interviews often ask about this. |

Trap 10ms average with p99 of 500ms means 1% of users experience terrible performance. Average HIDES outliers. Always quote percentiles.

| What Increases Latency | How to Reduce Latency |
| --- | --- |
| Geographic distance (propagation) | CDN — serve from edge nodes closer to users |
| Network congestion (queuing delay) | Caching — eliminate round trips at multiple layers |
| High server load (processing delay) | Connection pooling — avoid repeated setup cost |
| Slow DB queries | DB optimization — indexes, query tuning |
| DNS resolution (cold requests) | Geographic distribution — deploy servers near users |
| TLS handshake (+1-2 round trips) | HTTP/2, HTTP/3 (QUIC) — multiplexing + 0-RTT |

THROUGHPUT — DEEP DIVE

Bandwidth vs Throughput — Not the Same

|  | Bandwidth | Throughput |
| --- | --- | --- |
| Definition | Maximum POSSIBLE data transfer rate | Actual ACHIEVED transfer rate |
| Example | 1 Gbps network link | 600 Mbps actual transfer |
| Relationship | Ceiling — throughput can NEVER exceed bandwidth | Always lower than bandwidth due to overhead, congestion, inefficiency |

| What Limits Throughput | How to Improve Throughput |
| --- | --- |
| CPU — compute-bound tasks | Horizontal scaling — add more servers |
| Memory — large working sets | Vertical scaling — more CPU/RAM per server |
| I/O — disk or network bound | Async processing — don't block on slow ops |
| Connections — connection limits | Batching — process multiple items together |
| Contention — locks, shared state | Caching — reduce work by reusing results |
| Slow dependencies | Connection pooling — reuse expensive connections |

Bottleneck law A system is only as fast as its SLOWEST component. Find the bottleneck first — optimising anything else is wasted effort.

Throughput Formulas

| System type | Formula |
| --- | --- |
| Single-threaded | Throughput = 1 / Latency (e.g. 10ms per request = 100 RPS max) |
| Multi-threaded | Throughput = Threads / Latency (e.g. 100 threads, 10ms = 10,000 RPS max) |

BANDWIDTH — DEEP DIVE

Types of Bandwidth

| Type | Description | Typical value |
| --- | --- | --- |
| Network bandwidth | Capacity of network links | 1 Gbps Ethernet, 100 Gbps DC links |
| Memory bandwidth | Rate of data transfer to/from RAM | DDR4: ~25 GB/s |
| Disk bandwidth | Read/write speed of storage | SSD: ~500 MB/s, NVMe: ~3.5 GB/s |
| Bus bandwidth | Internal data transfer rate | PCIe 4.0: ~64 GB/s |

Bandwidth-Delay Product (BDP) data in-flight at any moment

BDP = Bandwidth × RTT → how much data can be in-flight simultaneously

| Bandwidth | Latency (RTT) | BDP (data in-flight) |
| --- | --- | --- |
| 1 Gbps = 125 MB/s | 100ms (coast-to-coast US) | 125 MB/s × 0.1s = 12.5 MB |

Practical impact If your TCP window size < BDP, you won't fully utilise available bandwidth. This is why large file transfers over long-distance links underperform.

WHEN EACH METRIC MATTERS MOST

| Scenario | Latency critical? | Throughput critical? | Bandwidth critical? |
| --- | --- | --- | --- |
| Real-time chat | YES — sub-100ms feel | Medium | Low |
| Video streaming | Medium — buffering hides | Medium | YES — HD needs 25+ Mbps |
| High-freq trading | YES — microseconds matter | YES — max trades/sec | Low |
| Bulk file transfer | Low | Medium | YES — maximize pipe |
| REST API / web server | YES — user response time | YES — RPS capacity | Low |
| ML model inference | YES — prediction latency | YES — requests/sec | Medium (model size) |
| DB replication | Low | YES — keep up with writes | YES — large payloads |

QUICK RECALL — 6 RULES

01 Latency = delay (ms). Throughput = volume (RPS). Bandwidth = capacity (Gbps). They measure DIFFERENT things.

02 Always quote p99, not average. Average hides outliers. p99 shows worst-case 1% of users.

03 Throughput can NEVER exceed bandwidth. But throughput is almost always lower due to overhead and contention.

04 Bottleneck law: system speed = slowest component. Find and fix the bottleneck first. Everything else is noise.

05 BDP = Bandwidth × RTT. If TCP window < BDP, you waste bandwidth on long-distance transfers.

06 Single-threaded throughput = 1 / Latency. Multi-threaded = Threads / Latency. Know these formulas.

Amazon SDE II Interview Prep | System Design | Latency, Throughput & Bandwidth

