#!/usr/bin/env bash
set -euo pipefail

STACK_NAME="${STACK_NAME:-serverless-todo-api}"
FRONTEND_URL="${FRONTEND_URL:-http://localhost:3000}"

cd "$(dirname "$0")/../backend"

sam build
sam deploy \
  --stack-name "$STACK_NAME" \
  --parameter-overrides "FrontendUrl=${FRONTEND_URL}" \
  --capabilities CAPABILITY_IAM \
  --resolve-s3 \
  --no-confirm-changeset

echo
echo "Stack outputs:"
aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs" \
  --output table
