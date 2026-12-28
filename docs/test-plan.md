# Test Plan

## 1. Unit tests (Lambda)

For each handler, test with a mocked DynamoDB table. Suggested cases:

- `create_todo`: missing title → 400; invalid status → 400; happy path → 201.
- `list_todos`: default query by userId; `?status=done` uses GSI.
- `get_todo`: not found → 404; wrong user → 404.
- `update_todo`: no fields → 400; not found → 404; happy path → 200.
- `delete_todo`: not found → 404; happy path → 204.

## 2. Integration tests (curl)

Get an ID token:

```bash
aws cognito-idp initiate-auth \
  --auth-flow USER_PASSWORD_AUTH \
  --client-id <ClientId> \
  --auth-parameters USERNAME=<email>,PASSWORD=<password> \
  --query "AuthenticationResult.IdToken" --output text
