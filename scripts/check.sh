#!/usr/bin/env bash
set -euo pipefail

echo "==> Running TypeScript typecheck..."
npm run typecheck

echo "==> Running lint (ESLint + ruff)..."
npm run -s lint

echo "==> Running tests..."
npm test

echo "==> All checks passed!"
