# 9. Architecture Decisions

## ADR-001: Python 3.12 serverless stack on AWS (Lambda, DynamoDB, SAM)

**Status:** Accepted

**Context:**
The Mars Rover kata needs a runtime, a way to expose the command API and a place to store rover state.
The solution must be cheap to run, easy to test with TDD/BDD and deployable with the CI/CD pipeline built later in this course.

**Decision:**
- Language: Python 3.12
- Compute: AWS Lambda behind Amazon API Gateway (REST)
- Data storage: Amazon DynamoDB, single-table design, on-demand billing
- Infrastructure as Code and deployment: AWS SAM
- Authentication: Amazon Cognito (JWT)

**Rationale:**
- Serverless scales to zero, so an idle kata costs nothing
- Python and pytest make TDD/BDD fast
- SAM deploys everything from one template and fits the Module 4 pipeline
- A single DynamoDB table needs no servers or connection pooling

**Consequences:**
- DynamoDB access patterns must be designed upfront
- Lambda cold starts add some latency
- The team must learn SAM and DynamoDB data modeling
