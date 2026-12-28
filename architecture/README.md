# Architecture Diagram

The diagram is maintained as Mermaid source below. Export it to `architecture.png`
using the [Mermaid Live Editor](https://mermaid.live) or the VS Code Mermaid
extension, then commit the PNG so the root README renders it.

## Mermaid source

```mermaid
flowchart LR
  U[User Browser] --> CF[CloudFront]
  CF --> S3[S3 Static Frontend - private OAC]
  CF --> APIGW[API Gateway REST API]

  WAF[AWS WAF Regional] -. protects .-> APIGW
  APIGW -->|Cognito JWT authorizer| COG[Amazon Cognito User Pool]
  APIGW --> L[Lambda CRUD Functions]
  L --> DDB[(DynamoDB Todos Table + GSI)]
  L --> XR[AWS X-Ray]
  APIGW --> CW[CloudWatch Logs and Metrics]
  L --> CW
```

## Export steps

1. Open https://mermaid.live.
2. Paste the Mermaid source above.
3. Click **Actions → PNG** and save as `architecture/architecture.png`.
4. Commit the PNG to the repository.
