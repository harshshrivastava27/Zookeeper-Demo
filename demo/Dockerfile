FROM python:3.12-slim

WORKDIR /app

# Install runtime deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libkrb5-dev \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY zk_leader_election.py zk_distributed_lock.py wait-for-zk.sh /app/

COPY docker-entrypoint.sh /app/
RUN chmod +x /app/docker-entrypoint.sh

# default command runs leader script; compose overrides via environment
ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["/bin/bash","-c","python3 zk_leader_election.py"]
