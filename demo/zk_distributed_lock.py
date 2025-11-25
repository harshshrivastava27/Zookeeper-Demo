"""
zk_distributed_lock.py
Kazoo-based distributed lock demo (requires ZooKeeper).
Reads NODE_ID and ZK_HOSTS from environment.
"""
import os
import time
import random
import socket
from kazoo.client import KazooClient
from kazoo.recipe.lock import Lock

NODE_ID = os.environ.get("NODE_ID") or (socket.gethostname() + "-" + str(time.time()))
ZK_HOSTS = os.environ.get("ZK_HOSTS", "127.0.0.1:2181")

zk = KazooClient(hosts=ZK_HOSTS)
zk.start()

lock = Lock(zk, "/lock-demo")


try:
    print(f"{NODE_ID} attempting to acquire lock via ZK: {ZK_HOSTS}...")
    acquired = False
    wait_count = 0
    while not acquired:
        try:
            acquired = lock.acquire(blocking=False)
            if acquired:
                print(f"[LOCKED] {NODE_ID} acquired the lock!")
                hold = random.randint(3, 8)
                for i in range(hold):
                    time.sleep(1)
                    print(f"[LOCKED] {NODE_ID} holding lock... ({i+1}/{hold})")
                print(f"[LOCKED] {NODE_ID} releasing the lock.")
                lock.release()
            else:
                wait_count += 1
                print(f"[WAITING] {NODE_ID} is waiting for the lock... ({wait_count})")
                time.sleep(1)
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(1)
finally:
    zk.stop()
    zk.close()
