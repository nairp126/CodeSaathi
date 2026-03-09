# CodeSaathi Lambda Functions

This directory contains all AWS Lambda function handlers and supporting services for the CodeSaathi platform.

## 📁 Directory Structure

```
lambda/
├── handler_*.py              # Lambda function handlers
├── *_service.py             # Business logic services
├── *_client.py              # AWS service clients
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Lambda Functions Status

### ✅ Production Ready (9 Functions)

| Function | Handler | Endpoint | Status |
|----------|---------|----------|--------|
| Code Explainer | `handler_code_explainer.py` | `POST /explain` | ✅ Working |
| Debug Assistant | `handler_debug_assistant.py` | `POST /debug` | ✅ Working |
| Hinglish Query | `handler_hinglish_query.py` | `POST /query` | ✅ Working |
| Authentication | `handler_authentication.py` | `/auth/*` | ✅ Working |
| Query History | `handler_query_history.py` | `GET /history` | ✅ Working |
| Code Review | `handler_code_review.py` | `POST /review` | ✅ Working |
| Translate Docs | `handler_translate_docs.py` | `POST /translate-docs` | ✅ Working |
| Learning Path | `handler_learning_path.py` + `handler_learning_path_worker.py` | `POST /learning-path`, `GET /learning-path/{pathId}` | ✅ Working |
| Progress Tracking | `handler_progress.py` | `POST /progress`, `GET /progress` | ✅ Working |

### ⚠️ Backend Complete, Frontend Pending (1 Function)

| Function | Handler | Endpoint | Status |
|----------|---------|----------|--------|
| Interview Bot | `handler_interview.py` | `POST /interview/*` | ⚠️ Backend Only |

## 📚 Function Details

### 1. Code Explainer
**File**: `handler_code_explainer.py`  
**Service**: `code_explainer_service.py`

Explains code in 6+ Indian languages with line-by-line breakdowns.

**Features**:
- Multi-language support (Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati)
- AWS Bedrock (Claude 3.5) integration
- S3 caching for performance
- DynamoDB logging

### 2. Debug Assistant
**File**: `handler_debug_assistant.py`  
**Service**: `debug_assistant_service.py`

Analyzes error messages and provides debugging guidance.

**Features**:
- Error explanation in native language
- Root cause analysis
- Fix suggestions with code examples
- Common pitfalls identification

### 3. Hinglish Query
**File**: `handler_hinglish_query.py`  
**Service**: `hinglish_query_parser.py`

Parses code-switched queries and generates solutions.

**Features**:
- Hinglish query parsing
- Code generation
- Explanation in preferred language
- Context-aware responses

### 4. Authentication
**File**: `handler_authentication.py`  
**Service**: `authentication_service.py`

Complete authentication system with multiple providers.

**Endpoints**:
- `POST /auth/signin` - Sign in
- `POST /auth/signup` - Sign up
- `POST /auth/verify` - Verify email
- `POST /auth/validate` - Validate token
- `POST /auth/guest` - Guest session
- `POST /auth/refresh` - Refresh token

**Features**:
- Email/password authentication
- Google OAuth integration
- Phone authentication
- Guest sessions
- JWT token management

### 5. Query History
**File**: `handler_query_history.py`

Retrieves user's query history with pagination.

**Features**:
- Query history retrieval
- Pagination support
- DynamoDB integration
- Decimal to float conversion

### 6. Code Review
**File**: `handler_code_review.py`  
**Service**: `code_review_service.py`

Reviews code quality and provides feedback.

**Features**:
- Code quality analysis
- Best practices suggestions
- Security vulnerability detection
- Performance optimization tips
- Feedback in native language

### 7. Translate Docs
**File**: `handler_translate_docs.py`

Translates technical documentation for Chrome extension.

**Features**:
- Real-time documentation translation
- Code block preservation
- S3 caching (30-day TTL)
- DynamoDB logging
- Technical term protection

### 8. Learning Path
**Files**: `handler_learning_path.py`, `handler_learning_path_worker.py`  
**Service**: `learning_path_engine.py`

Generates personalized 12-week learning paths.

**Features**:
- AI-powered curriculum design
- Async processing via SQS
- Progress tracking
- Personalized based on skill level
- JSON syntax auto-fixing

**Recent Fixes**:
- ✅ JSON parsing error fixed (2026-03-09)
- ✅ Added `_fix_json_syntax()` method
- ✅ Enhanced error recovery

**Note**: Translation disabled to avoid timeout

### 9. Progress Tracking
**File**: `handler_progress.py`

Tracks user progress through learning modules.

**Features**:
- Module completion tracking
- Assessment score recording
- Overall progress calculation
- Weak areas identification

### 10. Interview Bot
**File**: `handler_interview.py`  
**Service**: `interview_bot_service.py`

Conducts technical interviews with progressive difficulty.

**Endpoints**:
- `POST /interview/start` - Start interview
- `POST /interview/answer` - Submit answer
- `POST /interview/hint` - Request hint

**Features**:
- Progressive difficulty (easy → medium → hard)
- Hint system
- Answer evaluation
- Performance feedback

**Status**: ⚠️ Backend complete, frontend not implemented

## 🛠️ Supporting Services

### AWS Service Clients

#### BedrockClient (`bedrock_client.py`)
AWS Bedrock client with retry logic and streaming support.

**Features**:
- Converse API support
- Streaming responses
- Retry logic with exponential backoff
- Guardrails integration
- Model selection (Haiku, Sonnet)

**Usage**:
```python
from bedrock_client import BedrockClient, ModelType

client = BedrockClient()
response = client.converse(
    prompt="Explain this code",
    model_type=ModelType.SONNET,
    max_tokens=2000
)
```

#### DynamoDBClient (`dynamodb_client.py`)
DynamoDB client with single-table design.

**Features**:
- User context management
- Query history storage
- Learning path storage
- Progress tracking
- Decimal to float conversion

**Usage**:
```python
from dynamodb_client import DynamoDBClient

client = DynamoDBClient()
profile = client.get_user_profile('user123')
client.save_user_context(user_id, context_type, data)
```

#### TranslateClient (`translate_client.py`)
Amazon Translate client with code preservation.

**Features**:
- Multi-language support
- Code block preservation
- Technical term protection
- Batch translation

**Usage**:
```python
from translate_client import TranslateClient

client = TranslateClient()
translated = client.translate(text, target_language="hi")
```

#### CacheService (`cache_service.py`)
S3-based caching service.

**Features**:
- S3 storage
- TTL support
- Cache invalidation
- Deterministic key generation

**Usage**:
```python
from cache_service import CacheService

client = CacheService()
client.set(cache_type, value, *keys)
cached = client.get(cache_type, *keys)
```

### Utility Services

#### ModelSelector (`model_selector.py`)
Intelligent model selection for cost optimization.

**Features**:
- Query type analysis
- Cost optimization
- Performance tuning
- Model recommendation

#### XRayInstrumentation (`xray_instrumentation.py`)
Optional AWS X-Ray tracing.

**Features**:
- Distributed tracing
- Annotations and metadata
- Error tracking
- Performance monitoring

**Note**: Made optional to avoid import errors

#### ServiceFactory (`service_factory.py`)
Dependency injection and service initialization.

**Features**:
- Service initialization
- Shared instance management
- Dependency injection

## 📦 Dependencies

See `requirements.txt` for the complete list. Key dependencies:

```
boto3>=1.35.0              # AWS SDK
aws-xray-sdk>=2.12.0       # X-Ray tracing (optional)
pydantic>=2.0.0            # Data validation
python-jose>=3.3.0         # JWT handling
redis>=5.0.0               # Redis client
pytest>=8.3.0              # Testing
moto[all]>=5.0.0          # AWS mocking
```

## 🚀 Deployment

Deploy using AWS SAM:

```bash
cd infrastructure
sam build
sam deploy
```

Individual function deployment:
```bash
sam build {FunctionName}
sam deploy --no-confirm-changeset
```

## 🔧 Development

### Setup

```bash
# Activate virtual environment
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

### Local Testing

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_service_clients.py -v

# Run with coverage
pytest --cov=lambda tests/
```

### Environment Variables

Common variables (see `infrastructure/template.yaml` for complete list):

```bash
CONTEXT_TABLE=codesaathi-context-dev
QUERIES_TABLE=codesaathi-queries-dev
CACHE_BUCKET=codesaathi-cache-dev
BEDROCK_REGION=us-east-1
USER_POOL_ID=us-east-1_xxxxx
LEARNING_PATH_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/xxx/queue
```

## 📊 Monitoring

### CloudWatch Logs

View logs for a specific function:
```bash
aws logs tail /aws/lambda/codesaathi-{function-name}-dev --region ap-south-1 --follow
```

### CloudWatch Metrics

Key metrics to monitor:
- Invocations
- Duration
- Errors
- Throttles
- Concurrent Executions

### X-Ray Tracing

Enable X-Ray for distributed tracing:
```yaml
Tracing: Active  # In SAM template
```

## 🐛 Known Issues & Fixes

### ✅ Fixed Issues

#### 1. Learning Path JSON Parsing
- **Issue**: AI generating invalid JSON with syntax errors
- **Fix**: Added `_fix_json_syntax()` method
- **Status**: ✅ Deployed and working
- **Verification**: Check logs for "Successfully parsed JSON with 12 weeks"

#### 2. Query History Decimal Conversion
- **Issue**: DynamoDB Decimal types causing JSON errors
- **Fix**: Added `_convert_decimals_to_float()` method
- **Status**: ✅ Deployed and working

#### 3. X-Ray SDK Import Error
- **Issue**: Lambda failing due to missing aws-xray-sdk
- **Fix**: Made X-Ray SDK optional
- **Status**: ✅ Deployed and working

### ⚠️ Known Limitations

#### 1. DynamoDB Query Inefficiency
- **Issue**: `get_learning_path()` uses table scan
- **Impact**: Slower for large tables
- **Workaround**: Works fine for current scale
- **Future Fix**: Add GSI on `path_id`

#### 2. Translation Disabled for Learning Paths
- **Reason**: Avoid Lambda timeout (60s limit)
- **Impact**: Learning paths only in English
- **Future Fix**: Implement as async background process

## 📝 Recent Updates

- **2026-03-09**: Fixed JSON parsing for learning paths
- **2026-03-09**: Added Decimal to float conversion
- **2026-03-09**: Made X-Ray SDK optional
- **2026-03-08**: Implemented translate-docs endpoint
- **2026-03-08**: Added async processing for learning paths via SQS

## 🔗 Related Documentation

- [API Specification](../infrastructure/api-spec.yaml)
- [SAM Template](../infrastructure/template.yaml)
- [Architecture Guide](../docs/ARCHITECTURE.md)
- [Deployment Guide](../docs/COMPLETE_DEPLOYMENT_GUIDE.md)
- [Testing Guide](../docs/TESTING_GUIDE.md)
- [Developer Guide](../docs/DEVELOPER_GUIDE.md)

## 🤝 Contributing

When adding new Lambda functions:

1. Create handler file: `handler_{feature}.py`
2. Create service file: `{feature}_service.py` (if complex logic)
3. Add to `infrastructure/template.yaml`
4. Add endpoint to `infrastructure/api-spec.yaml`
5. Update this README
6. Add tests in `tests/`
7. Update API documentation

### Code Style

- Follow PEP 8
- Use type hints
- Add docstrings
- Handle errors gracefully
- Log important events
- Write unit tests

## 📞 Support

For issues or questions:

1. **Check logs**: `aws logs tail /aws/lambda/{function-name} --region ap-south-1 --follow`
2. **Review metrics**: CloudWatch dashboard
3. **Check DynamoDB**: Verify data consistency
4. **Test locally**: Use SAM local invoke
5. **Review documentation**: See links above

## 📈 Performance Tips

1. **Use appropriate models**: Haiku for simple tasks, Sonnet for complex
2. **Enable caching**: Reduces costs and improves response time
3. **Optimize memory**: Right-size Lambda memory allocation
4. **Use async processing**: For long-running tasks (>29s)
5. **Monitor cold starts**: Keep functions warm if needed
