# 2. Architecture Constraints

## 2.1 Technical Constraints

| ID   | Constraint                                                                                          | Reason                                              |
|------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| TC-01 | Runtime must be **Python 3.12**                                                                    | Course and team standard                            |
| TC-02 | Compute must be **AWS Lambda** only; no containers, no EC2                                         | Serverless-first principle; scale to zero           |
| TC-03 | API exposure via **Amazon API Gateway** (REST API)                                                 | Managed TLS, throttling, Cognito authoriser support |
| TC-04 | Persistent state stored exclusively in **Amazon DynamoDB**, single-table design                    | No servers or connection pools; on-demand billing   |
| TC-05 | Asynchronous events carried by **Amazon EventBridge**                                              | Decouples bounded contexts without extra infra      |
| TC-06 | Authentication via **Amazon Cognito** (JWT / OAuth2); no custom auth server                        | Managed identity; integrates natively with API GW   |
| TC-07 | All infrastructure defined and deployed with **AWS SAM**                                           | Required by the course CI/CD pipeline               |
| TC-08 | Each Lambda function must stay within **128 MB memory and a timeout of at most 10 s** unless justified | Cost and simplicity                              |
| TC-09 | No third-party frameworks that require a container layer (e.g. Django, Flask with WSGI server)     | Keeps deployment artefacts small and cold starts low|

## 2.2 Organisational Constraints

| ID   | Constraint                                                                                          | Reason                                              |
|------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| OC-01 | The kata is a **single-team** project; no cross-team API contracts are needed yet                  | Scope of the course module                          |
| OC-02 | All source code lives in **one repository**; bounded contexts are separated by directory, not repo | Simplifies the CI/CD pipeline at this stage         |
| OC-03 | Infrastructure changes require a **SAM deploy** via the pipeline; no manual console changes        | Reproducibility and audit trail                     |
| OC-04 | Secrets (e.g. client secrets and API keys) are stored in **AWS SSM Parameter Store**; never in source code | Security baseline                            |

## 2.3 Conventions

| ID   | Convention                                                                                          | Reason                                              |
|------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| CV-01 | Domain events use **past-tense names** (`RoverMoved`, `ObstacleDetected`)                          | Event-driven architecture principle                 |
| CV-02 | All Lambda handlers follow the **handler → domain logic** split; no business rules in handlers     | Testability; domain logic is pure Python            |
| CV-03 | DynamoDB **access patterns are documented before any table schema is finalised**                   | Single-table design requires upfront pattern design |
| CV-04 | Every ADR is recorded in `architecture/09-architecture-decisions.md` before the decision is acted on | Decision traceability                             |
