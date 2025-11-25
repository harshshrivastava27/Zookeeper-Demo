"""
zk_leader_election.py
Kazoo-based leader election demo (requires ZooKeeper).
Reads NODE_ID and ZK_HOSTS from environment.
"""
import os
import socket
import time
from kazoo.client import KazooClient
from kazoo.recipe.election import Election

NODE_ID = os.environ.get("NODE_ID") or (socket.gethostname() + "-" + str(time.time()))
ZK_HOSTS = os.environ.get("ZK_HOSTS", "127.0.0.1:2181")

zk = KazooClient(hosts=ZK_HOSTS)
zk.start()


def leader_task():
    print(f"[LEADER] {NODE_ID} is now the leader!")
    try:
        for i in range(30):
            time.sleep(1)
            print(f"[LEADER] {NODE_ID} still leading... ({i+1})")
    except Exception:
        pass
    finally:
        print(f"[LEADER] {NODE_ID} relinquishing leadership")

def follower_task(election):
    # Print follower status every second, showing current leader
    for i in range(30):
        time.sleep(1)
        try:
            leader = election.get_leader()
            if leader:
                leader_id = leader.decode() if isinstance(leader, bytes) else str(leader)
                print(f"[FOLLOWER] {NODE_ID} is following leader {leader_id}... ({i+1})")
            else:
                print(f"[FOLLOWER] {NODE_ID} is waiting for a leader... ({i+1})")
        except Exception:
            print(f"[FOLLOWER] {NODE_ID} error getting leader... ({i+1})")


if __name__ == "__main__":
    election = Election(zk, "/election-demo")
    print(f"{NODE_ID} participating in leader election against ZK hosts: {ZK_HOSTS}")
    # Try to become leader, else act as follower
    is_leader = False
    try:
        election.run(leader_task)
        is_leader = True
    except Exception:
        pass
    if not is_leader:
        follower_task(election)
    zk.stop()
    zk.close()
