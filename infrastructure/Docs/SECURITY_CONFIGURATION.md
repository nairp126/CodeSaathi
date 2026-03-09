# Security Configuration Guide

This document describes the security configurations implemented in the CodeSaathi platform.

## Encryption at Rest

### DynamoDB Tables
All DynamoDB tables have server-side encryption enabled using AWS-managed keys (SSE):
- `codesaathi-users-${Environment}`: User profiles and preferences
- `codesaathi-context-${Environment}`: User context and learning history
- `codesaathi-queries-${Environment}`: Query history and analytics

Configuration:
```yaml
SSESpecification:
  SSEEnabled: true
```

### S3 Buckets
All S3 buckets use AES-256 server-side encryption:
- `codesaathi-code-samples-${Environment}`: Code samples library
- `codesaathi-translations-${Environment}`: Cached translations
- `codesaathi-frontend-${Environment}`: Frontend static assets
- `codesaathi-cloudfront-logs-${Environment}`: CloudFront access logs

Configuration:
```yaml
BucketEncryption:
  ServerSideEncryptionConfiguration:
    - ServerSideEncryptionByDefault:
        SSEAlgorithm: AES256
```

### ElastiCache Redis
ElastiCache cluster has both at-rest and in-transit encryption enabled:
- At-rest encryption: Enabled using AWS-managed keys
- In-transit encryption: TLS 1.2+ required for all connections

Configuration:
```yaml
AtRestEncryptionEnabled: true
TransitEncryptionEnabled: true
```

## Encryption in Transit

### API Gateway
All API endpoints enforce HTTPS/TLS:
- Minimum TLS version: TLS 1.2
- Regional endpoint configuration
- HTTPS-only access (HTTP requests are not supported)

The API Gateway automatically enforces HTTPS. HTTP requests will receive a 403 Forbidden response.

### ElastiCache Redis
TLS encryption is enforced for all Redis connections:
- TLS version: 1.2+
- Certificate validation: Required
- Configuration via environment variables:
  - `CACHE_TLS_ENABLED=true`
  - `CACHE_ENDPOINT`: Redis endpoint
  - `CACHE_PORT=6379`

Lambda functions use the `service_factory.py` module to initialize cache connections with TLS:
```python
from service_factory import create_cache_service

cache_service = create_cache_service()  # Automatically uses TLS in production
```

### DynamoDB
All DynamoDB connections use HTTPS/TLS by default through boto3:
- TLS version: 1.2+
- AWS SDK handles encryption automatically
- No additional configuration required

### AWS Bedrock
All Bedrock API calls use HTTPS/TLS by default through boto3:
- TLS version: 1.2+
- AWS SDK handles encryption automatically
- No additional configuration required

### Amazon Translate
All Translate API calls use HTTPS/TLS by default through boto3:
- TLS version: 1.2+
- AWS SDK handles encryption automatically
- No additional configuration required

### CloudFront
CloudFront distribution enforces HTTPS:
- Viewer protocol policy: `redirect-to-https` for frontend
- Viewer protocol policy: `https-only` for API endpoints
- Minimum TLS version: TLSv1.2_2021
- Origin protocol policy: `https-only` for API Gateway origin

Configuration:
```yaml
ViewerCertificate:
  CloudFrontDefaultCertificate: true
  MinimumProtocolVersion: TLSv1.2_2021

DefaultCacheBehavior:
  ViewerProtocolPolicy: redirect-to-https

CacheBehaviors:
  - PathPattern: /api/*
    ViewerProtocolPolicy: https-only
```

## AWS WAF Protection

### Web Application Firewall Rules
The platform uses AWS WAF with the following protections:

1. **AWS Managed Rules - Core Rule Set (CRS)**
   - Protects against common web exploits
   - OWASP Top 10 vulnerabilities
   - SQL injection, XSS, LFI, RFI

2. **AWS Managed Rules - Known Bad Inputs**
   - Blocks requests with known malicious patterns
   - Protects against known CVEs

3. **AWS Managed Rules - SQL Injection Protection**
   - Additional SQL injection detection
   - Database-specific attack patterns

4. **Rate Limiting**
   - Limit: 2000 requests per 5 minutes per IP
   - Response: 429 Too Many Requests
   - Protects against DDoS attacks

5. **Request Body Size Constraint**
   - Maximum size: 10 MB
   - Response: 413 Payload Too Large
   - Prevents resource exhaustion

6. **Suspicious User Agent Blocking**
   - Blocks known bot/crawler/scanner user agents
   - Reduces automated attacks

