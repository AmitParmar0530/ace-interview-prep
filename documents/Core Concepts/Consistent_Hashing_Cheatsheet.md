Consistent Hashing

Amazon SDE II — System Design Cheat Sheet [System Design]

CORE CONCEPT

Consistent hashing ensures that when servers are added or removed, only k/n keys are reassigned (k = total keys, n = total nodes). Traditional hashing remaps almost everything on topology change.

THE PROBLEM WITH TRADITIONAL HASHING (HASH(KEY) % N)

Why mod-N hashing breaks on scale change

→ Add 1 server: N becomes N+1 → almost EVERY key maps to a different server

→ Remove 1 server: N becomes N-1 → same catastrophic remapping

→ Consequences: session loss, cache invalidation, DB overload, potential downtime

Key problem Adding just 1 server to a 3-server cluster forces ~75% of keys to remap. At 10,000 RPS this is catastrophic.

HOW CONSISTENT HASHING WORKS

Step 1: The Hash Ring

→ Use a large, fixed hash space: 0 to 2³² − 1 (circular)

→ Both SERVERS and KEYS are hashed onto this ring using the same hash function

→ Ring wraps around: after max value it goes back to 0

Step 2: Clockwise Lookup Rule

→ To find which server owns a key: start at key's ring position, walk CLOCKWISE

→ The FIRST server you hit clockwise owns that key

→ If no server found clockwise, WRAP AROUND to the first server on the ring

Step 3: Adding a Server — Minimal Disruption

→ New server placed at its hashed position on the ring

→ Only keys between the PREVIOUS server and the NEW server's position are affected

→ All other keys remain unchanged — their clockwise path still hits the same server

→ On average, only 1/N of all keys move when adding 1 server to an N-server cluster

Guarantee Adding/removing 1 server moves exactly 1/N of keys on average. N=4 servers → only 25% of keys reassign, not 75%+.

VIRTUAL NODES — SOLVING UNEVEN DISTRIBUTION

Basic consistent hashing can cluster servers together on the ring, creating hot spots. Virtual nodes fix this by giving each physical server multiple ring positions.

| Without Virtual Nodes | With Virtual Nodes |
| --- | --- |
| Each server = 1 ring position | Each server = 100–200 ring positions |
| Uneven distribution: one server might handle 60% of keys | Even distribution: each server handles ~1/N of keys |
| If S1 fails, ALL its keys pile onto its nearest neighbour | If S1 fails, its keys spread evenly across all remaining servers |
| Hot spots common on small clusters | Used by Cassandra, DynamoDB, Redis Cluster in production |

JAVA IMPLEMENTATION — KEY COMPONENTS

Data Structures

| Field | Type | Purpose |
| --- | --- | --- |
| ring | TreeMap<Long, String> | Sorted map: ring position → server name. O(log N) clockwise lookup via ceilingEntry() |
| virtualNodes | int (default 150) | Number of positions per physical server. Higher = more even distribution |
| servers | Set<String> | Tracks active physical servers for removal |

Key Methods

| Method | Complexity | What it does |
| --- | --- | --- |
| addServer(server) | O(V log N) | Hashes server name V times (server#0, server#1...). Inserts each into TreeMap. |
| removeServer(server) | O(V log N) | Removes all V virtual node positions for that server from TreeMap. |
| getServer(key) | O(log N) | Hashes key. Calls ceilingEntry(hash) to find next clockwise server. Wraps if null. |
| hash(key) | O(1) | MD5 of key string, converted to unsigned long. Fits in 0–2³²−1 space. |

Core Logic Walkthrough

// TreeMap keeps positions SORTED — core data structure

TreeMap<Long, String> ring = new TreeMap<>();

// addServer — creates 150 positions per server

void addServer(String server) {

for (int i = 0; i < virtualNodes; i++) {

long pos = hash(server + "#" + i);

ring.put(pos, server); // O(log N)

}

}

// getServer — clockwise lookup in O(log N)

String getServer(String key) {

long pos = hash(key);

Map.Entry<Long,String> e = ring.ceilingEntry(pos); // next clockwise

if (e == null) e = ring.firstEntry(); // wrap around

return e.getValue();

}

Why TreeMap? ceilingEntry(pos) returns the first key >= pos in O(log N). This IS the clockwise walk. With 3 servers x 150 vnodes = 450 entries, lookup = ~9 comparisons.

PRODUCTION USAGE

| System | How they use consistent hashing | Key detail |
| --- | --- | --- |
| Cassandra | Partitions data across nodes. Each node owns a token range on the ring. | Murmur3 hash function. VNodes enabled by default. |
| DynamoDB | Virtual nodes with automatic rebalancing when nodes join/leave. | Popularised consistent hashing via the Dynamo paper (2007). |
| Redis Cluster | 16,384 fixed hash slots distributed across nodes. | Same concept — slots are virtual nodes. Slot = hash(key) % 16384. |
| Memcached | Client-side consistent hashing to pick which cache node to hit. | libmemcached implements this in the client library. |
| Nginx/HAProxy | Consistent hash load balancing for sticky sessions. | Same client always hits same backend without session storage. |

TRADITIONAL HASHING VS CONSISTENT HASHING

| Property | Traditional hash(key) % N | Consistent Hashing |
| --- | --- | --- |
| Keys remapped on add | ~(N-1)/N of all keys − catastrophic | Only 1/N of all keys − minimal |
| Keys remapped on remove | ~(N-1)/N of all keys − catastrophic | Only 1/N of all keys − minimal |
| Load distribution | Perfectly even (when N is stable) | Uneven without virtual nodes; even with VNodes |
| Implementation | Trivially simple | Moderate complexity (TreeMap + VNodes) |
| Dynamic scaling | Extremely disruptive | Designed for dynamic environments |
| Used in production | Static, fixed-size clusters only | Cassandra, DynamoDB, Redis Cluster |

QUICK RECALL — 6 RULES

01 Problem: hash(key) % N remaps ~(N-1)/N keys when N changes. Catastrophic for caches and sessions.

02 Solution: ring + clockwise walk. Both servers AND keys hash onto 0–2³²−1. Walk clockwise to find owner.

03 Adding 1 server: only keys between previous server and new server move. All others unchanged.

04 Virtual nodes: each server = 100–200 ring positions. Prevents hot spots. Spreads failed node's keys evenly.

05 TreeMap is the key data structure. ceilingEntry(hash) = O(log N) clockwise walk. Wrap on null.

06 DynamoDB paper (2007) popularised this. Cassandra, Redis Cluster, Memcached all use it today.

Amazon SDE II Interview Prep | System Design | Consistent Hashing

