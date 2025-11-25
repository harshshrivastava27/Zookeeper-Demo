"""
simple_leader_election.py
Simulates leader election using kazoo (requires running ZooKeeper).
If ZooKeeper is not running, this simulates coordination using files/processes.
"""
import time
import os
import sys
import random
from pathlib import Path

class SimpleLeaderElection:
    """Simulates distributed leader election using local state files."""
    
    def __init__(self, node_id, coordination_dir="/tmp/zk-demo"):
        self.node_id = node_id
        self.coord_dir = Path(coordination_dir)
        self.coord_dir.mkdir(exist_ok=True)
        self.leaders_file = self.coord_dir / "leaders.txt"
        self.is_leader = False
    
    def try_become_leader(self):
        """Try to acquire leadership (simulates ZK election)."""
        # Read current leader
        if self.leaders_file.exists():
            with open(self.leaders_file, "r") as f:
                content = f.read().strip()
                current_leader = content if content else None
        else:
            current_leader = None
        
        # If no leader or leader is dead, become leader
        if not current_leader or current_leader == "DEAD":
            with open(self.leaders_file, "w") as f:
                f.write(self.node_id)
            self.is_leader = True
            print(f"[{self.node_id}] ✓ ELECTED LEADER")
            return True
        else:
            print(f"[{self.node_id}] | Current leader: {current_leader}, waiting...")
            return False
    
    def run_as_leader(self, duration=5):
        """Run leadership task for specified duration."""
        if not self.is_leader:
            return False
        
        print(f"[{self.node_id}] → Starting leader task ({duration}s)...")
        start = time.time()
        
        while time.time() - start < duration:
            print(f"[{self.node_id}] | Leadership active...")
            time.sleep(1)
        
        print(f"[{self.node_id}] ✗ Relinquishing leadership")
        with open(self.leaders_file, "w") as f:
            f.write("DEAD")
        self.is_leader = False
        return True
    
    def participate_in_election(self, max_wait=30):
        """Participate in election loop."""
        start = time.time()
        while time.time() - start < max_wait:
            self.try_become_leader()
            if self.is_leader:
                self.run_as_leader(duration=3)
            else:
                time.sleep(random.uniform(0.5, 2))

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 simple_leader_election.py <node_id> [duration_seconds]")
        print("Example: python3 simple_leader_election.py node-1 15")
        sys.exit(1)
    
    node_id = sys.argv[1]
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    
    print(f"\n=== Leader Election Demo (Node: {node_id}) ===")
    election = SimpleLeaderElection(node_id)
    election.participate_in_election(max_wait=duration)
    print(f"[{node_id}] ✓ Demo complete\n")

if __name__ == "__main__":
    main()
