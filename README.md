# Serverless Todo API — AWS SAA Graduation Project

## 1. Overview
A serverless REST API for managing personal to-do items. Users sign up and sign in with Amazon Cognito. The frontend is hosted on S3 + CloudFront. API Gateway validates Cognito JWT tokens and routes requests to Lambda functions that read/write DynamoDB.

## 2. Architecture
<img width="4723" height="1369" alt="diagram" src="https://github.com/user-attachments/assets/a3f7d3a7-4bfa-4b7c-bcd4-0164e5384b2c" />


### Request flow
1. User opens the S3-hosted frontend through CloudFront.
2. Frontend authenticates with Cognito Hosted UI using Authorization Code + PKCE.
3. Frontend calls API Gateway with `Authorization: Bearer <ID_TOKEN>`.
4. API Gateway validates the JWT with the Cognito authorizer.
5. Lambda performs CRUD operations on DynamoDB.
6. X-Ray traces the request; CloudWatch records logs and metrics.
7. WAF protects the API stage from common attacks and abusive request rates.

## 3. AWS Services Used
- Amazon Cognito User Pool — sign-up/sign-in, JWT issuance
- API Gateway REST API — routing, Cognito authorizer, usage plans, caching
- AWS Lambda — CRUD handlers
- Amazon DynamoDB — Todos table with on-demand capacity
- AWS WAF — managed rule sets + rate-based rule
- Amazon CloudFront — static frontend delivery and optional API edge
- Amazon S3 — private frontend bucket with OAC
- AWS X-Ray — distributed tracing
- CloudWatch — logs, metrics, alarms

## 4. API Endpoints
| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/health` | None | Health check / cache demo |
| POST | `/todos` | Cognito JWT | Create todo |
| GET | `/todos` | Cognito JWT | List current user's todos |
| GET | `/todos/{id}` | Cognito JWT | Get one todo |
| PUT | `/todos/{id}` | Cognito JWT | Update todo |
| DELETE | `/todos/{id}` | Cognito JWT | Delete todo |

## 5. DynamoDB Data Model
Table: `Todos`

- Partition key: `userId` — string, value from Cognito `sub`
- Sort key: `todoId` — string, UUID
- Attributes: `title`, `description`, `status`, `dueDate`, `createdAt`, `updatedAt`
- GSI: `status-index`
  - Partition key: `gsi1pk` = `USER#<sub>#STATUS#<status>`
  - Sort key: `gsi1sk` = `dueDate`
- Billing mode: `PAY_PER_REQUEST`
- Optional: DynamoDB Streams enabled for downstream events

## 6. Security
- Cognito App Client has no client secret; SPA uses Authorization Code + PKCE.
- API Gateway uses Cognito User Pool authorizer.
- Lambda IAM role has least privilege: only required DynamoDB actions on the `Todos` table ARN, plus X-Ray write permissions.
- WAF attached to API Gateway stage:
  - `AWSManagedRulesCommonRuleSet`
  - `AWSManagedRulesKnownBadInputsRuleSet`
  - Rate-based rule: 100 requests per 5 minutes per IP
- No secrets in Git. Use environment variables and IAM roles.
- S3 frontend bucket is private; CloudFront uses OAC.

## 7. Deployment
### Backend
```bash
cd backend
sam build
sam deploy --guided
```

### Frontend
```bash
cd frontend
npm install
npm run build
aws s3 sync dist/ s3://<FRONTEND_BUCKET> --delete
```

## 8. Testing
- Unit tests for Lambda handlers with mocked DynamoDB.
- Integration test with Cognito token:
```bash
curl -H "Authorization: Bearer $ID_TOKEN" https://<api-id>.execute-api.<region>.amazonaws.com/prod/todos
```
- WAF test: send rapid requests and confirm rate-based rule blocks.
- X-Ray screenshot showing API Gateway → Lambda → DynamoDB trace.
- CloudWatch screenshot showing logs and metrics.

## 9. Monitoring
- API Gateway 4XX/5XX alarms
- Lambda errors and throttles alarms
- DynamoDB throttles alarm
- X-Ray service map screenshot

## 10. Cost and Cleanup
This project is serverless and low cost, but WAF, API Gateway caching, and CloudFront have fixed costs. Delete the SAM stack and empty the S3 bucket after recording the demo.

```bash
sam delete
aws s3 rm s3://<FRONTEND_BUCKET> --recursive
```



## 11. Lessons Learned
- Cognito JWT authorization with API Gateway
- DynamoDB single-table/GSI access patterns
- WAF protection for APIs
- X-Ray tracing across serverless components
- Safe caching decisions for authenticated APIs
