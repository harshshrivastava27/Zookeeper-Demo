"""
simple_distributed_lock.py
Simulates distributed locking using kazoo (requires running ZooKeeper).
If ZooKeeper is not running, this simulates lock coordination using files.
"""
import time
import sys
import os
import random
from pathlib import Path

class SimpleDistributedLock:
    """Simulates distributed lock using local files."""
    
    def __init__(self, lock_id, coordination_dir="/tmp/zk-demo"):
        self.lock_id = lock_id
        self.coord_dir = Path(coordination_dir)
        self.coord_dir.mkdir(exist_ok=True)
        self.lock_file = self.coord_dir / "lock.txt"
        self.lock_queue_dir = self.coord_dir / "lock_queue"
        self.lock_queue_dir.mkdir(exist_ok=True)
    
    def acquire_lock(self, timeout=10):
        """Acquire the distributed lock."""
        print(f"[{self.lock_id}] → Attempting to acquire lock...")
        start = time.time()
        
        while time.time() - start < timeout:
            # Try to create lock file (atomic-like operation)
            if not self.lock_file.exists():
                with open(self.lock_file, "w") as f:
                    f.write(self.lock_id)
                print(f"[{self.lock_id}] ✓ LOCK ACQUIRED")
                return True
            else:
                # Lock held by someone else
                with open(self.lock_file, "r") as f:
                    holder = f.read().strip()
                print(f"[{self.lock_id}] | Lock held by {holder}, waiting...")
                time.sleep(random.uniform(0.2, 0.8))
        
        print(f"[{self.lock_id}] ✗ Failed to acquire lock (timeout)")
        return False
    
    def release_lock(self):
        """Release the distributed lock."""
        if self.lock_file.exists():
            self.lock_file.unlink()
            print(f"[{self.lock_id}] ✓ Lock released")
        else:
            print(f"[{self.lock_id}] | No lock to release")
    
    def critical_section(self, duration=3):
        """Execute critical section (protected by lock)."""
        if self.acquire_lock():
            try:
                print(f"[{self.lock_id}] → Entering critical section ({duration}s)...")
                for i in range(duration):
                    print(f"[{self.lock_id}] | Working in critical section... ({i+1}/{duration})")
                    time.sleep(1)
                print(f"[{self.lock_id}] → Exiting critical section")
            finally:
                self.release_lock()
        else:
            print(f"[{self.lock_id}] ✗ Could not enter critical section")

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 simple_distributed_lock.py <lock_id>")
        print("Example: python3 simple_distributed_lock.py proc-1")
        print("\nRun multiple instances in parallel to see lock competition.")
        sys.exit(1)
    
    lock_id = sys.argv[1]
    
    print(f"\n=== Distributed Lock Demo (Process: {lock_id}) ===")
    lock = SimpleDistributedLock(lock_id)
    lock.critical_section(duration=3)
    print(f"[{lock_id}] ✓ Demo complete\n")

if __name__ == "__main__":
    main()
