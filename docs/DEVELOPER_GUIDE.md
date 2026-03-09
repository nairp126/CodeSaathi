# CodeSaathi Platform - Developer Quick Reference

**Quick access to common commands, file locations, and development workflows**

---

## 🚀 Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd codesaathi-platform

# Windows
script/setup.bat

# Unix/Linux/macOS
chmod +x script/setup.sh && ./script/setup.sh

# Activate environment
source venv/bin/activate  # Unix
venv\Scripts\activate     # Windows
```

---

## 📁 Project Structure

```
codesaathi-platform/
├── lambda/                          # Backend services
│   ├── bedrock_client.py           # AWS Bedrock wrapper
│   ├── translate_client.py         # Amazon Translate wrapper
│   ├── dynamodb_client.py          # DynamoDB wrapper
│   ├── cache_service.py            # Redis cache with circuit breaker
│   └── README.md                   # Service client docs
│
├── frontend/                        # React web application
│   ├── src/                        # Source code
│   └── README.md                   # Frontend docs
│
├── chrome-extension/                # Browser extension
│   ├── manifest.json               # Extension config
│   └── README.md                   # Extension docs
│
├── tests/                           # Test files
│   ├── test_service_clients.py     # Unit tests for clients
│   └── ...
│
├── infrastructure/                  # AWS infrastructure
│   ├── template.yaml               # SAM template
│   ├── deploy.sh / deploy.bat      # Deployment scripts
│   └── README.md                   # Infrastructure docs
│
├── .kiro/specs/codesaathi-platform/ # Project specs
│   ├── requirements.md             # Requirements document
│   ├── design.md                   # Design document
│   └── tasks.md                    # Task list
│
├── PROJECT_PROGRESS.md             # Detailed progress report
├── STATUS_SUMMARY.md               # Quick status overview
├── ROADMAP.md                      # Development roadmap
└── README.md                       # Main documentation
```

---

## 🧪 Testing Commands

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_service_clients.py -v

# Run with coverage
pytest --cov=lambda --cov-report=html

# Run property-based tests only
pytest -m property

# Run integration tests only
pytest -m integration

# Run without coverage (faster)
pytest --no-cov

# Run specific test
pytest tests/test_service_clients.py::TestBedrockClient::test_initialization
```

---

## 🔧 Development Commands

### Python Environment

```bash
# Activate virtual environment
source venv/bin/activate  # Unix
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Update dependencies
pip freeze > requirements.txt

# Check Python version
python --version  # Should be 3.11+
```

### AWS Commands

```bash
# Configure AWS credentials
aws configure

# Check current configuration
aws configure list

# Test AWS access
aws sts get-caller-identity

# List DynamoDB tables
aws dynamodb list-tables

# Check CloudFormation stacks
aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE
```

### SAM Commands

```bash
# Build SAM application
cd infrastructure
sam build

# Deploy to dev environment
sam deploy --config-env dev

# Deploy with guided setup
sam deploy --guided

# Invoke function locally
sam local invoke CodeExplainerFunction --event events/explain.json

# Start local API
sam local start-api

# Validate template
sam validate
```

---

## 📝 Code Examples

### Using BedrockClient

```python
from lambda.bedrock_client import BedrockClient, ModelType

# Initialize client
client = BedrockClient(region_name="us-east-1")

# Call Haiku (fast, cheap)
response = client.call_haiku(
    prompt="Explain this code: print('hello')",
    max_tokens=1000
)
print(response['content'])

# Call Sonnet (powerful, expensive)
response = client.call_sonnet(
    prompt="Debug this complex error...",
    max_tokens=2048
)

# Streaming response
for chunk in client.converse_stream(
    prompt="Generate code...",
    model_type=ModelType.HAIKU
):
    print(chunk, end='')
```

### Using TranslateClient

```python
from lambda.translate_client import TranslateClient

# Initialize client
client = TranslateClient(region_name="us-east-1")

# Translate with code preservation
text = """
Here is a function:
```python
def hello():
    print('world')
```
This function prints hello world.
"""

translated = client.translate(
    text=text,
    target_language="hi",  # Hindi
    source_language="en"
)

# Batch translation
texts = ["Text 1", "Text 2", "Text 3"]
translated_texts = client.translate_batch(
    texts=texts,
    target_language="ta"  # Tamil
)
```

### Using DynamoDBClient

```python
from lambda.dynamodb_client import DynamoDBClient

# Initialize client
client = DynamoDBClient(region_name="us-east-1")

# Create user profile
user_data = {
    'user_id': 'user123',
    'email': 'user@example.com',
    'name': 'Test User',
    'preferred_language': 'hi',
    'skill_level': 'beginner'
}
client.create_user_profile(user_data)

# Get user profile
profile = client.get_user_profile('user123')

# Update user profile
client.update_user_profile(
    user_id='user123',
    updates={'skill_level': 'intermediate'}
)

# Save user context
client.save_user_context(
    user_id='user123',
    context_type='progress',
    context_data={
        'completed_topics': ['variables', 'loops'],
        'weak_areas': ['recursion']
    }
)

# Get query history
history = client.get_user_query_history('user123', limit=10)
```

### Using CacheService

