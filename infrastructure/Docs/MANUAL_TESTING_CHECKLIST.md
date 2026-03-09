# Manual Testing Checklist - Checkpoint 11

This checklist guides you through manual testing of all deployed infrastructure components.

## Pre-Testing Setup

### 1. Get Stack Outputs

```bash
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query "Stacks[0].Outputs" \
  --output table
```

Save these values:
- [ ] API Gateway URL: `_______________________________`
- [ ] User Pool ID: `_______________________________`
- [ ] User Pool Client ID: `_______________________________`
- [ ] Cache Endpoint: `_______________________________`

### 2. Install Testing Tools

- [ ] curl installed and working
- [ ] jq installed (for JSON parsing)
- [ ] Postman installed (optional)

## Testing Checklist

### A. Infrastructure Verification

#### A1. CloudFormation Stack
- [ ] Stack status is `CREATE_COMPLETE` or `UPDATE_COMPLETE`
- [ ] No failed resources in stack
- [ ] All outputs are populated

**Command:**
```bash
aws cloudformation describe-stacks --stack-name codesaathi-platform-dev
```

#### A2. Lambda Functions
- [ ] Code Explainer function exists and is Active
- [ ] Debug Assistant function exists and is Active
- [ ] Hinglish Query function exists and is Active
- [ ] Authentication function exists and is Active

**Commands:**
```bash
aws lambda get-function --function-name codesaathi-code-explainer-dev
aws lambda get-function --function-name codesaathi-debug-assistant-dev
aws lambda get-function --function-name codesaathi-hinglish-query-dev
aws lambda get-function --function-name codesaathi-authentication-dev
```

#### A3. DynamoDB Tables
- [ ] Users table exists and is ACTIVE
- [ ] Context table exists and is ACTIVE
- [ ] Queries table exists and is ACTIVE
- [ ] All tables have encryption enabled
- [ ] Point-in-time recovery enabled

**Commands:**
```bash
aws dynamodb describe-table --table-name codesaathi-users-dev
aws dynamodb describe-table --table-name codesaathi-context-dev
aws dynamodb describe-table --table-name codesaathi-queries-dev
```

#### A4. S3 Buckets
- [ ] Code samples bucket exists
- [ ] Translations bucket exists
- [ ] Both buckets have encryption enabled
- [ ] Public access is blocked

**Commands:**
```bash
aws s3 ls | grep codesaathi
aws s3api get-bucket-encryption --bucket codesaathi-code-samples-dev-ACCOUNT_ID
```

#### A5. ElastiCache Redis
- [ ] Cache cluster exists
- [ ] Status is `available`
- [ ] Endpoint is accessible from Lambda

**Command:**
```bash
aws elasticache describe-cache-clusters --show-cache-node-info
```

#### A6. Cognito User Pool
- [ ] User Pool exists
- [ ] Status is `Enabled`
- [ ] Email verification enabled
- [ ] Password policy configured

**Command:**
```bash
aws cognito-idp describe-user-pool --user-pool-id USER_POOL_ID
```

#### A7. API Gateway
- [ ] REST API exists
- [ ] Stage deployed (dev)
- [ ] CORS configured
- [ ] Rate limiting configured (100 req/min)

**Command:**
```bash
aws apigateway get-rest-apis
aws apigateway get-stages --rest-api-id API_ID
```

### B. Authentication Flow Testing

#### B1. Create Test User
- [ ] User created successfully in Cognito
- [ ] Email: `testuser@example.com`
- [ ] Password set to permanent

**Commands:**
```bash
aws cognito-idp admin-create-user \
  --user-pool-id USER_POOL_ID \
  --username testuser@example.com \
  --user-attributes Name=email,Value=testuser@example.com Name=name,Value="Test User" \
  --temporary-password TempPass123! \
  --message-action SUPPRESS

aws cognito-idp admin-set-user-password \
  --user-pool-id USER_POOL_ID \
  --username testuser@example.com \
  --password TestPass123! \
  --permanent
```

**Result:** User created ✅ / Failed ❌

#### B2. Sign In and Get Token
- [ ] Can authenticate with email/password
- [ ] Receives valid JWT token
- [ ] Token contains user claims

**Command:**
```bash
aws cognito-idp initiate-auth \
  --auth-flow USER_PASSWORD_AUTH \
  --client-id CLIENT_ID \
  --auth-parameters USERNAME=testuser@example.com,PASSWORD=TestPass123!
```

**Save Token:** `_______________________________`

**Result:** Token received ✅ / Failed ❌

#### B3. Validate Token
- [ ] Token validation succeeds
- [ ] Returns user information

**Test with curl:**
```bash
curl -X POST "$API_URL/auth" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "validate",
    "token": "YOUR_TOKEN_HERE"
  }'
```

**Result:** Validation successful ✅ / Failed ❌

### C. API Endpoint Testing

