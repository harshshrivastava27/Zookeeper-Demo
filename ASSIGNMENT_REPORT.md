# Distributed Computing — Assignment 1 & 2

**Name:** Harsh Kumar Shrivastava  
**Roll No:** 2025H1030133G  
**Subject:** Distributed Computing  
**Deliverable:** Assignment 1 & 2 — ZooKeeper coordination demo + report

---

## Abstract
This document describes the steps taken to set up Apache ZooKeeper as a coordination service and demonstrates two coordination patterns implemented in Python using the `kazoo` library: (1) leader election and (2) distributed locks. The demo runs inside Docker Compose and includes small Python clients that show how processes coordinate through ZooKeeper.

---

## Objectives
- Install and configure a local ZooKeeper instance for development/testing.
- Implement and demonstrate leader election using the kazoo `Election` recipe.
- Implement and demonstrate distributed locks using the kazoo `Lock` recipe.
- Provide reproducible instructions, explanation of design choices, and troubleshooting notes.

---

## Environment & Tools
- Host OS: Linux
- Docker & Docker Compose (used to run ZooKeeper and demo clients)
- Python 3.12 (used by demo clients)
- Python package: `kazoo==2.10.0`
- Files are located in the workspace root `/home/harsh/Documents/DC/` and demo-specific code in `/home/harsh/Documents/DC/demo/`.

Key files and directories created for the assignment:
- `docker-compose.yml` — Compose file launching ZooKeeper and demo containers
- `demo/Dockerfile` — Demo image that contains Python scripts and entrypoint
- `demo/zk_leader_election.py` — Leader election client using kazoo `Election`
- `demo/zk_distributed_lock.py` — Distributed lock client using kazoo `Lock`
- `demo/wait-for-zk.sh` — Simple TCP wait script used by containers to avoid race conditions
- `demo/docker-entrypoint.sh` — Entrypoint that waits for ZooKeeper then runs container command
- `demo/zoo.cfg` — Minimal ZooKeeper config (mounted into the container)
- `demo/logback.xml` — Custom logback configuration to reduce ZooKeeper noise in logs
- `requirements.txt` — Project dependencies (`kazoo`)
- Simulation scripts (kept for reference): `simple_leader_election.py`, `simple_distributed_lock.py`

---

## High-level architecture
- A single ZooKeeper server runs as a Docker container (standalone mode for the demo).
- Multiple demo containers run Python clients that either participate in leader election or compete for a distributed lock.
- Clients talk to ZooKeeper via `zookeeper:2181` on the compose network. The demo image contains an entrypoint which waits for ZooKeeper to accept TCP connections before starting the client application, preventing start-time race conditions.

---

## Installation and Setup (reproducible steps)
Prerequisites: Docker and Docker Compose installed on the host.

1. Clone or open the project workspace (here assumed at `/home/harsh/Documents/DC`).
2. Ensure dependencies are available in `demo/requirements.txt` (kazoo).
3. Build and run the demo using Docker Compose (recommended full run):

```bash
cd /home/harsh/Documents/DC
sudo docker compose up --build
```

- For a minimal run (ZooKeeper + one leader + one lock):

```bash
sudo docker compose up --build zookeeper demo-leader-1 demo-lock-1
```

4. View logs (in another terminal):

```bash
sudo docker compose logs -f
# Or tail a specific service
sudo docker compose logs -f demo-leader-1
```

5. Force leader failover to observe re-election:
- In a separate terminal list containers: `sudo docker ps`
- Stop the leader container, e.g. `sudo docker stop <leader-container-id>`; remaining nodes will re-elect a leader.

---

## Implementation details
### Leader election (`demo/zk_leader_election.py`)
- Uses kazoo `Election(zk, '/election-demo')`.
- When a client calls `election.run(leader_task)`, kazoo creates ephemeral sequential znodes under `/election-demo` and the lowest sequence participant becomes leader.
- The leader performs periodic work (simulated by sleep + status prints) then relinquishes leadership by exiting `leader_task`.
- Non-leader clients act as followers — the script now prints `[FOLLOWER]` lines every second showing the current leader. This provides continuous, easy-to-read feedback in the terminal.

