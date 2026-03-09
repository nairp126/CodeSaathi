# CodeSaathi Monitoring and Observability Guide

This guide explains the monitoring and observability setup for the CodeSaathi platform, including CloudWatch dashboards, alarms, and X-Ray tracing.

## Overview

The CodeSaathi platform implements comprehensive monitoring using:
- **CloudWatch Dashboards**: Visual monitoring of key metrics
- **CloudWatch Alarms**: Automated alerting for critical issues
- **X-Ray Tracing**: Distributed tracing for request analysis
- **CloudWatch Logs**: Centralized logging for all Lambda functions

## CloudWatch Dashboards

### 1. API Metrics Dashboard

**Dashboard Name**: `codesaathi-api-metrics-{environment}`

**Widgets**:
- **Request Count and Errors**: Total requests, 4XX errors, 5XX errors
- **API Latency**: Average, P95, and P99 latency
- **Total API Requests (24h)**: Single value metric
- **API Error Rate (%)**: Calculated error rate percentage

**Use Cases**:
- Monitor overall API health
- Identify error spikes
- Track latency trends
- Verify SLA compliance (95% requests < 2 seconds)

### 2. Bedrock Usage Dashboard

**Dashboard Name**: `codesaathi-bedrock-usage-{environment}`

**Widgets**:
- **Token Usage**: Total, input, and output tokens
- **Model Distribution**: Haiku vs Sonnet call distribution
- **Estimated Costs**: Real-time cost estimation based on token usage
- **Bedrock Errors**: API errors and throttling events

**Use Cases**:
- Track AI model usage
- Monitor cost optimization (target: 60% Haiku, 40% Sonnet)
- Identify throttling issues
- Estimate monthly costs

### 3. Cache Performance Dashboard

**Dashboard Name**: `codesaathi-cache-performance-{environment}`

**Widgets**:
- **Cache Hits vs Misses**: Stacked view of cache performance
- **Cache Hit Rate (%)**: Percentage of requests served from cache
- **ElastiCache Performance**: CPU utilization and network traffic
- **Cache Response Time**: Average and P95 latency

**Use Cases**:
- Monitor cache effectiveness (target: >40% hit rate)
- Identify cache performance issues
- Track ElastiCache resource utilization
- Optimize cache TTL settings

### 4. User Engagement Dashboard

**Dashboard Name**: `codesaathi-user-engagement-{environment}`

**Widgets**:
- **User Activity**: Active users and new users
- **Queries Per User**: Average queries per user
- **Query Types Distribution**: Code explanations, debug queries, Hinglish queries
- **User Feedback**: Positive and negative feedback counts

**Use Cases**:
- Track user adoption
- Understand feature usage patterns
- Monitor user satisfaction
- Identify popular features

## CloudWatch Alarms

### Alarm Configuration

All alarms send notifications to the SNS topic: `codesaathi-alarms-{environment}`

### 1. API Error Rate Alarm

**Alarm Name**: `codesaathi-api-error-rate-{environment}`

**Trigger**: API 5XX error rate > 5%
**Evaluation**: 2 consecutive periods of 5 minutes
**Action**: Send SNS notification

**Response**:
1. Check CloudWatch Logs for error details
2. Review X-Ray traces for failing requests
3. Check Lambda function health
4. Verify downstream service availability (Bedrock, DynamoDB, ElastiCache)

### 2. Cache Hit Rate Alarm

**Alarm Name**: `codesaathi-cache-hit-rate-{environment}`

**Trigger**: Cache hit rate < 30%
**Evaluation**: 3 consecutive periods of 5 minutes
**Action**: Send SNS notification

**Response**:
1. Check ElastiCache cluster health
2. Review cache key generation logic
3. Verify TTL settings are appropriate
4. Check for cache eviction issues

### 3. Lambda Cold Start Alarm

**Alarm Name**: `codesaathi-lambda-cold-start-{environment}`

**Trigger**: Lambda duration > 3 seconds
**Evaluation**: 2 consecutive periods of 5 minutes
**Action**: Send SNS notification

**Response**:
1. Review Lambda function configuration (memory, timeout)
2. Consider provisioned concurrency for critical functions
3. Optimize function initialization code
4. Check VPC configuration (if applicable)

### 4. DynamoDB Throttling Alarm

**Alarm Name**: `codesaathi-dynamodb-throttling-{environment}`

**Trigger**: DynamoDB user errors > 5
**Evaluation**: 1 period of 5 minutes
**Action**: Send SNS notification