#### C1. Code Explainer Endpoint

**Test 1: Without Authentication (Should Fail)**
- [ ] Returns HTTP 401 Unauthorized

```bash
curl -X POST "$API_URL/explain" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def hello(): print(\"Hello\")",
    "query": "Explain this",
    "language": "hi",
    "user_id": "test"
  }' \
  -w "\nHTTP Status: %{http_code}\n"
```

**Expected:** HTTP 401 ✅ / Different status ❌

**Test 2: With Authentication**
- [ ] Returns HTTP 200 or appropriate response
- [ ] Response contains explanation (or error if Bedrock not configured)

```bash
curl -X POST "$API_URL/explain" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "code": "def factorial(n):\n    if n == 0:\n        return 1\n    return n * factorial(n-1)",
    "query": "Explain this function",
    "language": "hi",
    "user_id": "testuser@example.com"
  }'
```

**Result:** Success ✅ / Failed ❌
**Response Time:** _______ ms

#### C2. Debug Assistant Endpoint

**Test 1: Without Authentication (Should Fail)**
- [ ] Returns HTTP 401 Unauthorized

```bash
curl -X POST "$API_URL/debug" \
  -H "Content-Type: application/json" \
  -d '{
    "error_message": "NameError: name x is not defined",
    "code": "print(x)",
    "language": "hi",
    "user_id": "test"
  }' \
  -w "\nHTTP Status: %{http_code}\n"
```

**Expected:** HTTP 401 ✅ / Different status ❌

**Test 2: With Authentication**
- [ ] Returns HTTP 200 or appropriate response
- [ ] Response contains debug help

```bash
curl -X POST "$API_URL/debug" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "error_message": "NameError: name x is not defined",
    "code": "def test():\n    print(x)\n\ntest()",
    "language": "hi",
    "user_id": "testuser@example.com"
  }'
```

**Result:** Success ✅ / Failed ❌
**Response Time:** _______ ms

#### C3. Hinglish Query Endpoint

**Test 1: Without Authentication (Should Fail)**
- [ ] Returns HTTP 401 Unauthorized

```bash
curl -X POST "$API_URL/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "array me duplicate kaise remove kare",
    "user_language": "hi"
  }' \
  -w "\nHTTP Status: %{http_code}\n"
```

**Expected:** HTTP 401 ✅ / Different status ❌

**Test 2: With Authentication**
- [ ] Returns HTTP 200 or appropriate response
- [ ] Response contains solution

```bash
curl -X POST "$API_URL/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "query": "Python mein list ko sort kaise karte hain",
    "user_language": "hi"
  }'
```

**Result:** Success ✅ / Failed ❌
**Response Time:** _______ ms

#### C4. Authentication Endpoint

**Test 1: Sign Up**
- [ ] Can create new user
- [ ] Returns success response

```bash
curl -X POST "$API_URL/auth" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "signup",
    "email": "newuser@example.com",
    "password": "NewPass123!",
    "name": "New User",
    "preferred_language": "hi"
  }'
```

**Result:** Success ✅ / Failed ❌

**Test 2: Sign In**
- [ ] Can sign in with credentials
- [ ] Returns JWT token

```bash
curl -X POST "$API_URL/auth" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "signin",
    "email": "testuser@example.com",
    "password": "TestPass123!"
  }'
```

**Result:** Success ✅ / Failed ❌

**Test 3: Guest Session**
- [ ] Can create guest session
- [ ] Returns limited access token

```bash
curl -X POST "$API_URL/auth" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "guest"
  }'
```

**Result:** Success ✅ / Failed ❌

### D. Rate Limiting Testing

#### D1. Rapid Request Test
- [ ] Can send ~100 requests successfully
- [ ] Starts receiving HTTP 429 after limit
- [ ] Rate limit resets after 1 minute

**Test Script:**
```bash
for i in {1..150}; do
  STATUS=$(curl -X POST "$API_URL/auth" \
    -H "Content-Type: application/json" \
    -d '{"action":"test"}' \
    -s -o /dev/null -w "%{http_code}")
  echo "Request $i: HTTP $STATUS"
  if [ "$STATUS" == "429" ]; then
    echo "Rate limit triggered at request $i"
    break
  fi
done
```

**Results:**
- First 429 at request #: _______
- Rate limiting working: ✅ / ❌

### E. CloudWatch Logs Verification

#### E1. Lambda Function Logs
- [ ] Code Explainer logs exist
- [ ] Debug Assistant logs exist
- [ ] Hinglish Query logs exist
- [ ] Authentication logs exist
- [ ] No error messages in logs
- [ ] Request/response logging working

**Commands:**
```bash
# View recent logs
aws logs tail /aws/lambda/codesaathi-code-explainer-dev --since 1h
aws logs tail /aws/lambda/codesaathi-debug-assistant-dev --since 1h
aws logs tail /aws/lambda/codesaathi-hinglish-query-dev --since 1h
aws logs tail /aws/lambda/codesaathi-authentication-dev --since 1h
```