### WAF Logging
All blocked requests are logged to CloudWatch:
- Log group: `/aws/wafv2/codesaathi-${Environment}`
- Retention: 30 days
- Includes: Blocked requests, rate limit violations, rule matches

### WAF Metrics and Alarms
CloudWatch alarms monitor WAF activity:
- `codesaathi-waf-blocked-requests-${Environment}`: Alerts when >100 requests blocked in 5 minutes
- `codesaathi-waf-rate-limit-${Environment}`: Alerts when rate limiting is triggered frequently

## Bedrock Guardrails

### Content Filtering
Bedrock guardrails protect against harmful outputs:
- PII detection and redaction
- Harmful content filtering
- Topic restrictions

Configuration is applied at the Bedrock API level (see subtask 16.3 for implementation).

## Authentication and Authorization

### Cognito User Pool
User authentication uses AWS Cognito with:
- Password policy: Minimum 8 characters, uppercase, lowercase, numbers, symbols
- MFA: Optional software token MFA
- Account recovery: Email-based recovery
- Token validity:
  - Access token: 60 minutes
  - ID token: 60 minutes
  - Refresh token: 30 days

### JWT Token Validation
All protected API endpoints require valid JWT tokens:
- Token validation via Cognito authorizer
- Automatic token expiration handling
- Session management via ElastiCache (30-minute TTL)

### Role-Based Access Control
User roles determine feature access:
- Free tier: Limited queries per day
- Pro tier: Unlimited queries
- Guest sessions: Very limited access (10 queries/day)

## Network Security

### VPC Configuration
Lambda functions run in a VPC with:
- Private subnets only (no public IP addresses)
- Security groups with minimal ingress rules
- NAT Gateway for outbound internet access (AWS API calls)

### Security Groups
- **Lambda Security Group**: Allows outbound traffic only
- **ElastiCache Security Group**: Allows inbound traffic only from Lambda security group on port 6379

### Public Access Blocking
All S3 buckets have public access blocked:
```yaml
PublicAccessBlockConfiguration:
  BlockPublicAcls: true
  BlockPublicPolicy: true
  IgnorePublicAcls: true
  RestrictPublicBuckets: true
```

## Monitoring and Compliance

### CloudWatch Alarms
Security-related alarms:
- API error rate > 5%
- Bedrock API errors
- DynamoDB throttling (potential attack)
- WAF blocked requests spike
- Rate limiting triggered

### X-Ray Tracing
All requests are traced for security analysis:
- Request path visualization
- Error tracking
- Performance bottleneck identification

### Audit Logging
All API requests are logged:
- CloudWatch Logs for Lambda functions
- API Gateway access logs
- WAF logs for blocked requests
- DynamoDB item-level logging (optional)

## Security Best Practices

### For Developers
1. Always use `service_factory.py` to initialize services (ensures TLS is enabled)
2. Never log sensitive data (passwords, tokens, PII)
3. Validate all user inputs before processing
4. Use parameterized queries for DynamoDB (prevent injection)
5. Implement proper error handling (don't expose internal details)

### For Operations
1. Rotate credentials regularly
2. Monitor CloudWatch alarms
3. Review WAF logs for attack patterns
4. Keep Lambda runtime and dependencies updated
5. Enable MFA for AWS console access
6. Use least-privilege IAM policies

### For Deployment
1. Always deploy to VPC (never public Lambda)
2. Enable encryption at rest for all data stores
3. Use HTTPS/TLS for all connections
4. Configure WAF before exposing APIs
5. Test security configurations in staging first

## Compliance Considerations

### Data Protection
- All data encrypted at rest and in transit
- PII detection and redaction via Bedrock guardrails
- User data stored in India region (if applicable)
- GDPR-compliant data handling

### Access Control
- Multi-factor authentication available
- Role-based access control
- Session timeout enforcement
- Audit logging for all access

### Incident Response
- CloudWatch alarms for security events
- WAF automatic blocking of attacks
- X-Ray tracing for forensic analysis
- SNS notifications for critical alerts

## Testing Security

See `tests/test_security_validation.py` for security validation tests:
- HTTPS enforcement
- Authentication requirement
- Rate limiting
- Input validation
- Error handling

Run security tests:
```bash
pytest tests/test_security_validation.py -v
```

## References

- [AWS Security Best Practices](https://aws.amazon.com/security/best-practices/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [AWS WAF Documentation](https://docs.aws.amazon.com/waf/)
- [AWS Encryption SDK](https://docs.aws.amazon.com/encryption-sdk/)
