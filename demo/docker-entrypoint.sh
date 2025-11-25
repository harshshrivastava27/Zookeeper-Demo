#!/bin/bash
set -e

# Entry point wrapper: wait for ZooKeeper then exec the passed command
ZK_HOST=${ZK_HOST:-zookeeper}
ZK_PORT=${ZK_PORT:-2181}

if [ -x /app/wait-for-zk.sh ]; then
  echo "entrypoint: waiting for $ZK_HOST:$ZK_PORT"
  /app/wait-for-zk.sh "$ZK_HOST" "$ZK_PORT"
fi

exec "$@"