**Check for:**
- [ ] Function initialization messages
- [ ] Request received logs
- [ ] Response sent logs
- [ ] No unhandled exceptions
- [ ] No timeout errors

#### E2. API Gateway Logs
- [ ] API Gateway execution logs enabled
- [ ] Request/response logging working
- [ ] Error logs captured

**Command:**
```bash
aws logs tail /aws/apigateway/codesaathi-api-dev --since 1h
```

### F. AWS Service Integration Verification

#### F1. Bedrock Access
- [ ] Claude 3.5 Sonnet accessible
- [ ] Claude 3 Haiku accessible
- [ ] Model access approved

**Command:**
```bash
aws bedrock list-foundation-models \
  --region us-east-1 \
  --query "modelSummaries[?contains(modelId, 'claude')].[modelId, modelName]" \
  --output table
```

**Note:** If models not accessible, request access in Bedrock console.

#### F2. DynamoDB Operations
- [ ] Can write to Users table
- [ ] Can read from Users table
- [ ] Can write to Context table
- [ ] Can write to Queries table

**Test Commands:**
```bash
# Write test item
aws dynamodb put-item \
  --table-name codesaathi-users-dev \
  --item '{"user_id": {"S": "test-123"}, "email": {"S": "test@test.com"}}'

# Read test item
aws dynamodb get-item \
  --table-name codesaathi-users-dev \
  --key '{"user_id": {"S": "test-123"}}'

# Delete test item
aws dynamodb delete-item \
  --table-name codesaathi-users-dev \
  --key '{"user_id": {"S": "test-123"}}'
```

#### F3. S3 Operations
- [ ] Can upload to code samples bucket
- [ ] Can read from code samples bucket
- [ ] Can upload to translations bucket

**Test Commands:**
```bash
# Create test file
echo "test content" > test.txt

# Upload
aws s3 cp test.txt s3://codesaathi-code-samples-dev-ACCOUNT_ID/test/

# Download
aws s3 cp s3://codesaathi-code-samples-dev-ACCOUNT_ID/test/test.txt downloaded.txt

# Delete
aws s3 rm s3://codesaathi-code-samples-dev-ACCOUNT_ID/test/test.txt
rm test.txt downloaded.txt
```

#### F4. ElastiCache Connectivity
- [ ] Lambda can connect to Redis
- [ ] Cache operations work (check Lambda logs)

**Note:** This is verified through Lambda function execution logs.

### G. Performance Testing

#### G1. Response Time Verification
- [ ] Code Explainer responds in < 5 seconds (without Bedrock)
- [ ] Debug Assistant responds in < 5 seconds (without Bedrock)
- [ ] Hinglish Query responds in < 5 seconds (without Bedrock)
- [ ] Authentication responds in < 1 second

**Measure with:**
```bash
time curl -X POST "$API_URL/auth" \
  -H "Content-Type: application/json" \
  -d '{"action":"signin","email":"testuser@example.com","password":"TestPass123!"}'
```

#### G2. Lambda Cold Start
- [ ] Cold start time < 5 seconds
- [ ] Warm invocations < 1 second

**Check in CloudWatch Logs:**
- Look for "Init Duration" in logs
- Compare first invocation vs subsequent

### H. Security Verification

#### H1. Encryption
- [ ] DynamoDB tables encrypted at rest
- [ ] S3 buckets encrypted
- [ ] API Gateway uses HTTPS only
- [ ] ElastiCache encryption enabled

#### H2. Access Control
- [ ] Cannot access protected endpoints without auth
- [ ] Invalid tokens rejected
- [ ] Expired tokens rejected
- [ ] Guest sessions have limited access

#### H3. Network Security
- [ ] Lambda in private VPC
- [ ] Redis only accessible from Lambda
- [ ] Security groups properly configured
- [ ] No public access to databases

## Summary

### Overall Status

Total Tests: _______
Passed: _______
Failed: _______
Skipped: _______

### Critical Issues Found

1. _______________________________
2. _______________________________
3. _______________________________

### Non-Critical Issues Found

1. _______________________________
2. _______________________________
3. _______________________________

### Recommendations

1. _______________________________
2. _______________________________
3. _______________________________

### Sign-Off

- [ ] All critical tests passed
- [ ] All infrastructure components verified
- [ ] Authentication flow working end-to-end
- [ ] Rate limiting verified
- [ ] CloudWatch logs checked
- [ ] Ready to proceed to Task 12

**Tested By:** _______________________________
**Date:** _______________________________
**Time Spent:** _______ minutes

---

## Next Steps

Once all tests pass:
1. Mark Task 11 as complete in tasks.md
2. Save this completed checklist for documentation
3. Proceed to Task 12: Implement React web application frontend

