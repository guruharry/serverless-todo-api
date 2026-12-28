# Frontend

A minimal single-page app that authenticates with Cognito (Hosted UI, implicit
flow) and calls the API Gateway endpoint with the returned `id_token`.

## Setup

1. Copy `config.example.js` to `config.js`.
2. Fill in the values from the SAM stack outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name serverless-todo-api \
  --query "Stacks[0].Outputs"
