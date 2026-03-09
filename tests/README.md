# CodeSaathi Test Suite

This directory contains all automated tests for the CodeSaathi platform.

**Last Updated:** March 9, 2026 | **Test Files:** 28 | **Test Framework:** pytest + Hypothesis

---

## 🧪 Running Tests

### Prerequisites

```bash
# Activate virtual environment
.\venv\Scripts\Activate.ps1   # Windows
source venv/bin/activate       # Linux/macOS

# Install test dependencies (from project root)
pip install -r requirements.txt
```

### Run All Tests

```bash
# From project root
pytest tests/ -v

# With coverage report
pytest tests/ --cov=lambda --cov-report=html --cov-report=term-missing

# Run a specific test file
pytest tests/test_code_explainer_service.py -v
```

### Run by Category

```bash
# Unit tests only
pytest tests/ -v -k "not integration and not e2e and not deployment"

# Property-based tests only
pytest tests/ -v -k "properties"

# Integration tests only
pytest tests/ -v -k "integration"

# Security tests
pytest tests/test_security_validation.py -v
```

---

## 📁 Test Files

### 🔬 Unit Tests — Core Services

| File | Tests | Description |
|------|-------|-------------|
| `test_code_explainer_service.py` | Unit | Code explanation logic, language detection, caching |
| `test_debug_assistant_service.py` | Unit | Error analysis, context retrieval, multi-turn debugging |
| `test_hinglish_query_parser.py` | Unit | Code-switched query parsing, intent extraction |
| `test_code_review_service.py` | Unit | Code quality analysis, review structure |
| `test_interview_bot_service.py` | Unit | Interview simulation, difficulty progression |
| `test_learning_path_engine.py` | Unit | Curriculum generation, JSON parsing, progress tracking |
| `test_model_selector.py` | Unit | Bedrock model routing (Haiku vs Sonnet) |
| `test_authentication_service.py` | Unit | Cognito auth, JWT validation, guest sessions |

### 🔌 Unit Tests — AWS Service Clients

| File | Tests | Description |
|------|-------|-------------|
| `test_service_clients.py` | Unit | BedrockClient, DynamoDBClient, TranslateClient, CacheService |
| `test_lambda_handlers.py` | Unit | All 10 Lambda handler entry points |
| `test_lambda_cold_start.py` | Unit | Cold start behaviour and import performance |

### 📐 Property-Based Tests (Hypothesis)

Property-based tests validate **universal correctness properties** across random inputs (minimum 100 iterations per property).

| File | Properties | Description |
|------|-----------|-------------|
| `test_service_properties.py` | 8 | Core service correctness (code preservation, language consistency) |
| `test_bedrock_properties.py` | 7 | Bedrock client properties (retry, model selection) |
| `test_translate_properties.py` | 6 | Translation properties (code block preservation, roundtrip) |
| `test_api_properties.py` | 5 | API response structure and schema validation |
| `test_bedrock_token_optimization.py` | 5 | Token usage and cost optimization properties |
| `test_code_review_properties.py` | 5 | Code review structure and completeness |
| `test_documentation_translator_properties.py` | 8 | Doc translation properties (code preserved, layout intact) |
| `test_interview_bot_properties.py` | 7 | Interview progression and feedback properties |
| `test_storage_properties.py` | 5 | DynamoDB/S3 round-trip consistency |
| `test_vscode_extension_properties.py` | 5 | VS Code extension language and caching properties |

### 🔗 Integration & E2E Tests

| File | Tests | Description |
|------|-------|-------------|
| `test_e2e_integration.py` | E2E | Full platform flow: API → Lambda → Bedrock → Response |
| `test_api_gateway_integration.py` | Integration | API Gateway routing, CORS, throttling |
| `test_cloudfront_integration.py` | Integration | CDN behaviour, WAF rules, caching headers |
| `test_cache_performance.py` | Integration | ElastiCache (Redis) hit rate and TTL validation |
| `test_deployment_validation.py` | Integration | Validates deployed AWS stack configuration |

### 🔒 Security Tests

| File | Tests | Description |
|------|-------|-------------|
| `test_security_validation.py` | Security | Input sanitization, injection prevention, rate limiting, auth bypass |

---

## 📊 Test Coverage

Coverage reports are generated in `htmlcov/` (excluded from git).

```bash
# Generate HTML coverage report
pytest tests/ --cov=lambda --cov-report=html
# Open htmlcov/index.html in your browser

# View terminal summary
pytest tests/ --cov=lambda --cov-report=term-missing
```

**Target coverage:** 80%+

---

## ⚙️ Test Configuration

See `pytest.ini` in the project root for test configuration:

- Test discovery pattern: `test_*.py`
- Hypothesis settings: min 100 examples per property test
- Markers: `unit`, `integration`, `e2e`, `property`, `security`

---

## 🔗 Related Documentation

- [Testing Guide](../docs/TESTING_GUIDE.md) — Comprehensive testing philosophy and best practices
- [Developer Guide](../docs/DEVELOPER_GUIDE.md) — Development environment setup
- [Lambda README](../lambda/README.md) — Service implementations being tested
- [Architecture](../docs/ARCHITECTURE.md) — System design context
