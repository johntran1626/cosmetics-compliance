#!/usr/bin/env bash
set -euo pipefail

echo "==> Running TypeScript typecheck..."
npm run typecheck

echo "==> Running tests..."
npm test

echo "==> All checks passed!"
