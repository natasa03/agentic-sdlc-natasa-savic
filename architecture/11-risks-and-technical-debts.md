# 11. Risks and Technical Debts

Risks and debts are drawn exclusively from decisions and trade-offs already recorded in Chapters 4–10. Each item references the chapter where it was identified.

## 11.1 Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|-----------|--------|------------|
| RK-01 | **Lambda timeout in the synchronous call chain.** The total execution time is the sum of Command → Rover → Grid Lambda hops plus DynamoDB reads. A slow DynamoDB response or a long command string could exceed the 10 s timeout (TC-08), returning a `500` to the caller with no rover state written. | Low | High | Define a maximum command-string length during development; monitor Lambda p99 duration via the CloudWatch alarm (threshold 8 s, giving 2 s headroom); increase timeout or redesign the flow if p99 consistently exceeds 8 s. |
| RK-02 | **EventBridge publish failure goes undetected by the caller.** A `PutEvents` failure is logged at `WARNING` and swallowed (ADR-005). Downstream consumers receive no event and have no way to know one was missed. | Low | Medium | Accept at MVP. If reliable delivery becomes a requirement, replace best-effort publishing with a transactional outbox pattern (noted as technical debt TD-01). |
| RK-03 | **DynamoDB key-prefix convention mismatch.** All Lambda functions that write to the `MarsRover` table must use the same `ROVER#`, `GRID#`, `OBSTACLE#` prefix convention (ADR-002). A typo or inconsistency causes silent data errors — items are written to wrong keys and reads return nothing. | Low | High | Each bounded context builds its own keys independently (ADR-003); unit tests in each context verify the key formats against the access patterns in Chapter 5 section 5.5; enforce the formats in code review. |
| RK-04 | **Lambda cold start latency.** Each cold start adds initialisation time before the handler runs. In the synchronous chain, three consecutive cold starts (Command, Rover, Grid Lambda) are possible after a period of inactivity. | Medium | Low | Accept at MVP (requirement R-08 requires scale-to-zero). Provisioned concurrency can be enabled on individual functions if latency becomes a user-visible problem. |
| RK-05 | **Single AWS region.** All resources run in `eu-west-1` (a design choice, not a constraint — Chapter 7 section 7.1). An AWS regional outage makes the service unavailable. | Very low | High | Accept at MVP. Multi-region deployment is deferred to a future iteration. |

## 11.2 Technical Debts

| ID | Debt | Origin | Cost of deferral | Remediation |
|----|------|--------|-----------------|-------------|
| TD-01 | **No reliable event delivery.** EventBridge publishing is best-effort; failures are swallowed with no retry (ADR-005). | Chapter 4 section 4.3; ADR-005 Consequences | Downstream consumers silently miss events; difficult to detect without end-to-end monitoring | Introduce a transactional outbox pattern: write the event to DynamoDB in the same transaction as the rover state, then deliver from the outbox with retries. |
| TD-02 | **Binary authorisation only.** A valid JWT grants access to all operations; there is no per-rover or per-operator scoping (Chapter 8 section 8.1; ADR-006 Consequences). | ADR-006 | Any authenticated operator can read or command any rover | Add Cognito groups or a custom Lambda authoriser to scope permissions to specific rovers or operators. |
| TD-03 | **No staging environment.** Only a single `prod` environment exists at MVP (Chapter 7 section 7.6). Changes cannot be validated in a production-like environment before release. | Chapter 7 section 7.6 | Higher risk of production incidents from untested changes | Add a `staging` stack using the parameterised SAM template (`--parameter-overrides Environment=staging`); update the pipeline to deploy to staging before prod. |
| TD-04 | **SSM Parameter Store provisioned but empty.** The `/mars-rover/*` path is reserved for future secrets (OC-04) but no Lambda has `ssm:GetParameter` permission yet (Chapter 7 section 7.3). If a secret is introduced without updating IAM roles, the Lambda will fail at cold start. | Chapter 7 section 7.3; OC-04 | A future secret addition requires coordinated IAM and code changes | When a secret is introduced, add the specific `ssm:GetParameter` permission to the relevant Lambda's execution role in the same SAM change set. |