**Response**:
1. Check DynamoDB capacity settings
2. Review query patterns for hot partitions
3. Consider switching to on-demand billing
4. Implement exponential backoff in application code

### 5. Bedrock Error Alarm

**Alarm Name**: `codesaathi-bedrock-errors-{environment}`

**Trigger**: Bedrock errors > 10
**Evaluation**: 2 consecutive periods of 5 minutes
**Action**: Send SNS notification

**Response**:
1. Check Bedrock service health
2. Review error logs for specific error types
3. Verify model IDs are correct
4. Check IAM permissions for Bedrock access

### 6. Bedrock Throttling Alarm

**Alarm Name**: `codesaathi-bedrock-throttling-{environment}`

**Trigger**: Bedrock throttling events > 5
**Evaluation**: 1 period of 5 minutes
**Action**: Send SNS notification

**Response**:
1. Request quota increase from AWS
2. Implement exponential backoff with jitter
3. Consider request queuing
4. Review usage patterns for optimization

### 7. High Latency Alarm

**Alarm Name**: `codesaathi-high-latency-{environment}`

**Trigger**: API latency P95 > 2 seconds
**Evaluation**: 2 consecutive periods of 5 minutes
**Action**: Send SNS notification

**Response**:
1. Check X-Ray traces for slow components
2. Review Bedrock response times
3. Check cache performance
4. Verify network connectivity

## X-Ray Tracing

### Overview

X-Ray tracing is enabled on all Lambda functions to provide distributed tracing across the entire request flow.

### Instrumentation

All Lambda handlers include:
- **Automatic tracing**: AWS SDK calls, HTTP requests
- **Custom subsegments**: Key operations (parse_request, validate_input, generate_explanation, etc.)
- **Annotations**: Indexed metadata for filtering (service, operation, cached, model_used, etc.)
- **Metadata**: Additional context (request parameters, response details, errors)

### Annotations (Indexed)

These can be used to filter traces in X-Ray console:

- `service`: Service name (code_explainer, debug_assistant, hinglish_query, authentication)
- `operation`: Operation type (explain_code, analyze_error, parse_and_solve, signin, etc.)
- `cached`: Whether response was from cache (true/false)
- `model_used`: AI model used (haiku/sonnet)
- `multi_turn`: Whether debug session is multi-turn (true/false)
- `auth_method`: Authentication method (email/google/phone/guest)
- `success`: Whether request succeeded (true/false)
- `error`: Error type if request failed

### Metadata (Not Indexed)

Additional context stored in traces:

- **request**: language, user_id, code_length, query_length, etc.
- **response**: cached, model_used, conversation_id, status_code, latency_ms
- **intent**: programming_task, programming_language, difficulty_level (for Hinglish queries)
- **error**: exception details

### Using X-Ray Console

1. **Service Map**: Visualize request flow across services
2. **Traces**: View individual request traces
3. **Analytics**: Query traces using filter expressions
4. **Insights**: Identify anomalies and performance issues

### Example Filter Expressions

```
# Find all cached responses
annotation.cached = "true"

# Find slow requests
responsetime > 2

# Find requests using Sonnet model
annotation.model_used = "sonnet"

# Find failed requests
annotation.success = "false"

# Find multi-turn debug sessions
annotation.multi_turn = "true" AND annotation.service = "debug_assistant"

# Find requests with specific error
annotation.error = "internal_error"
```

## Custom Metrics

### Namespace: CodeSaathi

All custom metrics are published to the `CodeSaathi` namespace with service-specific sub-namespaces:

- `CodeSaathi/CodeExplainer`
- `CodeSaathi/DebugAssistant`
- `CodeSaathi/HinglishQuery`
- `CodeSaathi/Authentication`

### Metrics Published

**Cache Metrics**:
- `CacheHits`: Number of cache hits
- `CacheMisses`: Number of cache misses
- `CacheLatency`: Cache response time

**Bedrock Metrics**:
- `BedrockTokensUsed`: Total tokens consumed
- `BedrockInputTokens`: Input tokens
- `BedrockOutputTokens`: Output tokens
- `BedrockHaikuCalls`: Calls to Haiku model
- `BedrockSonnetCalls`: Calls to Sonnet model
- `BedrockErrors`: Bedrock API errors
- `BedrockThrottling`: Throttling events

**User Metrics**:
- `ActiveUsers`: Number of active users
- `NewUsers`: Number of new users
- `QueriesPerUser`: Average queries per user
- `CodeExplanationQueries`: Code explanation requests
- `DebugQueries`: Debug assistance requests
- `HinglishQueries`: Hinglish query requests
- `UserFeedbackPositive`: Positive feedback count
- `UserFeedbackNegative`: Negative feedback count

