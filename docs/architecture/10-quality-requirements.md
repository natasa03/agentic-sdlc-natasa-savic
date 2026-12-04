# 10. Quality Requirements

This chapter refines the five quality goals from Chapter 1 section 1.3 into measurable scenarios and traces each one to the architectural decision or mechanism that satisfies it. This is an MVP; scenarios are kept concise.

## 10.1 Quality Tree

```
Quality
├── Correctness       (Priority 1)
├── Security          (Priority 2)
├── Maintainability   (Priority 3)
├── Cost Efficiency   (Priority 4)
└── Observability     (Priority 5)
```

## 10.2 Quality Scenarios

### Correctness (Priority 1)

| # | Stimulus | Response | Measure | Satisfied by |
|---|----------|----------|---------|--------------|
| QS-01 | A command string contains an `M` that would move the rover outside the grid | The rover stops at the last safe position; response is `200 OK` with `status: "BLOCKED"` and `reason: "boundary"` | 100% of boundary-violation attempts blocked; no rover state written past the boundary | Grid BC Boundary Service (pure function); ADR-003; R-02 |
| QS-02 | A command string contains an `M` that would land the rover on an obstacle | The rover stops at the last safe position; response is `200 OK` with `status: "BLOCKED"` and `reason: "obstacle"`; `ObstacleDetected` is published | 100% of obstacle-collision attempts blocked | Grid BC Obstacle Service (pure function); ADR-003; R-03 |
| QS-03 | A command string contains an illegal character (not `L`, `R`, `M`) | The request is rejected before any rover state is read or written; response is `400 Bad Request` with the offending character and its 1-based position | No DynamoDB write occurs; error message identifies exact position | Command BC Validator; ADR-003; R-07 |

### Security (Priority 2)

| # | Stimulus | Response | Measure | Satisfied by |
|---|----------|----------|---------|--------------|
| QS-04 | A request arrives without an `Authorization` header | API Gateway rejects the request with `401 Unauthorized`; no Lambda is invoked | 100% of unauthenticated requests rejected at the gateway | API Gateway Cognito Authoriser; ADR-006; R-04 |
| QS-05 | A request arrives with an expired JWT | API Gateway rejects the request with `401 Unauthorized`; no Lambda is invoked | 100% of expired-token requests rejected at the gateway | API Gateway Cognito Authoriser; ADR-006; TC-06 |

### Maintainability (Priority 3)

| # | Stimulus | Response | Measure | Satisfied by |
|---|----------|----------|---------|--------------|
| QS-06 | A developer changes the movement rules (e.g. wrapping grid edges) | Only Rover BC code and its tests change; Command and Grid BC are unaffected | Zero changes required in Command Lambda or Grid Lambda | ADR-003; bounded-context separation |
| QS-07 | A developer adds a new obstacle type to the Grid BC | Only Grid BC code, its tests, and the DynamoDB schema (if needed) change | Zero changes required in Command Lambda or Rover Lambda | ADR-003; ADR-002 |

### Cost Efficiency (Priority 4)

| # | Stimulus | Response | Measure | Satisfied by |
|---|----------|----------|---------|--------------|
| QS-08 | No API requests are made for 24 hours | All Lambda functions scale to zero; DynamoDB and EventBridge incur no per-request charges | No compute or per-request charges while idle; only fixed costs (CloudWatch alarms, DynamoDB storage, point-in-time recovery) remain | Lambda on-demand; DynamoDB PAY_PER_REQUEST; EventBridge pay-per-event; ADR-001; R-08 |

### Observability (Priority 5)

| # | Stimulus | Response | Measure | Satisfied by |
|---|----------|----------|---------|--------------|
| QS-09 | A Lambda function throws an unhandled exception | A structured JSON log entry at `ERROR` level is written to CloudWatch Logs; the CloudWatch Lambda errors alarm fires | The alarm enters the ALARM state within two one-minute evaluation periods; log entry contains `function_request_id` and stack trace | AWS Lambda Powertools; CloudWatch Alarms; ADR-007; Chapter 8 section 8.4 |
| QS-10 | An EventBridge `PutEvents` call fails | A structured JSON log entry at `WARNING` level is written; the HTTP response to the caller is unaffected | Caller receives `200 OK`; warning appears in CloudWatch Logs within the same invocation | ADR-005; Chapter 8 section 8.2 |
