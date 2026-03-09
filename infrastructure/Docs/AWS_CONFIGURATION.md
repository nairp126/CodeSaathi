# AWS Configuration Reference

Quick reference for AWS service configurations in CodeSaathi platform.

## IAM Permissions Required

### Minimum Permissions for Deployment

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "cloudformation:*",
        "lambda:*",
        "iam:*",
        "dynamodb:*",
        "s3:*",
        "elasticache:*",
        "cognito-idp:*",
        "ec2:*",
        "logs:*",
        "xray:*"
      ],
      "Resource": "*"
    }
  ]
}
```

## DynamoDB Configuration

### Users Table Schema

```
Table: codesaathi-users-{env}
Partition Key: user_id (String)
GSI: email-index
  - Partition Key: email (String)
Billing: PAY_PER_REQUEST
Encryption: Enabled
Backup: Point-in-time recovery enabled
```

### Context Table Schema

```
Table: codesaathi-context-{env}
Partition Key: user_id (String)
Sort Key: context_type (String)
Billing: PAY_PER_REQUEST
Encryption: Enabled
Backup: Point-in-time recovery enabled
```

### Queries Table Schema

```
Table: codesaathi-queries-{env}
Partition Key: query_id (String)
GSI: user_id-timestamp-index
  - Partition Key: user_id (String)
  - Sort Key: timestamp (String)
Billing: PAY_PER_REQUEST
Encryption: Enabled
Backup: Point-in-time recovery enabled
```

## S3 Bucket Configuration

### Code Samples Bucket

```
Bucket: codesaathi-code-samples-{env}-{account-id}
Encryption: AES256
Versioning: Enabled
Public Access: Blocked
Lifecycle: Delete old versions after 30 days
```

### Translations Bucket

```
Bucket: codesaathi-translations-{env}-{account-id}
Encryption: AES256
Versioning: Disabled
Public Access: Blocked
Lifecycle: Delete objects after 30 days (docs/ prefix)
```

## ElastiCache Configuration

### Redis Cluster

```
Node Type: cache.t3.micro
Engine: Redis 7.0
Nodes: 1 (single-node for dev)
Port: 6379
Encryption: In-transit enabled
Backup: Daily snapshots, 5-day retention
Maintenance Window: Sunday 05:00-06:00 UTC
Snapshot Window: 03:00-04:00 UTC
```

### Connection Details

- Endpoint: Available in CloudFormation outputs
- Port: 6379
- VPC: Private VPC (Lambda access only)
- Security Group: Allows port 6379 from Lambda SG

## Cognito Configuration

### User Pool Settings

```
Pool Name: codesaathi-users-{env}
Sign-in: Email
Auto-verify: Email
MFA: Optional (TOTP)
Password Policy:
  - Minimum length: 8
  - Require uppercase: Yes
  - Require lowercase: Yes
  - Require numbers: Yes
  - Require symbols: Yes
```

### User Pool Client

```
Client Name: codesaathi-web-client-{env}
Auth Flows:
  - USER_PASSWORD_AUTH
  - REFRESH_TOKEN_AUTH
  - USER_SRP_AUTH
Token Validity:
  - Access Token: 60 minutes
  - ID Token: 60 minutes
  - Refresh Token: 30 days
```

### Identity Providers

```
Google OAuth:
  - Provider: Google
  - Scopes: profile, email, openid
  - Attribute Mapping:
    - email → email
    - name → name
```

## VPC Configuration

### Network Layout

```
VPC CIDR: 10.0.0.0/16
Private Subnet 1: 10.0.1.0/24 (AZ-a)
Private Subnet 2: 10.0.2.0/24 (AZ-b)
```

### Security Groups

**Lambda Security Group:**
- Egress: All traffic to 0.0.0.0/0

**Cache Security Group:**
- Ingress: Port 6379 from Lambda SG

## Lambda Configuration

### Default Settings

```
Runtime: python3.11
Memory: 512 MB
Timeout: 30 seconds
VPC: Enabled (for Redis access)
Subnets: Private subnets
Security Group: Lambda SG
X-Ray: Enabled
```

### Environment Variables

```
POWERTOOLS_SERVICE_NAME: codesaathi
LOG_LEVEL: INFO
USERS_TABLE: codesaathi-users-{env}
CONTEXT_TABLE: codesaathi-context-{env}
QUERIES_TABLE: codesaathi-queries-{env}
CODE_SAMPLES_BUCKET: codesaathi-code-samples-{env}-{account-id}
TRANSLATIONS_BUCKET: codesaathi-translations-{env}-{account-id}
CACHE_ENDPOINT: {redis-endpoint}
```

## Bedrock Configuration

### Model Access Required

```
Models:
  - anthropic.claude-3-5-sonnet-20241022-v2:0
  - anthropic.claude-3-haiku-20240307-v1:0
  - amazon.titan-embed-text-v1 (optional)

