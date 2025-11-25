#!/bin/bash
# wait-for-zk.sh - wait until zookeeper:2181 is accepting TCP connections
HOST=${1:-zookeeper}
PORT=${2:-2181}

echo "Waiting for $HOST:$PORT..."
for i in {1..60}; do
  if bash -c "</dev/tcp/$HOST/$PORT" 2>/dev/null; then
    echo "$HOST:$PORT is available"
    exit 0
  fi
  sleep 1
done

echo "Timeout waiting for $HOST:$PORT"
exit 1
