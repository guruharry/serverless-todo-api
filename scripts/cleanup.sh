#!/usr/bin/env bash
set -euo pipefail

STACK_NAME="${STACK_NAME:-serverless-todo-api}"

BUCKET=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[?OutputKey=='FrontendBucketName'].OutputValue" \
  --output text 2>/dev/null || true)

if [ -n "${BUCKET:-}" ] && [ "$BUCKET" != "None" ]; then
  echo "Emptying s3://$BUCKET"
  aws s3 rm "s3://$BUCKET" --recursive || true
fi

cd "$(dirname "$0")/../backend"
sam delete --stack-name "$STACK_NAME" --no-prompts
