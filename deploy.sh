#!/bin/bash
set -e

SERVER_IMAGE="bootsybrackers/puzzleparty-server"
VPS_USER="administrator"
VPS_HOST="slamdunkinteractive.com"

# The server containers publish no ports: they sit on this Docker network with the Caddy
# container, which terminates HTTPS and proxies to them by container name
# (reverse_proxy puzzleparty-server-prod:8081 / puzzleparty-server-stage:8081). Nothing reaches
# them over plain HTTP from outside. Caddy must be on this network
# (docker network connect puzzleparty <caddy container>) before a deploy.
DOCKER_NETWORK="puzzleparty"

# Usage: ./deploy.sh <env> <version>
ENV=$1
VERSION=$2

if [ -z "$ENV" ] || [ -z "$VERSION" ]; then
  echo "Error: Missing arguments."
  echo "Usage: ./deploy.sh <env> <version>"
  echo "  e.g. ./deploy.sh stage 1.0.3"
  echo "  e.g. ./deploy.sh prod 1.0.3"
  exit 1
fi

TAG="v$VERSION"

if [ "$ENV" = "prod" ]; then
  SERVER_CONTAINER="puzzleparty-server-prod"
  SERVER_DB="PuzzleParty"
  SERVER_URL="https://pp.slamdunkinteractive.com"
elif [ "$ENV" = "stage" ]; then
  SERVER_CONTAINER="puzzleparty-server-stage"
  SERVER_DB="PuzzleParty-Stage"
  SERVER_URL="https://stage.pp.slamdunkinteractive.com"
else
  echo "Error: Unknown environment '$ENV'. Use 'prod' or 'stage'."
  exit 1
fi

if [ -z "$MONGODB_CONNECTION_STRING" ]; then
  echo "Error: MONGODB_CONNECTION_STRING environment variable is not set."
  exit 1
fi

# Extra confirmation for prod
if [ "$ENV" = "prod" ]; then
  read -p "==> You are deploying $TAG to PRODUCTION. Are you sure? (yes/no): " CONFIRM
  if [ "$CONFIRM" != "yes" ]; then
    echo "Aborted."
    exit 1
  fi
fi

echo "==> Deploying $TAG to $ENV..."

ssh $VPS_USER@$VPS_HOST << EOF

  echo "--- Deploying server ---"
  sudo docker network inspect $DOCKER_NETWORK >/dev/null 2>&1 || sudo docker network create $DOCKER_NETWORK
  sudo docker pull $SERVER_IMAGE:$TAG
  sudo docker stop $SERVER_CONTAINER || true
  sudo docker rm $SERVER_CONTAINER || true
  sudo docker run -d --name $SERVER_CONTAINER \
    --restart unless-stopped \
    --network $DOCKER_NETWORK \
    -e MongoDB__ConnectionString="$MONGODB_CONNECTION_STRING" \
    -e MongoDB__DatabaseName="$SERVER_DB" \
    -e APP_VERSION="$TAG" \
    $SERVER_IMAGE:$TAG
  echo "Server live at $SERVER_URL"

  echo "Cleaning up old images..."
  sudo docker image prune -f

EOF

echo "==> Done!"
