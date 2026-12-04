# 7. Deployment View

## 7.1 Overview

`eu-west-1` is chosen as the default deployment region. This is a design choice, not a constraint — the SAM template is region-agnostic and can be deployed to any AWS region by changing the target region in the pipeline. There is no multi-region failover at MVP. Every resource is defined in the SAM template and deployed through the CI/CD pipeline — no manual console changes are permitted (OC-03). Secrets are stored in SSM Parameter Store, never in source code (OC-04).

![Deployment View](diagrams/deployment.svg)

## 7.2 Deployment Units

| Unit | Service | Configuration | Notes |
|------|---------|---------------|-------|
| **Mars Rover API** | Amazon API Gateway | REST API, regional endpoint, Cognito Authoriser | TLS termination, JWT validation, throttling |
| **Command Lambda** | AWS Lambda | Python 3.12, 128 MB, 10 s timeout | Deployed as a SAM `AWS::Serverless::Function` |
| **Rover Lambda** | AWS Lambda | Python 3.12, 128 MB, 10 s timeout | Deployed as a SAM `AWS::Serverless::Function` |
| **Grid Lambda** | AWS Lambda | Python 3.12, 128 MB, 10 s timeout | Deployed as a SAM `AWS::Serverless::Function` |
| **MarsRover table** | Amazon DynamoDB | Single-table, on-demand billing, `eu-west-1` | PAY_PER_REQUEST; point-in-time recovery enabled |
| **mars-rover-events bus** | Amazon EventBridge | Custom event bus | Receives `RoverMoved` and `ObstacleDetected` |
| **Operators User Pool** | Amazon Cognito | User Pool + App Client | Issues JWTs; JWKS endpoint used by API Gateway |
| **Parameter Store** | AWS SSM Parameter Store | Path prefix `/mars-rover/*` | Provisioned, empty at MVP. Designated store for any secret introduced later (OC-04); no Lambda reads from it at MVP |
| **CloudWatch Alarms** | Amazon CloudWatch | 3 alarms: Lambda errors, Lambda p99 duration, DynamoDB throttles | Defined in the SAM template; trigger SNS notification on breach |
| **Ops SNS Topic** | Amazon SNS | Standard topic | Receives alarm notifications; subscribers configured outside the SAM stack |

## 7.3 Lambda Configuration

Each Lambda function is defined in the SAM template with:

```yaml
MemorySize: 128
Timeout: 10
Runtime: python3.12
Tracing: Active          # AWS X-Ray
Environment:
  Variables:
    TABLE_NAME: !Ref MarsRoverTable
    EVENT_BUS_NAME: !Ref MarsRoverEventBus
    POWERTOOLS_SERVICE_NAME: <function-name>
    LOG_LEVEL: INFO
```

No Lambda reads secrets at MVP. JWT validation is handled entirely by the API Gateway Cognito Authoriser, so no Lambda needs a Cognito client secret. SSM Parameter Store is provisioned under `/mars-rover/*` as the designated location for any secret introduced in a future iteration (OC-04), but no `ssm:GetParameter` permission is granted to any Lambda at this stage.

## 7.4 IAM Least-Privilege Roles

Each Lambda has its own execution role. No role grants more than the function needs.

| Lambda | DynamoDB permissions | Other permissions |
|--------|---------------------|-------------------|
| Command Lambda | — | `lambda:InvokeFunction` on Rover Lambda |
| Rover Lambda | `dynamodb:GetItem`, `dynamodb:PutItem` on `MarsRover` table | `lambda:InvokeFunction` on Grid Lambda; `events:PutEvents` on `mars-rover-events` bus |
| Grid Lambda | `dynamodb:GetItem`, `dynamodb:PutItem` on `MarsRover` table | — |

## 7.5 CI/CD Pipeline

The pipeline runs on GitHub Actions and uses AWS SAM for all build and deploy steps. It authenticates to AWS through GitHub OIDC — no long-lived access keys are stored in GitHub secrets.

```
Push to main
    └─► Verify
    │       pre-commit hooks (lint, format)
    │       unit tests (pytest)
    └─► Build & Deploy
            sam build          # resolves dependencies, zips artefacts
            sam deploy         # synthesises CloudFormation, creates/updates stack
```

- GitHub OIDC issues a short-lived token; the pipeline assumes an IAM role with least-privilege permissions scoped to the SAM stack.
- Pre-commit hooks and unit tests must pass before `sam build` runs; a failure in either blocks the deployment.
- Each deployment is a CloudFormation stack update; rollback is automatic on failure.
- No manual `aws` CLI commands or console changes are permitted after the initial stack bootstrap.

## 7.6 Environment Strategy

At MVP, a single environment (`prod`) is deployed. The SAM template is parameterised so that a `staging` environment can be added by passing `--parameter-overrides Environment=staging` to `sam deploy`.

| Parameter | prod value | staging value (future) |
|-----------|-----------|------------------------|
| `Environment` | `prod` | `staging` |
| `LogLevel` | `INFO` | `DEBUG` |
| DynamoDB billing | PAY_PER_REQUEST | PAY_PER_REQUEST |