**Service-Specific Metrics**:
- `CodeExplanationLatency`: Code explanation response time
- `CodeExplanationCacheHitRate`: Cache hit rate for explanations
- `CodeExplanationSuccess`: Success rate
- `DebugAssistantLatency`: Debug assistant response time
- `DebugAssistantSuccess`: Success rate
- `DebugAssistantMultiTurn`: Multi-turn conversation count
- `HinglishQueryLatency`: Hinglish query response time
- `HinglishQueryCacheHitRate`: Cache hit rate for queries
- `HinglishQuerySuccess`: Success rate
- `Authentication_Signin`: Sign-in attempts
- `Authentication_Signup`: Sign-up attempts
- `Authentication_Validate`: Token validation attempts
- `Authentication_Guest`: Guest session creations

## Monitoring Best Practices

### 1. Regular Dashboard Review

- Check dashboards daily for anomalies
- Review weekly trends for capacity planning
- Set up automated reports for stakeholders

### 2. Alarm Response

- Document alarm response procedures
- Set up on-call rotation for critical alarms
- Review and tune alarm thresholds regularly

### 3. X-Ray Analysis

- Review slow traces weekly
- Identify optimization opportunities
- Track performance improvements over time

### 4. Cost Monitoring

- Monitor Bedrock token usage daily
- Track cache hit rate for cost optimization
- Review DynamoDB and ElastiCache costs monthly

### 5. User Experience

- Monitor P95 latency to ensure SLA compliance
- Track user feedback trends
- Identify and address common error patterns

## Troubleshooting Guide

### High Latency

1. Check X-Ray traces for slow components
2. Review cache hit rate
3. Check Bedrock response times
4. Verify network connectivity
5. Review Lambda function configuration

### High Error Rate

1. Check CloudWatch Logs for error details
2. Review X-Ray traces for error patterns
3. Verify downstream service health
4. Check IAM permissions
5. Review recent deployments

### Low Cache Hit Rate

1. Check ElastiCache cluster health
2. Review cache key generation
3. Verify TTL settings
4. Check for cache eviction
5. Review query patterns

### High Costs

1. Review Bedrock token usage
2. Check model distribution (Haiku vs Sonnet)
3. Verify cache effectiveness
4. Review DynamoDB capacity settings
5. Optimize query patterns

## SNS Notification Setup

To receive alarm notifications:

1. Subscribe to SNS topic: `codesaathi-alarms-{environment}`
2. Confirm subscription via email
3. Configure notification preferences (email, SMS, Lambda, etc.)

Example AWS CLI command:
```bash
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:ACCOUNT_ID:codesaathi-alarms-dev \
  --protocol email \
  --notification-endpoint your-email@example.com
```

## Accessing Dashboards

### AWS Console

1. Navigate to CloudWatch console
2. Select "Dashboards" from left menu
3. Choose the dashboard you want to view:
   - `codesaathi-api-metrics-{environment}`
   - `codesaathi-bedrock-usage-{environment}`
   - `codesaathi-cache-performance-{environment}`
   - `codesaathi-user-engagement-{environment}`

### AWS CLI

```bash
# List all dashboards
aws cloudwatch list-dashboards

# Get dashboard details
aws cloudwatch get-dashboard --dashboard-name codesaathi-api-metrics-dev
```

## Accessing X-Ray Traces

### AWS Console

1. Navigate to X-Ray console
2. Select "Service map" to view architecture
3. Select "Traces" to view individual requests
4. Use filter expressions to find specific traces

### AWS CLI

```bash
# Get service graph
aws xray get-service-graph --start-time 2024-01-01T00:00:00Z --end-time 2024-01-02T00:00:00Z

# Get trace summaries
aws xray get-trace-summaries --start-time 2024-01-01T00:00:00Z --end-time 2024-01-02T00:00:00Z
```

## Performance Targets

- **API Latency**: 95% of requests < 2 seconds
- **Cache Hit Rate**: > 40%
- **API Error Rate**: < 5%
- **Uptime**: > 99.5%
- **Model Distribution**: 60% Haiku, 40% Sonnet
- **Cost per User**: < ₹10/month

## Support

For monitoring-related issues:
1. Check this guide for troubleshooting steps
2. Review CloudWatch Logs and X-Ray traces
3. Contact the DevOps team if issues persist