Why ephemeral sequential znodes?
- Ephemeral ensures nodes representing a participant disappear when the participant disconnects, triggering re-election automatically.
- Sequential assigned ordering makes it trivial to pick a leader (lowest sequence number).

### Distributed lock (`demo/zk_distributed_lock.py`)
- Uses kazoo `Lock(zk, '/lock-demo')`.
- Each client repeatedly attempts a non-blocking `lock.acquire(blocking=False)`; if it fails it prints `[WAITING] proc-X is waiting for the lock...` once per second until it acquires the lock.
- When acquired, it prints `[LOCKED]` and holds the lock for a short randomized duration, then releases it.

Why this approach?
- Using kazoo's recipe ensures clients are ordered and safely coordinate using ZooKeeper primitives.
- The visible `[WAITING]` messages make contention explicit in logs and are useful for demonstrative/educational runs.

---

## Robustness and Troubleshooting
Common issues encountered and fixes applied while preparing the demo:

- Race conditions at startup: demo containers tried connecting to ZooKeeper before it was accepting connections. Fix: added `/app/wait-for-zk.sh` and `docker-entrypoint.sh` to wait for TCP connectability before starting the client.

- Docker DNS/network issues: Compose services must be on the same network to resolve `zookeeper`. The `docker-compose.yml` declares a `dc_net` network and attaches all demo services to it.

- Host port in use (2181): If the host already has a process bound to 2181, Compose may fail to start ZooKeeper. Options:
  - Stop the host process listening on 2181, or
  - Change the `ports:` mapping in `docker-compose.yml` to avoid collision (e.g., `2182:2181`), or
  - Run internal-only (no `ports` mapping) and only use the internal compose network.

- Noisy server logs: ZooKeeper logs many informational messages. To reduce noise for the demo, a `demo/logback.xml` with logging level WARN is mounted into `/conf/logback.xml` inside the container.

- Missing files during image build: `COPY requirements.txt /app/` required `requirements.txt` to be present inside `demo/`; it was copied there to fix image builds.

---

## How the demo output looks (examples)
Leader election example (clean output produced by the clients):

```
node-1 participating in leader election against ZK hosts: zookeeper:2181
[LEADER] node-1 is now the leader!
[LEADER] node-1 still leading... (1)
[LEADER] node-1 still leading... (2)
[LEADER] node-1 relinquishing leadership
[LEADER] node-2 is now the leader!
[FOLLOWER] node-1 is following leader node-2... (1)
```

Distributed lock example (clean output):

```
proc-1 attempting to acquire lock via ZK: zookeeper:2181...
[LOCKED] proc-1 acquired the lock!
[LOCKED] proc-1 holding lock... (1/4)
[WAITING] proc-2 is waiting for the lock... (1)
[WAITING] proc-3 is waiting for the lock... (1)
[LOCKED] proc-1 releasing the lock.
[LOCKED] proc-2 acquired the lock!
```

These messages were added to make the demonstration clear for classroom submission and grading.

---

## Commands summary (quick reference)
- Build and start full demo:
```bash
sudo docker compose up --build
```

- Start a minimal demo (zookeeper + one leader + one lock):
```bash
sudo docker compose up --build zookeeper demo-leader-1 demo-lock-1
```

- View logs:
```bash
sudo docker compose logs -f
# Or for a single service
sudo docker compose logs -f demo-leader-1
```

- Force leader failover (example):
```bash
# find leader container:
sudo docker ps
# stop it
sudo docker stop <container-id>
# other nodes will automatically re-elect
```



---

## Conclusion
This assignment demonstrates a compact, reproducible ZooKeeper-based coordination setup using Docker Compose and Python (`kazoo`). The leader election and distributed lock recipes are implemented and instrumented for clear classroom demonstration. The repo provides run instructions, troubleshooting details, and a quiet logging configuration for easier inspection of the demo output.


---

**Prepared by:** Harsh Kumar Shrivastava — Roll No: 2025H1030133G  
Date: November 20, 2025
