# 1. Introduction and Goals

## 1.1 Purpose

The Mars Rover Control Service accepts command strings for a rover operating on a rectangular grid,
moves the rover according to those commands, enforces grid boundaries and obstacle avoidance,
and returns the rover's final position and heading.

It is built as a serverless REST API on AWS (Lambda, API Gateway, DynamoDB, EventBridge)
deployed with AWS SAM.

## 1.2 Requirements Overview

| ID   | Requirement                                                                                  | Priority |
|------|----------------------------------------------------------------------------------------------|----------|
| R-01 | Accept a string of commands (`L`, `R`, `M`) via a POST endpoint and return final position    | Must     |
| R-02 | Keep the rover within the declared grid boundaries; reject moves that would leave the grid   | Must     |
| R-03 | Detect obstacles and stop the rover before the obstacle; report the last safe position       | Must     |
| R-04 | Authenticate every request with a JWT issued by Amazon Cognito                               | Must     |
| R-05 | Persist rover state (position, heading) and grid configuration (dimensions, obstacles) in DynamoDB | Must |
| R-06 | Publish a `RoverMoved` event to EventBridge after each successful command sequence           | Should   |
| R-07 | Validate and reject malformed command strings with a descriptive error response              | Must     |
| R-08 | The service must scale to zero when idle                                                     | Must     |

## 1.3 Quality Goals

The following quality goals drive the architecture decisions. They are listed in priority order.

| Priority | Quality Attribute | Scenario                                                                                 |
|----------|-------------------|------------------------------------------------------------------------------------------|
| 1        | Correctness       | A command sequence that would cross a boundary or hit an obstacle is always blocked       |
| 2        | Security          | Unauthenticated requests never reach rover or grid logic                                 |
| 3        | Maintainability   | Each bounded context (Command, Rover, Grid) can be changed without touching the others   |
| 4        | Cost efficiency   | An idle deployment incurs no compute or per-request charges; only fixed costs remain     |
| 5        | Observability     | A failed command sequence produces a structured log entry and a CloudWatch alarm notification |

## 1.4 Stakeholders

| Role              | Expectation                                                                 |
|-------------------|-----------------------------------------------------------------------------|
| Mission Operator  | Reliable, fast API that accurately reflects rover state after each command  |
| Developer / Team  | Clean bounded-context separation; easy to test with pytest                  |
| Course Instructor | Demonstrates serverless, DDD, event-driven patterns and SAM deployment      |
