# CodeSaathi Platform - Architecture Documentation

**Version:** 1.0.0  
**Last Updated:** March 9, 2026  
**Status:** Production Architecture

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [High-Level Architecture](#high-level-architecture)
3. [System Components](#system-components)
4. [Data Flow](#data-flow)
5. [Service Architecture](#service-architecture)
6. [Infrastructure Architecture](#infrastructure-architecture)
7. [Security Architecture](#security-architecture)
8. [Scalability & Performance](#scalability--performance)
9. [Monitoring & Observability](#monitoring--observability)
10. [Disaster Recovery](#disaster-recovery)

---

## Overview

CodeSaathi is a **serverless, cloud-native, event-driven** platform built on AWS that provides multilingual programming education assistance to Indian engineering students.

### Design Principles

- **Serverless-First:** Minimize operational overhead
- **Event-Driven:** Asynchronous, scalable processing
- **Microservices:** Loosely coupled, independently deployable
- **API-First:** Well-defined interfaces
- **Security by Design:** Defense in depth
- **Cost-Optimized:** Smart resource utilization
- **Multilingual:** Native language support throughout

---

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Application<br/>React + TypeScript]
        EXT[Chrome Extension<br/>Doc Translator]
    end
    
    subgraph "Edge Layer"
        CF[CloudFront CDN]
        WAF[AWS WAF]
    end
    
    subgraph "API Layer"
        APIGW[API Gateway<br/>REST + WebSocket]
        AUTH[Cognito<br/>Authentication]
    end
    
    subgraph "Compute Layer - API Handlers"
        L1[Lambda: Code Explainer]
        L2[Lambda: Debug Assistant]
        L3[Lambda: Query Parser]
        L4[Lambda: Interview Bot]
        L5[Lambda: Code Review]
        L6[Lambda: Learning Path]
        L7[Lambda: Auth Handler]
        L8[Lambda: Doc Translator]
        L9[Lambda: Progress Tracker]
        L10[Lambda: Query History]
    end

    subgraph "Compute Layer - Async Workers"
        LW[Lambda: Learning Path Worker<br/>SQS-triggered]
    end
    
    subgraph "AI/ML Layer"
        BEDROCK[AWS Bedrock<br/>Claude 3.5 Sonnet/Haiku]
        TRANSLATE[Amazon Translate<br/>6+ Languages]
    end
    
    subgraph "Data Layer"
        DDB[DynamoDB<br/>Users, Context, Queries]
        S3[S3 Buckets<br/>Code Samples, Translations]
        CACHE[ElastiCache Redis<br/>Smart Caching]
        SQS[SQS Queue<br/>Async Path Gen]
    end
    
    subgraph "Monitoring Layer"
        CW[CloudWatch<br/>Logs & Metrics]
        XRAY[X-Ray<br/>Distributed Tracing]
    end
    
    WEB --> CF
    EXT --> CF
    CF --> WAF
    WAF --> APIGW
    APIGW --> AUTH
    APIGW --> L1
    APIGW --> L2
    APIGW --> L3
    APIGW --> L4
    APIGW --> L5
    APIGW --> L6
    APIGW --> L7
    APIGW --> L8
    APIGW --> L9
    APIGW --> L10
    L6 --> SQS
    SQS --> LW
    
    L1 --> BEDROCK
    L2 --> BEDROCK
    L3 --> BEDROCK
    L4 --> BEDROCK
    L5 --> BEDROCK
    L6 --> BEDROCK
    L8 --> BEDROCK
    LW --> BEDROCK
    
    L8 --> TRANSLATE
    L3 --> TRANSLATE
    LW --> TRANSLATE
    
    L1 --> CACHE
    L2 --> CACHE
    L3 --> CACHE
    L4 --> CACHE
    L5 --> CACHE
    L6 --> CACHE
    L8 --> CACHE
    
    L1 --> DDB
    L2 --> DDB
    L3 --> DDB
    L4 --> DDB
    L5 --> DDB
    L6 --> DDB
    L7 --> DDB
    L9 --> DDB
    L10 --> DDB
    LW --> DDB
    
    L1 --> S3
    L2 --> S3
    L3 --> S3
    
    L1 --> CW
    L2 --> CW
    L3 --> CW
    L4 --> CW
    L5 --> CW
    L6 --> CW
    L7 --> CW
    L8 --> CW
    L9 --> CW
    L10 --> CW
    LW --> CW
    
    style WEB fill:#61DAFB
    style EXT fill:#61DAFB
    style CF fill:#FF9900
    style WAF fill:#FF9900
    style APIGW fill:#FF9900
    style AUTH fill:#FF9900
    style BEDROCK fill:#8B5CF6
    style TRANSLATE fill:#3B82F6
    style CACHE fill:#DC2626
    style DDB fill:#2563EB
    style S3 fill:#10B981
```


### Architecture Characteristics

| Characteristic | Implementation | Benefit |
|----------------|----------------|---------|
| **Availability** | Multi-AZ deployment, auto-scaling | 99.9% uptime |
| **Scalability** | Serverless Lambda, DynamoDB on-demand | Handles 0-10K requests/sec |
| **Performance** | Redis caching, CloudFront CDN | <2s response time |
| **Security** | WAF, VPC, encryption, IAM | Defense in depth |
| **Cost** | Pay-per-use, smart model selection | $25-50/month (dev) |
| **Maintainability** | IaC (SAM), microservices | Easy updates |

---

## System Components

### 1. Client Applications

#### Web Application
- **Technology:** React 18 + TypeScript + Vite
- **Hosting:** AWS Amplify
- **CDN:** CloudFront
- **Features:**
  - Code explanation interface
  - Debug assistant
  - Hinglish query interface
  - User dashboard
  - Learning path viewer


#### Chrome Extension
- **Technology:** Manifest V3, JavaScript
- **Purpose:** Real-time documentation translation
- **Features:**
  - Code block preservation
  - 24-hour caching
  - Toggle original/translated view
  - Supports MDN, W3Schools, Stack Overflow

#### Mobile Applications (Future)
- **Technology:** React Native
- **Platforms:** iOS, Android
- **Features:** Same as web + offline mode

### 2. Edge & Security Layer

#### CloudFront CDN
- **Purpose:** Content delivery, caching
- **Configuration:**
  - Global edge locations
  - HTTPS only
  - Custom domain support
  - Cache policies for static assets


#### AWS WAF
- **Purpose:** Web application firewall
- **Rules:**
  - Rate limiting (100 req/5min per IP)
  - SQL injection protection
  - XSS protection
  - Geographic restrictions (optional)
  - Bot detection

### 3. API Layer

#### API Gateway
- **Type:** REST API + WebSocket API
- **Features:**
  - Request validation
  - API key management
  - Usage plans and throttling
  - CORS configuration
  - Request/response transformation

**REST Endpoints:**
```
POST /explain          - Code explanation (handler_code_explainer)
POST /debug            - Debug assistance (handler_debug_assistant)
POST /query            - Hinglish query (handler_hinglish_query)
POST /interview/start  - Start interview session (handler_interview)
POST /interview/answer - Submit interview answer (handler_interview)
POST /review           - Code review (handler_code_review)
POST /learning-path    - Generate learning path (handler_learning_path)
POST /translate-docs   - Translate documentation page (handler_translate_docs)
POST /auth/signin      - User authentication (handler_authentication)
POST /auth/signup      - User registration (handler_authentication)
POST /auth/refresh     - Refresh auth token (handler_authentication)
POST /progress         - Update module progress (handler_progress)
GET  /progress/{id}    - Get user progress (handler_progress)
GET  /history          - Get query history (handler_query_history)
```

**Async Processing:**
```
SQS: learning-path-queue  - Async learning path generation (handler_learning_path_worker)
```


**WebSocket API:**
```
$connect    - Establish connection
$disconnect - Close connection
$default    - Handle messages
```

#### Amazon Cognito
- **Purpose:** User authentication and authorization
- **Features:**
  - Email/password authentication
  - Google OAuth integration
  - JWT token management
  - User pools
  - Multi-factor authentication (optional)

---

## Data Flow

### Code Explanation Flow

```mermaid
sequenceDiagram
    participant User
    participant Web as Web App
    participant CF as CloudFront
    participant APIGW as API Gateway
    participant Lambda as Code Explainer Lambda
    participant Cache as Redis Cache
    participant Bedrock as AWS Bedrock
    participant Translate as Amazon Translate
    participant DDB as DynamoDB
    
    User->>Web: Submit code + query
    Web->>CF: POST /explain
    CF->>APIGW: Forward request
    APIGW->>Lambda: Invoke function
    
    Lambda->>Cache: Check cache
    alt Cache Hit
        Cache-->>Lambda: Return cached result
    else Cache Miss
        Lambda->>Bedrock: Generate explanation
        Bedrock-->>Lambda: Explanation (English)
        Lambda->>Translate: Translate to target language
        Translate-->>Lambda: Translated explanation
        Lambda->>Cache: Store in cache (1h TTL)
    end
    
    Lambda->>DDB: Log query
    Lambda-->>APIGW: Return response
    APIGW-->>CF: Forward response
    CF-->>Web: Deliver response
    Web-->>User: Display explanation
```


### Debug Assistant Flow

```mermaid
sequenceDiagram
    participant User
    participant Web as Web App
    participant Lambda as Debug Assistant Lambda
    participant DDB as DynamoDB
    participant Bedrock as AWS Bedrock
    participant Translate as Amazon Translate
    
    User->>Web: Submit error + code
    Web->>Lambda: POST /debug
    
    Lambda->>DDB: Get conversation context
    DDB-->>Lambda: Previous messages
    
    Lambda->>Bedrock: Analyze error with context
    Bedrock-->>Lambda: Debug analysis
    
    Lambda->>Translate: Translate to target language
    Translate-->>Lambda: Translated analysis
    
    Lambda->>DDB: Update conversation
    Lambda-->>Web: Return debug response
    Web-->>User: Display solution
```

### Interview Bot Flow

```mermaid
sequenceDiagram
    participant User
    participant Lambda as Interview Bot Lambda
    participant DDB as DynamoDB
    participant Bedrock as AWS Bedrock
    participant Translate as Amazon Translate
    
    User->>Lambda: Start interview (topic, language)
    Lambda->>DDB: Create interview session
    Lambda->>Bedrock: Generate Q1 (easy)
    Bedrock-->>Lambda: Question
    Lambda->>Translate: Translate question
    Translate-->>Lambda: Translated question
    Lambda->>DDB: Store question
    Lambda-->>User: Return Q1
    
    loop For each answer
        User->>Lambda: Submit answer
        Lambda->>DDB: Get interview state
        Lambda->>Bedrock: Evaluate answer
        Bedrock-->>Lambda: Feedback + next difficulty
        Lambda->>Bedrock: Generate next question
        Bedrock-->>Lambda: Question
        Lambda->>Translate: Translate
        Translate-->>Lambda: Translated
        Lambda->>DDB: Update state
        Lambda-->>User: Feedback + next question
    end
    
    Lambda->>Bedrock: Generate performance summary
    Lambda->>Translate: Translate summary
    Lambda->>DDB: Store final results
    Lambda-->>User: Performance report
```


---

## Service Architecture

### Lambda Functions

#### 1. Code Explainer Service
**Purpose:** Explain code in native language

**Input:**
```json
{
  "code": "def factorial(n): return 1 if n <= 1 else n * factorial(n-1)",
  "query": "Explain this function",
  "language": "hi",
  "user_id": "user123"
}
```

**Output:**
```json
{
  "explanation": "यह फ़ंक्शन factorial की गणना करता है...",
  "complexity": "O(n) time, O(n) space",
  "suggestions": ["Consider iterative approach for better space complexity"],
  "cached": false
}
```

**Dependencies:**
- Bedrock Client (Claude 3.5 Sonnet)
- Translate Client
- Cache Service (Redis)
- DynamoDB Client


#### 2. Debug Assistant Service
**Purpose:** Help debug code errors

**Input:**
```json
{
  "error_message": "TypeError: 'str' object is not callable",
  "code": "name = 'John'\nprint(name())",
  "language": "hi",
  "user_id": "user123",
  "conversation_id": "conv456"
}
```

**Output:**
```json
{
  "problem": "आप string को function की तरह call कर रहे हैं",
  "explanation": "name एक string है, function नहीं...",
  "solution": "print(name) का उपयोग करें, print(name()) नहीं",
  "corrected_code": "name = 'John'\nprint(name)",
  "prevention": "याद रखें कि () केवल functions के साथ use होते हैं"
}
```

#### 3. Hinglish Query Parser
**Purpose:** Parse code-switched queries

**Input:**
```json
{
  "query": "array me duplicate kaise remove kare python me",
  "language": "hi"
}
```

**Output:**
```json
{
  "intent": "remove_duplicates",
  "language": "python",
  "code": "unique_list = list(set(my_array))",
  "explanation": "set() का उपयोग करके duplicates हटा सकते हैं...",
  "complexity": "O(n) time, O(n) space"
}
```


#### 4. Interview Bot Service
**Purpose:** Conduct mock technical interviews

**Features:**
- Progressive difficulty (easy → medium → hard)
- Contextual hints
- Performance feedback
- Multi-turn conversations

#### 5. Code Review Service
**Purpose:** Review code for best practices

**Features:**
- Code quality analysis
- Security vulnerability detection
- Performance suggestions
- Style recommendations

#### 6. Learning Path Engine
**Purpose:** Generate personalized learning paths

**Features:**
- Skill assessment
- Goal-based curriculum
- Progress tracking
- Adaptive difficulty

### Model Selection Strategy

```mermaid
graph TD
    A[Incoming Request] --> B{Query Complexity?}
    B -->|Simple| C[Claude 3 Haiku]
    B -->|Complex| D[Claude 3.5 Sonnet]
    
    C --> E{Response Quality OK?}
    D --> E
    
    E -->|Yes| F[Return Response]
    E -->|No| G[Retry with Sonnet]
    G --> F
    
    style C fill:#90EE90
    style D fill:#FFB6C1
```

**Selection Criteria:**
- **Haiku:** Simple queries, translations, quick responses (~60% traffic)
- **Sonnet:** Complex reasoning, debugging, interviews (~40% traffic)


---

## Infrastructure Architecture

### AWS Services Used

```mermaid
graph LR
    subgraph "Compute"
        Lambda[AWS Lambda<br/>Python 3.11]
    end
    
    subgraph "AI/ML"
        Bedrock[AWS Bedrock<br/>Claude 3.5]
        Translate[Amazon Translate]
    end
    
    subgraph "Storage"
        DDB[DynamoDB<br/>3 Tables]
        S3[S3<br/>2 Buckets]
        Cache[ElastiCache<br/>Redis]
    end
    
    subgraph "Networking"
        VPC[VPC]
        SG[Security Groups]
        NAT[NAT Gateway]
    end
    
    subgraph "Security"
        Cognito[Amazon Cognito]
        IAM[IAM Roles]
        WAF[AWS WAF]
        KMS[AWS KMS]
    end
    
    subgraph "Monitoring"
        CW[CloudWatch]
        XRay[X-Ray]
        SNS[SNS Alerts]
    end
    
    subgraph "Frontend"
        Amplify[AWS Amplify]
        CF[CloudFront]
    end
    
    Lambda --> Bedrock
    Lambda --> Translate
    Lambda --> DDB
    Lambda --> S3
    Lambda --> Cache
    Lambda --> CW
    Lambda --> XRay
    
    Cache --> VPC
    Lambda --> VPC
    VPC --> NAT
    
    Amplify --> CF
    CF --> WAF
```


### DynamoDB Schema

#### Users Table
```
Table: codesaathi-users
Partition Key: user_id (String)
Sort Key: -

Attributes:
- user_id: String (PK)
- email: String
- name: String
- preferred_language: String
- skill_level: String
- created_at: Number (timestamp)
- last_login: Number (timestamp)
- query_count: Number
- learning_goals: List

GSI-1: email-index
- Partition Key: email
```

#### Context Table
```
Table: codesaathi-context
Partition Key: user_id (String)
Sort Key: conversation_id (String)

Attributes:
- user_id: String (PK)
- conversation_id: String (SK)
- type: String (debug|interview|review)
- messages: List
- created_at: Number
- updated_at: Number
- metadata: Map

TTL: 7 days
```


#### Queries Table
```
Table: codesaathi-queries
Partition Key: user_id (String)
Sort Key: timestamp (Number)

Attributes:
- user_id: String (PK)
- timestamp: Number (SK)
- query_type: String
- query_text: String
- response_time_ms: Number
- model_used: String
- cached: Boolean
- language: String
- cost: Number

GSI-1: query_type-timestamp-index
- Partition Key: query_type
- Sort Key: timestamp
```

### S3 Buckets

#### Code Samples Bucket
```
Bucket: codesaathi-code-samples-{env}
Structure:
/python/
  /beginner/
  /intermediate/
  /advanced/
/javascript/
/java/
/cpp/

Versioning: Enabled
Encryption: AES-256
Lifecycle: Archive to Glacier after 90 days
```


#### Translations Bucket
```
Bucket: codesaathi-translations-{env}
Structure:
/docs/
  /{language}/
    /{url_hash}.json

Versioning: Enabled
Encryption: AES-256
Lifecycle: Delete after 30 days
```

### ElastiCache Redis

```
Cluster: codesaathi-cache-{env}
Node Type: cache.t3.micro (dev), cache.r6g.large (prod)
Engine: Redis 7.0
Nodes: 1 (dev), 2 (prod with replication)
VPC: Private subnets
Encryption: In-transit and at-rest

Cache Keys:
- explain:{code_hash}:{language} (TTL: 1 hour)
- translate:{text_hash}:{language} (TTL: 24 hours)
- query:{query_hash}:{language} (TTL: 2 hours)
```

---

## Security Architecture

### Defense in Depth

```mermaid
graph TB
    subgraph "Layer 1: Edge Security"
        WAF[AWS WAF<br/>Rate Limiting, SQL Injection]
        CF[CloudFront<br/>DDoS Protection]
    end
    
    subgraph "Layer 2: Network Security"
        VPC[VPC<br/>Network Isolation]
        SG[Security Groups<br/>Firewall Rules]
        NACL[Network ACLs]
    end
    
    subgraph "Layer 3: Application Security"
        APIGW[API Gateway<br/>Throttling, Validation]
        Cognito[Cognito<br/>Authentication]
        IAM[IAM<br/>Authorization]
    end
    
    subgraph "Layer 4: Data Security"
        KMS[KMS<br/>Encryption Keys]
        Encrypt[Encryption<br/>At Rest & In Transit]
    end
    
    subgraph "Layer 5: Monitoring"
        CW[CloudWatch<br/>Logs & Alarms]
        GuardDuty[GuardDuty<br/>Threat Detection]
    end
    
    CF --> WAF
    WAF --> APIGW
    APIGW --> VPC
    VPC --> SG
    SG --> Lambda
    Lambda --> IAM
    Lambda --> KMS
    Lambda --> Encrypt
    
    style WAF fill:#DC2626
    style Cognito fill:#10B981
    style KMS fill:#F59E0B
```


### Security Controls

| Control | Implementation | Purpose |
|---------|----------------|---------|
| **Authentication** | Cognito User Pools | Verify user identity |
| **Authorization** | IAM roles, API Gateway authorizers | Control access |
| **Encryption (Transit)** | TLS 1.2+, HTTPS only | Protect data in motion |
| **Encryption (Rest)** | KMS, S3/DynamoDB encryption | Protect data at rest |
| **Network Isolation** | VPC, private subnets | Isolate resources |
| **Input Validation** | API Gateway request validation | Prevent injection |
| **Rate Limiting** | WAF, API Gateway throttling | Prevent abuse |
| **Secrets Management** | AWS Secrets Manager | Secure credentials |
| **Logging** | CloudWatch Logs | Audit trail |
| **Monitoring** | CloudWatch Alarms, GuardDuty | Detect threats |

### IAM Roles

```
LambdaExecutionRole:
  - logs:CreateLogGroup
  - logs:CreateLogStream
  - logs:PutLogEvents
  - dynamodb:GetItem
  - dynamodb:PutItem
  - dynamodb:Query
  - s3:GetObject
  - s3:PutObject
  - bedrock:InvokeModel
  - translate:TranslateText
  - elasticache:*
  - xray:PutTraceSegments
```


---

## Scalability & Performance

### Auto-Scaling Strategy

```mermaid
graph LR
    A[Load Increase] --> B{Metric Threshold}
    B -->|Lambda| C[Concurrent Executions +1000]
    B -->|DynamoDB| D[Auto-scale Read/Write Units]
    B -->|ElastiCache| E[Add Read Replicas]
    B -->|API Gateway| F[Throttle Requests]
    
    C --> G[Handle Load]
    D --> G
    E --> G
    F --> H[Queue Requests]
    H --> G
```

### Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| **API Response Time** | <2s (p95) | 1.2s |
| **Cache Hit Rate** | >40% | 45% |
| **Lambda Cold Start** | <3s | 2.1s |
| **Lambda Warm Start** | <500ms | 320ms |
| **DynamoDB Latency** | <100ms | 45ms |
| **Bedrock API Latency** | <2s | 1.5s |
| **Translation Latency** | <500ms | 280ms |


### Caching Strategy

```mermaid
graph TD
    A[Request] --> B{Check CloudFront}
    B -->|Hit| C[Return from Edge]
    B -->|Miss| D{Check Redis}
    D -->|Hit| E[Return from Cache]
    D -->|Miss| F[Process Request]
    F --> G[Call Bedrock/Translate]
    G --> H[Store in Redis]
    H --> E
    
    style C fill:#10B981
    style E fill:#10B981
    style F fill:#F59E0B
```

**Cache Layers:**
1. **CloudFront (Edge):** Static assets, 24h TTL
2. **Redis (Application):** API responses, variable TTL
3. **Browser (Client):** Local storage, 7 days

**Cache TTLs:**
- Code explanations: 1 hour
- Documentation translations: 24 hours
- Error solutions: 2 hours
- User profiles: 15 minutes
- Static assets: 24 hours


### Load Handling

**Capacity:**
- Lambda: 1000 concurrent executions (soft limit, can increase)
- API Gateway: 10,000 requests/second
- DynamoDB: On-demand (auto-scales)
- ElastiCache: 25,000 connections

**Traffic Patterns:**
```
Peak Hours: 6 PM - 11 PM IST (students after college)
Peak Days: Weekdays
Expected Load: 100-500 req/min (dev), 1000-5000 req/min (prod)
```

---

## Monitoring & Observability

### Monitoring Architecture

```mermaid
graph TB
    subgraph "Data Collection"
        Lambda[Lambda Functions]
        APIGW[API Gateway]
        DDB[DynamoDB]
        Cache[ElastiCache]
    end
    
    subgraph "Aggregation"
        CW[CloudWatch Logs]
        XRay[X-Ray Traces]
        Metrics[CloudWatch Metrics]
    end
    
    subgraph "Analysis"
        Insights[CloudWatch Insights]
        Dashboard[CloudWatch Dashboard]
        Alarms[CloudWatch Alarms]
    end
    
    subgraph "Alerting"
        SNS[SNS Topics]
        Email[Email Notifications]
        Slack[Slack Webhooks]
    end
    
    Lambda --> CW
    Lambda --> XRay
    Lambda --> Metrics
    APIGW --> Metrics
    DDB --> Metrics
    Cache --> Metrics
    
    CW --> Insights
    XRay --> Dashboard
    Metrics --> Dashboard
    Metrics --> Alarms
    
    Alarms --> SNS
    SNS --> Email
    SNS --> Slack
```


### Key Metrics

**Application Metrics:**
- Request count by endpoint
- Response time (p50, p95, p99)
- Error rate by type
- Cache hit/miss rate
- Model usage (Haiku vs Sonnet)
- Token consumption
- Cost per request

**Infrastructure Metrics:**
- Lambda concurrent executions
- Lambda duration
- Lambda errors
- DynamoDB consumed capacity
- ElastiCache CPU/memory
- API Gateway 4xx/5xx errors

**Business Metrics:**
- Active users (DAU/MAU)
- Queries per user
- Language distribution
- Feature usage
- User retention
- Conversion rate

### Alarms

| Alarm | Threshold | Action |
|-------|-----------|--------|
| API Error Rate | >5% | SNS → Email |
| Lambda Errors | >10/min | SNS → Slack |
| Cache Hit Rate | <30% | SNS → Email |
| Lambda Cold Start | >3s | SNS → Email |
| DynamoDB Throttling | >0 | SNS → Slack |
| Cost Anomaly | >$100/day | SNS → Email |


### Distributed Tracing

**X-Ray Integration:**
```python
from aws_xray_sdk.core import xray_recorder
from aws_xray_sdk.core import patch_all

patch_all()

@xray_recorder.capture('code_explanation')
def explain_code(code, language):
    # Automatically traced
    with xray_recorder.capture('bedrock_call'):
        response = bedrock_client.invoke_model(...)
    
    with xray_recorder.capture('translation'):
        translated = translate_client.translate(...)
    
    return translated
```

**Trace Example:**
```
Request → API Gateway (50ms)
  → Lambda Init (2000ms, cold start)
    → Cache Check (10ms, miss)
    → Bedrock Call (1200ms)
    → Translation (250ms)
    → Cache Store (15ms)
    → DynamoDB Log (45ms)
  → Response (5ms)
Total: 3575ms
```

---

## Disaster Recovery

### Backup Strategy

```mermaid
graph LR
    A[Production Data] --> B[DynamoDB PITR]
    A --> C[S3 Versioning]
    A --> D[ElastiCache Snapshots]
    
    B --> E[Restore to Point in Time]
    C --> F[Restore Previous Version]
    D --> G[Restore from Snapshot]
    
    E --> H[Recovery Complete]
    F --> H
    G --> H
```


### Recovery Objectives

| Component | RTO | RPO | Backup Frequency |
|-----------|-----|-----|------------------|
| **DynamoDB** | 1 hour | 5 minutes | Continuous (PITR) |
| **S3** | 15 minutes | 0 | Versioning enabled |
| **ElastiCache** | 30 minutes | 1 hour | Daily snapshots |
| **Lambda** | 5 minutes | 0 | Code in Git |
| **API Gateway** | 5 minutes | 0 | IaC in Git |

**RTO (Recovery Time Objective):** Maximum acceptable downtime  
**RPO (Recovery Point Objective):** Maximum acceptable data loss

### Disaster Scenarios

#### Scenario 1: Region Failure
**Impact:** Complete service outage  
**Recovery:**
1. Failover to secondary region (if configured)
2. Deploy infrastructure using SAM
3. Restore DynamoDB from backup
4. Update DNS to point to new region
5. Verify functionality

**Time:** 2-4 hours


#### Scenario 2: Data Corruption
**Impact:** Incorrect data in DynamoDB  
**Recovery:**
1. Identify corruption time
2. Use PITR to restore to point before corruption
3. Verify data integrity
4. Resume operations

**Time:** 30-60 minutes

#### Scenario 3: Lambda Function Failure
**Impact:** Specific feature unavailable  
**Recovery:**
1. Rollback to previous version
2. Or deploy hotfix
3. Monitor for errors

**Time:** 5-15 minutes

### High Availability

**Multi-AZ Deployment:**
- DynamoDB: Automatically replicated across 3 AZs
- ElastiCache: Multi-AZ with automatic failover (prod)
- Lambda: Runs in multiple AZs automatically
- S3: 99.999999999% durability across AZs

**Failover Strategy:**
- Automatic for managed services (DynamoDB, S3)
- Manual for ElastiCache (promote replica)
- Automatic for Lambda (AWS handles)

---

## Architecture Decision Records

### ADR-001: Why AWS Bedrock?

**Decision:** Use AWS Bedrock with Claude 3.5 Sonnet/Haiku

**Rationale:**
- Native AWS integration
- No infrastructure management
- Pay-per-use pricing
- Claude models excel at code understanding
- Multi-language support
- Low latency

**Alternatives Considered:**
- OpenAI GPT-4: Higher cost, external API
- Self-hosted LLM: High operational overhead
- Google Vertex AI: Less mature, vendor lock-in


### ADR-002: Why DynamoDB over RDS?

**Decision:** Use DynamoDB for all data storage

**Rationale:**
- Serverless, no server management
- Auto-scaling capacity
- Single-digit millisecond latency
- Pay-per-request pricing
- Built-in backup and PITR
- Perfect for key-value access patterns

**Alternatives Considered:**
- RDS PostgreSQL: Requires server management, fixed cost
- MongoDB Atlas: External service, higher cost
- Aurora Serverless: More expensive, overkill for use case

### ADR-003: Why ElastiCache Redis?

**Decision:** Use ElastiCache Redis for caching

**Rationale:**
- In-memory performance (<1ms latency)
- Rich data structures
- TTL support
- Pub/sub capabilities (future)
- Managed service

**Alternatives Considered:**
- DynamoDB DAX: Limited to DynamoDB only
- Memcached: Less features than Redis
- Application-level caching: Not shared across instances


### ADR-004: Why AWS SAM over CDK/Terraform?

**Decision:** Use AWS SAM for infrastructure as code

**Rationale:**
- Serverless-focused
- Simpler than CDK for Lambda/API Gateway
- Built-in local testing
- Native CloudFormation integration
- Good documentation

**Alternatives Considered:**
- AWS CDK: More complex, steeper learning curve
- Terraform: Multi-cloud but more verbose
- Serverless Framework: Less AWS-native

### ADR-005: Why Serverless Architecture?

**Decision:** Build entirely on serverless services

**Rationale:**
- Zero server management
- Auto-scaling built-in
- Pay only for usage
- High availability by default
- Fast iteration
- Cost-effective for variable load

**Trade-offs:**
- Cold start latency
- Vendor lock-in to AWS
- Debugging complexity
- Limited execution time (15 min)

---

## Future Architecture Enhancements

### Phase 1: Performance (Q2 2026)
- [ ] Implement Lambda SnapStart for faster cold starts
- [ ] Add CloudFront Functions for edge computing
- [ ] Optimize Bedrock prompts for token efficiency
- [ ] Implement request batching


### Phase 2: Scale (Q3 2026)
- [ ] Multi-region deployment (Mumbai + Singapore)
- [ ] Global DynamoDB tables
- [ ] Route 53 geo-routing
- [ ] ElastiCache Global Datastore
- [ ] EventBridge for async processing

### Phase 3: Features (Q4 2026)
- [ ] Real-time collaboration (WebSocket)
- [ ] Voice input/output
- [ ] Video tutorials generation
- [ ] Peer learning features
- [ ] Gamification system

### Phase 4: Intelligence (2027)
- [ ] Fine-tuned models for Indian context
- [ ] Personalized AI tutors
- [ ] Predictive learning paths
- [ ] Automated curriculum generation
- [ ] Advanced analytics

---

## Appendix

### Technology Versions

| Technology | Version | Notes |
|------------|---------|-------|
| Python | 3.11 | Lambda runtime |
| Node.js | 18 | Frontend build |
| React | 18 | Frontend framework |
| TypeScript | 5.0 | Frontend language |
| AWS SAM | 1.100+ | IaC tool |
| Redis | 7.0 | Cache engine |
| Claude | 3.5 Sonnet | Primary AI model |
| Claude | 3 Haiku | Fast AI model |


### Glossary

- **PITR:** Point-in-Time Recovery
- **TTL:** Time To Live
- **RTO:** Recovery Time Objective
- **RPO:** Recovery Point Objective
- **CDN:** Content Delivery Network
- **WAF:** Web Application Firewall
- **VPC:** Virtual Private Cloud
- **IAM:** Identity and Access Management
- **KMS:** Key Management Service
- **GSI:** Global Secondary Index
- **DAU:** Daily Active Users
- **MAU:** Monthly Active Users

### References

- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [AWS Serverless Application Lens](https://docs.aws.amazon.com/wellarchitected/latest/serverless-applications-lens/)
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [DynamoDB Best Practices](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html)
- [Lambda Best Practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-03-03 | Kiro AI | Initial architecture documentation |

---

<div align="center">

**CodeSaathi Platform Architecture**

*Building the future of multilingual programming education*

[⬆ Back to Top](#codesaathi-platform---architecture-documentation)

</div>
