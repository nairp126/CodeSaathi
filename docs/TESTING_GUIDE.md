# CodeSaathi Platform - Testing Guide

**Version:** 1.0.0  
**Last Updated:** March 9, 2026

---

## 📋 Table of Contents

1. [Testing Philosophy](#testing-philosophy)
2. [Testing Stack](#testing-stack)
3. [Test Types](#test-types)
4. [Writing Tests](#writing-tests)
5. [Running Tests](#running-tests)
6. [Property-Based Testing](#property-based-testing)
7. [Test Coverage](#test-coverage)
8. [Best Practices](#best-practices)
9. [CI/CD Integration](#cicd-integration)

---

## Testing Philosophy

CodeSaathi follows a **comprehensive testing strategy** to ensure correctness:

### Testing Pyramid

```
        /\
       /  \
      / E2E \
     /--------\
    /Integration\
   /--------------\
  /  Unit + PBT   \
 /------------------\
```

- **Unit Tests (60%):** Test individual functions/classes
- **Property-Based Tests (20%):** Test universal properties
- **Integration Tests (15%):** Test component interactions
- **E2E Tests (5%):** Test complete user flows

### Core Principles

1. **Test Behavior, Not Implementation**
2. **Write Tests First (TDD when possible)**
3. **Keep Tests Simple and Readable**
4. **Test Edge Cases and Error Conditions**
5. **Use Property-Based Testing for Core Logic**
6. **Mock External Dependencies**
7. **Maintain High Coverage (>80%)**

---

## Testing Stack

### Backend (Python)

| Tool | Purpose | Version |
|------|---------|---------|
| **pytest** | Test framework | 7.4+ |
| **Hypothesis** | Property-based testing | 6.92+ |
| **pytest-cov** | Coverage reporting | 4.1+ |
| **pytest-mock** | Mocking | 3.12+ |
| **moto** | AWS service mocking | 4.2+ |

### Frontend (TypeScript/React)

| Tool | Purpose | Version |
|------|---------|---------|
| **Vitest** | Test framework | 1.0+ |
| **React Testing Library** | Component testing | 14.0+ |
| **@testing-library/user-event** | User interaction | 14.5+ |
| **@vitest/coverage-v8** | Coverage | 1.0+ |

---

## Test Types

### 1. Unit Tests

Test individual functions or classes in isolation.

**Example:**
```python
# tests/test_translate_client.py
import pytest
from lambda.translate_client import TranslateClient

def test_translate_text_success():
    """Test successful text translation."""
    client = TranslateClient()
    result = client.translate("Hello", "en", "hi")
    
    assert result is not None
    assert isinstance(result, str)
    assert len(result) > 0

def test_translate_empty_text():
    """Test translation with empty text."""
    client = TranslateClient()
    
    with pytest.raises(ValueError, match="Text cannot be empty"):
        client.translate("", "en", "hi")
```


### 2. Property-Based Tests

Test universal properties that should hold for all inputs.

**Example:**
```python
# tests/test_translate_properties.py
from hypothesis import given, strategies as st
from lambda.translate_client import TranslateClient

@given(
    text=st.text(min_size=1, max_size=1000),
    target_lang=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_property_translation_preserves_code_blocks(text, target_lang):
    """
    Property: Code blocks must remain unchanged after translation.
    
    For any text containing code blocks and any target language,
    the code blocks in the translated output must be byte-for-byte
    identical to the input.
    """
    client = TranslateClient()
    
    # Add code blocks to text
    text_with_code = f"Explanation: {text}\n```python\nprint('hello')\n```"
    
    result = client.translate_with_code_preservation(
        text_with_code, 
        "en", 
        target_lang
    )
    
    # Extract code blocks
    input_code = extract_code_blocks(text_with_code)
    output_code = extract_code_blocks(result)
    
    assert input_code == output_code
```


### 3. Integration Tests

Test interactions between components.

**Example:**
```python
# tests/test_code_explainer_integration.py
import pytest
from lambda.code_explainer_service import CodeExplainerService
from lambda.bedrock_client import BedrockClient
from lambda.translate_client import TranslateClient
from lambda.cache_service import CacheService

@pytest.fixture
def explainer_service():
    """Create explainer service with real dependencies."""
    bedrock = BedrockClient()
    translate = TranslateClient()
    cache = CacheService()
    
    return CodeExplainerService(bedrock, translate, cache)

def test_explain_code_end_to_end(explainer_service):
    """Test complete code explanation flow."""
    code = "def factorial(n): return 1 if n <= 1 else n * factorial(n-1)"
    
    result = explainer_service.explain(
        code=code,
        query="Explain this function",
        language="hi"
    )
    
    assert result['explanation'] is not None
    assert result['complexity'] is not None
    assert 'factorial' in result['explanation'].lower()
```

### 4. End-to-End Tests

Test complete user workflows.

**Example:**
```python
# tests/test_e2e_interview.py
def test_complete_interview_flow():
    """Test complete interview from start to finish."""
    # Start interview
    response = client.post('/interview/start', json={
        'topic': 'Data Structures',
        'language': 'hi',
        'skill_level': 'beginner'
    })
    interview_id = response.json()['interview_id']
    
    # Answer 5 questions
    for i in range(5):
        response = client.post('/interview/answer', json={
            'interview_id': interview_id,
            'answer': f'Sample answer {i}'
        })
        
        if i < 4:
            assert response.json()['is_complete'] == False
        else:
            assert response.json()['is_complete'] == True
            assert 'performance_summary' in response.json()
```


---

## Writing Tests

### Test Structure

Follow the **Arrange-Act-Assert** pattern:

```python
def test_example():
    # Arrange: Set up test data and dependencies
    client = TranslateClient()
    text = "Hello, world!"
    
    # Act: Execute the code being tested
    result = client.translate(text, "en", "hi")
    
    # Assert: Verify the results
    assert result == "नमस्ते, दुनिया!"
```

### Naming Conventions

```python
# Good test names
def test_translate_text_success():
def test_translate_empty_text_raises_error():
def test_cache_hit_returns_cached_value():

# Bad test names
def test_1():
def test_translate():
def test_stuff():
```

### Test Fixtures

Use fixtures for reusable test setup:

```python
import pytest

@pytest.fixture
def bedrock_client():
    """Create a Bedrock client for testing."""
    return BedrockClient()

@pytest.fixture
def sample_code():
    """Provide sample code for testing."""
    return "def hello(): print('world')"

def test_with_fixtures(bedrock_client, sample_code):
    """Test using fixtures."""
    result = bedrock_client.explain_code(sample_code)
    assert result is not None
```

### Mocking External Services

Always mock AWS services in tests:

```python
from moto import mock_dynamodb, mock_s3
import boto3

@mock_dynamodb
def test_dynamodb_operations():
    """Test DynamoDB operations with mocked service."""
    # Create mock table
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = dynamodb.create_table(
        TableName='test-table',
        KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    
    # Test operations
    table.put_item(Item={'id': '123', 'data': 'test'})
    response = table.get_item(Key={'id': '123'})
    
    assert response['Item']['data'] == 'test'
```


---

## Running Tests

### Run All Tests

```bash
# Python tests
pytest

# Frontend tests
cd frontend
npm test
```

### Run Specific Tests

```bash
# Single test file
pytest tests/test_translate_client.py

# Single test function
pytest tests/test_translate_client.py::test_translate_text_success

# Tests matching pattern
pytest -k "translate"

# Tests by marker
pytest -m "integration"
```

### Run with Coverage

```bash
# Python with coverage
pytest --cov=lambda --cov-report=html --cov-report=term

# View HTML report
open htmlcov/index.html  # macOS
start htmlcov/index.html  # Windows
```

### Run Property-Based Tests

```bash
# Run all property tests
pytest tests/test_*_properties.py -v

# Run with more examples
pytest tests/test_translate_properties.py --hypothesis-show-statistics

# Run specific property
pytest tests/test_translate_properties.py::test_property_code_preservation -v
```

### Verbose Output

```bash
# Show test names and results
pytest -v

# Show print statements
pytest -s

# Show detailed failure info
pytest -vv
```

### Parallel Execution

```bash
# Install pytest-xdist
pip install pytest-xdist

# Run tests in parallel
pytest -n auto
```

---

## Property-Based Testing

### What is Property-Based Testing?

Instead of testing specific examples, test **universal properties** that should hold for all inputs.

**Example Property:**
"For any code and target language, code blocks must remain unchanged after translation"

### Writing Property Tests

```python
from hypothesis import given, strategies as st, assume

@given(
    code=st.text(min_size=1, max_size=1000),
    language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_property_translation_deterministic(code, language):
    """
    Property: Translation should be deterministic.
    
    For any code and language, translating the same input twice
    should produce the same output.
    """
    client = TranslateClient()
    
    result1 = client.translate(code, "en", language)
    result2 = client.translate(code, "en", language)
    
    assert result1 == result2
```

### Custom Strategies

```python
# Strategy for valid programming languages
programming_languages = st.sampled_from([
    'python', 'javascript', 'java', 'cpp', 'go', 'rust'
])

# Strategy for code snippets
code_snippets = st.text(
    alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')),
    min_size=10,
    max_size=500
)

@given(
    lang=programming_languages,
    code=code_snippets
)
def test_with_custom_strategies(lang, code):
    # Test implementation
    pass
```


### Handling Failures

When a property test fails, Hypothesis provides a minimal failing example:

```
Falsifying example: test_property_translation_deterministic(
    code='a\x00b',
    language='hi'
)
```

Fix the code to handle this case, then re-run tests.

### Configuration

```python
# conftest.py
from hypothesis import settings, Verbosity

# Global settings
settings.register_profile("ci", max_examples=1000, verbosity=Verbosity.verbose)
settings.register_profile("dev", max_examples=100)
settings.register_profile("debug", max_examples=10, verbosity=Verbosity.verbose)

# Activate profile
settings.load_profile("dev")
```

---

## Test Coverage

### Coverage Goals

| Component | Target | Current |
|-----------|--------|---------|
| Lambda Functions | >80% | 85% |
| Frontend Components | >75% | 78% |
| Integration Tests | >60% | 65% |
| Overall | >80% | 81% |

### Measuring Coverage

```bash
# Python coverage
pytest --cov=lambda --cov-report=term-missing

# Show uncovered lines
pytest --cov=lambda --cov-report=term-missing --cov-fail-under=80

# Generate HTML report
pytest --cov=lambda --cov-report=html
```

### Coverage Report Example

```
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
lambda/bedrock_client.py            120      8    93%   45-47, 89
lambda/translate_client.py           85      5    94%   67-69
lambda/code_explainer_service.py    150     15    90%   120-135
---------------------------------------------------------------
TOTAL                               355     28    92%
```

### Excluding Code from Coverage

```python
def debug_function():  # pragma: no cover
    """This function is only for debugging."""
    print("Debug info")
```

---

## Best Practices

### 1. Test Independence

Each test should be independent and not rely on other tests.

```python
# Bad: Tests depend on execution order
def test_create_user():
    user = create_user("test@example.com")
    global user_id
    user_id = user.id

def test_get_user():
    user = get_user(user_id)  # Depends on previous test
    assert user is not None

# Good: Each test is independent
def test_create_user():
    user = create_user("test@example.com")
    assert user.id is not None

def test_get_user():
    user = create_user("test@example.com")  # Create own data
    fetched = get_user(user.id)
    assert fetched.id == user.id
```

### 2. Test One Thing

Each test should verify one specific behavior.

```python
# Bad: Testing multiple things
def test_user_operations():
    user = create_user("test@example.com")
    assert user.id is not None
    updated = update_user(user.id, name="New Name")
    assert updated.name == "New Name"
    delete_user(user.id)
    assert get_user(user.id) is None

# Good: Separate tests
def test_create_user():
    user = create_user("test@example.com")
    assert user.id is not None

def test_update_user():
    user = create_user("test@example.com")
    updated = update_user(user.id, name="New Name")
    assert updated.name == "New Name"

def test_delete_user():
    user = create_user("test@example.com")
    delete_user(user.id)
    assert get_user(user.id) is None
```

### 3. Use Descriptive Assertions

```python
# Bad: Generic assertion
assert result

# Good: Specific assertion with message
assert result is not None, "Translation result should not be None"
assert len(result) > 0, "Translation should return non-empty string"
```

### 4. Test Edge Cases

```python
def test_translate_edge_cases():
    client = TranslateClient()
    
    # Empty string
    with pytest.raises(ValueError):
        client.translate("", "en", "hi")
    
    # Very long text
    long_text = "a" * 10000
    result = client.translate(long_text, "en", "hi")
    assert len(result) > 0
    
    # Special characters
    special = "Hello! @#$%^&*()"
    result = client.translate(special, "en", "hi")
    assert result is not None
    
    # Unicode
    unicode_text = "Hello 你好 مرحبا"
    result = client.translate(unicode_text, "en", "hi")
    assert result is not None
```

### 5. Use Test Markers

```python
import pytest

@pytest.mark.unit
def test_unit_example():
    pass

@pytest.mark.integration
def test_integration_example():
    pass

@pytest.mark.slow
def test_slow_example():
    pass

@pytest.mark.skip(reason="Not implemented yet")
def test_future_feature():
    pass
```

Run specific markers:
```bash
pytest -m unit
pytest -m "not slow"
pytest -m "integration and not slow"
```

---

## CI/CD Integration

### GitHub Actions Example

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        pytest --cov=lambda --cov-report=xml --cov-report=term
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: pytest
        name: pytest
        entry: pytest
        language: system
        pass_filenames: false
        always_run: true
```

---

## Troubleshooting

### Common Issues

**Issue: Tests pass locally but fail in CI**
- Check environment variables
- Verify Python/Node versions match
- Check for timezone differences
- Look for file path issues (Windows vs Linux)

**Issue: Flaky tests**
- Remove time-dependent assertions
- Use proper mocking for external services
- Avoid race conditions
- Use deterministic test data

**Issue: Slow tests**
- Use pytest-xdist for parallel execution
- Mock expensive operations
- Use smaller test datasets
- Profile tests to find bottlenecks

---

## Resources

- [pytest Documentation](https://docs.pytest.org/)
- [Hypothesis Documentation](https://hypothesis.readthedocs.io/)
- [React Testing Library](https://testing-library.com/react)
- [Vitest Documentation](https://vitest.dev/)
- [Testing Best Practices](https://testingjavascript.com/)

---

**Last Updated:** March 3, 2026  
**Maintained by:** QA Team
