# Demo README — ZooKeeper + Python demos (Docker)

This folder contains Dockerized demos that use a real ZooKeeper server and the kazoo client.
The root `docker-compose.yml` brings up:
- `zookeeper` — real ZooKeeper server (image: `zookeeper:3.8`)
- `demo-leader-1/2/3` — three Python containers that participate in a kazoo `Election`
- `demo-lock-1/2/3` — three Python containers that try to acquire a kazoo `Lock`

Prerequisites
- Docker and Docker Compose (or CLI v2 `docker compose`) installed on your machine

How to build and run

From the project root (`/home/harsh/Documents/DC`):

```bash
# Build images and start the cluster (foreground)
docker compose up --build

# Or run detached
docker compose up -d --build

# Follow logs for everything
docker compose logs --follow

# Follow only leader containers
docker compose logs demo-leader-1 demo-leader-2 demo-leader-3 --follow

# Follow only lock containers
docker compose logs demo-lock-1 demo-lock-2 demo-lock-3 --follow
```

Notes:
- The demo image is built from `demo/Dockerfile` and installs the `kazoo` client.
- Leader containers run `zk_leader_election.py` by default. Lock containers run `zk_distributed_lock.py`.
- The ZK client connects to `zookeeper:2181` inside the compose network (environment `ZK_HOSTS=zookeeper:2181`).

Inspecting znode state using `zkCli.sh`

You can inspect ZooKeeper znodes directly using the CLI included in the ZooKeeper image. Run the CLI inside the running zookeeper container:

```bash
# Exec into the zookeeper container and start the CLI
docker exec -it dc_zookeeper /bin/bash

# Inside the container run (example):
/bin/zkCli.sh -server 127.0.0.1:2181

# Common commands inside zkCli:
# List the children of the root
ls /

# List election ephemeral sequential nodes created by kazoo's Election recipe
ls /election-demo

# List lock recipe nodes
ls /lock-demo

# Get the data of a node (replace with actual node name)
get /election-demo/node-0000000001

# Stat a znode
stat /election-demo/node-0000000001

# Exit zkCli
quit
```

What to expect
- Leader election (`/election-demo`) — each demo leader client creates an ephemeral sequential znode under `/election-demo`. The smallest sequence is the leader. Watch logs for messages like:
  - `[LEADER] node-2 is now the leader!`
- Distributed lock (`/lock-demo`) — kazoo's `Lock` recipe creates ephemeral sequential nodes under `/lock-demo`; one client acquires the lock at a time. Watch lock container logs for acquisition/release messages.

Force a leader failover
- Stop the current leader container: this will close its ZooKeeper session and remove its ephemeral znode. A new leader will be elected automatically.

```bash
# Example: stop leader container 1
docker compose stop demo-leader-1

# Check logs; another demo-leader container should announce leadership
docker compose logs demo-leader-2 --follow
```

Tear down

```bash
docker compose down --volumes --remove-orphans
```

Troubleshooting
- If containers show `ConnectionRefusedError` or cannot reach `zookeeper:2181`, make sure the `zookeeper` service is healthy and `docker compose ps` shows it as up.
- If `zkCli.sh` is not at `/bin/zkCli.sh` in your zookeeper image, locate it with `find / -name zkCli.sh` inside the container.

Next steps
- If you want, I can:
  - Add a small `docker-compose.demo.yml` that only runs the leaders (faster to test),
  - Add a script that captures and saves logs for a test run, or
  - Modify the local `simple_leader_election.py` to use kazoo `Election` locally (if you later install ZooKeeper on your host).