```python
from lambda.cache_service import CacheService, CacheType

# Initialize client
cache = CacheService(host="localhost", port=6379)

# Check if cache is available
if cache.is_available():
    print("Cache is ready!")

# Set cached value
cache.set(
    CacheType.EXPLANATION,
    value="This is a cached explanation",
    "code_hash_123",
    "query_hash_456",
    "hi"
)

# Get cached value
cached = cache.get(
    CacheType.EXPLANATION,
    "code_hash_123",
    "query_hash_456",
    "hi"
)

# Invalidate cache entries
cache.invalidate("explanation:*")

# Get cache statistics
stats = cache.get_stats()
print(f"Hit rate: {stats.get('hit_rate', 0):.2%}")
```

---

## 🐛 Debugging

### Enable Debug Logging

```python
import logging

# Set log level
logging.basicConfig(level=logging.DEBUG)

# Or for specific module
logger = logging.getLogger('lambda.bedrock_client')
logger.setLevel(logging.DEBUG)
```

### Common Issues

**Issue: Redis connection failed**
```bash
# Check if Redis is running
redis-cli ping

# Start Redis (if using local)
redis-server

# Check connection
python -c "from lambda.cache_service import CacheService; print(CacheService().is_available())"
```

**Issue: AWS credentials not found**
```bash
# Configure credentials
aws configure

# Or set environment variables
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1
```

**Issue: Import errors**
```bash
# Make sure you're in the project root
cd /path/to/codesaathi-platform

# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

---

## 📊 Monitoring

### Check Service Health

```python
# Check all services
from lambda.bedrock_client import BedrockClient
from lambda.cache_service import CacheService
from lambda.dynamodb_client import DynamoDBClient

# Bedrock
bedrock = BedrockClient()
print("Bedrock: OK")

# Cache
cache = CacheService()
print(f"Cache: {'OK' if cache.is_available() else 'UNAVAILABLE'}")

# DynamoDB
dynamodb = DynamoDBClient()
print("DynamoDB: OK")
```

### CloudWatch Logs

```bash
# View Lambda logs
aws logs tail /aws/lambda/CodeExplainerFunction --follow

# View logs for specific time range
aws logs tail /aws/lambda/CodeExplainerFunction \
  --since 1h \
  --format short
```

---

## 🔑 Environment Variables

### Development (.env)

```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_PROFILE=default

# DynamoDB Tables
USERS_TABLE=codesaathi-users-dev
CONTEXT_TABLE=codesaathi-context-dev
QUERIES_TABLE=codesaathi-queries-dev

# S3 Buckets
CODE_SAMPLES_BUCKET=codesaathi-code-samples-dev
TRANSLATIONS_BUCKET=codesaathi-translations-dev

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Logging
LOG_LEVEL=DEBUG
```

### Production

```bash
# Set via AWS Systems Manager Parameter Store
aws ssm put-parameter \
  --name /codesaathi/prod/redis-host \
  --value "your-redis-endpoint" \
  --type SecureString
```

---

## 📚 Documentation Links

### Internal Docs
- [Implementation Summaries](IMPLEMENTATION_SUMMARIES.md) - Detailed status
- [Changelog](../CHANGELOG.md) - Quick overview
- Development timeline
- [Requirements](../.kiro/specs/codesaathi-platform/requirements.md)
- [Design](../.kiro/specs/codesaathi-platform/design.md)
- [Tasks](../.kiro/specs/codesaathi-platform/tasks.md)
- [Lambda Services](../lambda/README.md)
- [Frontend](../frontend/README.md)
- [Chrome Extension](../chrome-extension/README.md)
- [VS Code Extension](../vscode-extension/README.md)
- [Infrastructure](../infrastructure/README.md)

### AWS Documentation
- [AWS Bedrock](https://docs.aws.amazon.com/bedrock/)
- [Amazon Translate](https://docs.aws.amazon.com/translate/)
- [AWS Lambda](https://docs.aws.amazon.com/lambda/)
- [DynamoDB](https://docs.aws.amazon.com/dynamodb/)
- [ElastiCache](https://docs.aws.amazon.com/elasticache/)
- [AWS SAM](https://docs.aws.amazon.com/serverless-application-model/)

---

## 🎯 Current Status

### Implemented (Complete)
- [x] Infrastructure setup (10 Lambda functions)
- [x] Core service clients (Bedrock, Translate, DynamoDB, Redis)
- [x] All Lambda handlers (explain, debug, query, review, interview, learning-path, auth, translate-docs)
- [x] API Gateway integration
- [x] Authentication service (Cognito)
- [x] Chrome extension

### Pending
- [ ] Production deployment (awaiting AWS credits)
- [ ] Frontend deployment
- [ ] Bedrock model access approval

---

## 💡 Tips & Best Practices

### Code Style
```bash
# Format code with black
black lambda/ tests/

# Check with flake8
flake8 lambda/ tests/

# Type checking with mypy
mypy lambda/
```

### Git Workflow
```bash
# Create feature branch
git checkout -b feature/model-selector

# Commit with descriptive message
git commit -m "feat: implement ModelSelector with complexity routing"

# Push and create PR
git push origin feature/model-selector
```

### Testing Best Practices
- Write tests before implementation (TDD)
- Use descriptive test names
- Test edge cases and error conditions
- Mock external services (AWS, Redis)
- Aim for >80% code coverage

---

## 🆘 Getting Help

### Quick Checks
1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Check AWS CloudWatch logs
3. Verify AWS credentials: `aws sts get-caller-identity`
4. Check service health (see Monitoring section)

### Resources
- Service client docs in `lambda/README.md`
- Infrastructure docs in `infrastructure/README.md`
- Tests directory in `tests/README.md`

---

**Last Updated:** March 9, 2026  
**Quick Status:** ✅ All Lambda functions implemented, ✅ API Gateway integrated, ⏳ Deployment pending
