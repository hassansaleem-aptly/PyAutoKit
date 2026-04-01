#!/usr/bin/env bash
# =============================================================
# PyAutoKit — Run all automation jobs once (no scheduler)
# Author: Hassan Saleem (github.com/hassansaleem-aptly)
#
# Usage: bash scripts/run_all_jobs.sh
# =============================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$SCRIPT_DIR/.."

cd "$ROOT"

# Load .env if it exists
if [[ -f .env ]]; then
  set -o allexport
  source .env
  set +o allexport
fi

echo "🤖 PyAutoKit — running all jobs"
echo "================================"

# Email sort
if [[ -n "${EMAIL_ADDRESS:-}" ]]; then
  echo ""
  echo "📧  Email sort…"
  pak email-sort --config config/email_config.json || echo "  ⚠ email-sort failed (check config)"
else
  echo "⚠  Skipping email-sort — EMAIL_ADDRESS not set"
fi

# Notion sync
if [[ -n "${NOTION_API_KEY:-}" ]]; then
  echo ""
  echo "🗃️   Notion sync…"
  pak notion-sync || echo "  ⚠ notion-sync failed (check credentials)"
else
  echo "⚠  Skipping notion-sync — NOTION_API_KEY not set"
fi

echo ""
echo "✅  Done."
