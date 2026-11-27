#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "===== TRUSTLINE BANKING SYSTEM ====="

for cmd in node npm; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: $cmd is not installed."
    exit 1
  fi
done

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from template."
  echo "Configure your MySQL credentials and secrets in .env, then run again."
  exit 1
fi

if [ ! -d node_modules ]; then
  echo "Installing Node.js dependencies..."
  npm install
fi

echo "Starting TrustLine..."
if command -v xdg-open >/dev/null 2>&1; then
  (sleep 3; xdg-open http://localhost:3001) >/dev/null 2>&1 &
fi
exec npm start