Regions with Bedrock:
  - us-east-1 (N. Virginia)
  - us-west-2 (Oregon)
  - eu-west-1 (Ireland)
  - ap-southeast-1 (Singapore)
```

### Model Parameters

**Claude 3.5 Sonnet:**
```json
{
  "max_tokens": 2048,
  "temperature": 0.7,
  "top_p": 0.9
}
```

**Claude 3 Haiku:**
```json
{
  "max_tokens": 1000,
  "temperature": 0.5,
  "top_p": 0.9
}
```

## Amazon Translate Configuration

### Supported Languages

```
Source: English (en)
Targets:
  - Hindi (hi)
  - Tamil (ta)
  - Telugu (te)
  - Bengali (bn)
  - Marathi (mr)
  - Gujarati (gu)
```

### Custom Terminology (Optional)

Create custom terminology for technical terms:
```bash
aws translate import-terminology \
  --name codesaathi-tech-terms \
  --merge-strategy OVERWRITE \
  --terminology-data File=terminology.csv,Format=CSV
```

## CloudWatch Configuration

### Log Groups

```
/aws/lambda/codesaathi-*
Retention: 7 days (dev), 30 days (prod)
```

### Metrics

Custom metrics to publish:
- API request count
- Response latency
- Cache hit rate
- Bedrock token usage
- Error rate

### Alarms

```
High Error Rate:
  - Metric: Errors
  - Threshold: > 5%
  - Period: 5 minutes

Low Cache Hit Rate:
  - Metric: CacheHitRate
  - Threshold: < 30%
  - Period: 15 minutes

High Latency:
  - Metric: Duration
  - Threshold: > 2000ms
  - Period: 5 minutes
```

## X-Ray Configuration

### Tracing

```
Sampling Rate: 10% (dev), 5% (prod)
Trace Retention: 30 days
```

### Service Map

Enable tracing for:
- Lambda functions
- DynamoDB calls
- S3 operations
- Bedrock API calls
- Translate API calls

## Cost Estimates

### Development Environment

```
DynamoDB: $5-10/month (pay-per-request)
ElastiCache: $12/month (t3.micro)
Lambda: $5-20/month (depends on usage)
S3: $1-5/month (storage + requests)
Bedrock: Variable (token-based)
Data Transfer: $1-5/month
CloudWatch: $1-3/month

Total: ~$25-50/month
```

### Production Environment (Estimated)

```
DynamoDB: $50-200/month
ElastiCache: $50-100/month (t3.medium cluster)
Lambda: $100-500/month
S3: $10-50/month
Bedrock: $500-2000/month (depends on traffic)
Data Transfer: $50-200/month
CloudWatch: $10-30/month

Total: ~$770-3080/month
```

## Backup and Recovery

### DynamoDB

- Point-in-time recovery: Enabled
- Backup retention: 35 days
- On-demand backups: Manual

### S3

- Versioning: Enabled (code samples)
- Lifecycle policies: 30-day deletion
- Cross-region replication: Optional

### ElastiCache

- Daily snapshots: Enabled
- Retention: 5 days
- Manual snapshots: As needed

## Security Best Practices

### Encryption

- DynamoDB: At-rest encryption enabled
- S3: Server-side encryption (AES256)
- ElastiCache: In-transit encryption (TLS)
- Lambda: Environment variables encrypted

### Access Control

- IAM roles: Least privilege principle
- S3 buckets: Block public access
- VPC: Private subnets for sensitive resources
- Security groups: Minimal ingress rules

### Monitoring

- CloudWatch Logs: All Lambda functions
- X-Ray: Request tracing enabled
- CloudTrail: API call logging
- GuardDuty: Threat detection (optional)

## Troubleshooting Commands

### Check Stack Status

```bash
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev
```

### View Stack Events

```bash
aws cloudformation describe-stack-events \
  --stack-name codesaathi-platform-dev \
  --max-items 20
```

### Test DynamoDB

```bash
aws dynamodb scan \
  --table-name codesaathi-users-dev \
  --limit 10
```

### Test S3

```bash
aws s3 ls s3://codesaathi-code-samples-dev-{account-id}/
```

### Test Cognito

```bash
aws cognito-idp list-users \
  --user-pool-id {user-pool-id} \
  --limit 10
```

### Check Lambda Logs

```bash
aws logs tail /aws/lambda/codesaathi-explainer-dev --follow
```

### Test Bedrock Access

```bash
aws bedrock list-foundation-models \
  --region us-east-1
```

---

For detailed deployment instructions, see [README.md](../README.md) and [SETUP_GUIDE.md](../../docs/SETUP_GUIDE.md).
