# Design Document: CodeSaathi Platform

## Overview

CodeSaathi is a serverless, cloud-native multilingual code learning platform built on AWS services. The platform leverages AWS Bedrock's Claude models for intelligent code understanding and explanation, Amazon Translate for multilingual support, and a suite of AWS services for scalability, performance, and cost optimization.

### Core Design Principles

1. **Language-First Architecture**: Every component is designed to handle multilingual content natively, preserving code while translating explanations
2. **Intelligent Model Selection**: Route queries to appropriate AI models (Haiku vs Sonnet) based on complexity to optimize costs
3. **Aggressive Caching**: Cache common responses to reduce AI API calls and improve response times
4. **Serverless Scalability**: Use Lambda functions to automatically scale with demand without managing infrastructure
5. **Context Awareness**: Maintain user context (skill level, history, preferences) to personalize all interactions

### Technology Stack

- **AI/ML**: AWS Bedrock (Claude 3.5 Sonnet, Claude 3 Haiku, Titan Embeddings)
- **Translation**: Amazon Translate with custom terminology
- **Compute**: AWS Lambda (Python 3.14 runtime)
- **API Layer**: Amazon API Gateway (REST + WebSocket)
- **Storage**: DynamoDB (user data), S3 (code samples, translations)
- **Caching**: Amazon ElastiCache (Redis)
- **CDN**: Amazon CloudFront
- **Authentication**: Amazon Cognito
- **Hosting**: AWS Amplify
- **Monitoring**: CloudWatch, X-Ray
- **Security**: AWS WAF

## Architecture

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Web App     │  │  VS Code     │  │   Chrome     │      │
│  │  (React)     │  │  Extension   │  │  Extension   │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
└─────────┼──────────────────┼──────────────────┼─────────────┘
          │                  │                  │
          └──────────────────┴──────────────────┘
                             │
                    HTTPS/WebSocket
                             │
          ┌──────────────────▼──────────────────┐
          │     CloudFront CDN + AWS WAF        │
          └──────────────────┬──────────────────┘
                             │
          ┌──────────────────▼──────────────────┐
          │      API Gateway Layer              │
          │  ┌────────────┐  ┌────────────┐    │
          │  │  REST API  │  │ WebSocket  │    │
          │  └─────┬──────┘  └─────┬──────┘    │
          └────────┼───────────────┼────────────┘
                   │               │
       ┌───────────┴───────┬───────┴────────┬──────────┐
       │                   │                │          │
       ▼                   ▼                ▼          ▼
┌─────────────┐  ┌─────────────┐  ┌──────────┐  ┌──────────┐
│  Lambda:    │  │  Lambda:    │  │ Lambda:  │  │ Lambda:  │
│  Code       │  │  Debug      │  │ Query    │  │ Learning │
│  Explainer  │  │  Assistant  │  │ Parser   │  │ Path     │
└──────┬──────┘  └──────┬──────┘  └────┬─────┘  └────┬─────┘
       │                │               │             │
       └────────────────┴───────────────┴─────────────┘
                        │
       ┌────────────────┴────────────────┐
       │                                 │
       ▼                                 ▼
┌──────────────────┐          ┌──────────────────────┐
│  AWS Bedrock     │          │  Amazon Translate    │
│  ┌────────────┐  │          │  ┌────────────────┐ │
│  │ Claude 3.5 │  │          │  │ Neural MT      │ │
│  │ Sonnet     │  │          │  │ 12 Languages   │ │
│  └────────────┘  │          │  │ Custom Terms   │ │
│  ┌────────────┐  │          │  └────────────────┘ │
│  │ Claude 3   │  │          └──────────────────────┘
│  │ Haiku      │  │
│  └────────────┘  │
│  ┌────────────┐  │
│  │ Titan      │  │
│  │ Embeddings │  │
│  └────────────┘  │
└──────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────┐
│           Data & Cache Layer                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐ │
│  │ DynamoDB │  │    S3    │  │ ElastiCache  │ │
│  │ (Users)  │  │ (Assets) │  │   (Redis)    │ │
│  └──────────┘  └──────────┘  └──────────────┘ │
└─────────────────────────────────────────────────┘
```

### Request Flow Examples

**Code Explanation Flow:**
1. User submits code + query in Hindi via web app
2. CloudFront routes to API Gateway
3. API Gateway validates request, checks authentication (Cognito)
4. Lambda function checks ElastiCache for cached response
5. On cache miss: Lambda calls Bedrock (Haiku or Sonnet based on complexity)
6. If needed, Amazon Translate converts response to Hindi
7. Response cached in ElastiCache (1-hour TTL)
8. Result returned to user (target: <2 seconds)

**Real-time Debugging Flow:**
1. User initiates debug session via WebSocket
2. API Gateway maintains WebSocket connection
3. Lambda function retrieves user context from DynamoDB
4. Multi-turn conversation with Bedrock (maintains context)
5. Streaming responses sent back through WebSocket
6. Debug history updated in DynamoDB

## Components and Interfaces

### 1. Code Explainer Service

**Purpose**: Explains code snippets in user's native language with technical accuracy

**Interface**:
```python
class CodeExplainerService:
    def explain_code(
        code: str,
        query: str,
        language: str,
        user_id: str
    ) -> ExplanationResponse:
        """
        Generates code explanation in target language
        
        Args:
            code: Source code to explain
            query: User's question about the code
            language: Target language code (hi, ta, te, bn, mr, gu)
            user_id: User identifier for context
            
        Returns:
            ExplanationResponse with explanation, complexity, suggestions
        """
```

**Implementation Strategy**:
- Check cache first using hash(code + query + language)
- Determine model: Haiku for simple queries (<100 tokens), Sonnet for complex
- Build context-aware prompt including user skill level
- Call Bedrock with streaming for real-time feel
- Translate if Bedrock responds in English
- Preserve code blocks during translation
- Cache response with 1-hour TTL

**Dependencies**:
- Bedrock Runtime Client
- Amazon Translate Client
- ElastiCache (Redis)
- DynamoDB (user context)

### 2. Debug Assistant Service

**Purpose**: Provides interactive debugging help with error explanation and solutions

**Interface**:
```python
class DebugAssistantService:
    def analyze_error(
        error_message: str,
        code: str,
        language: str,
        user_id: str,
        conversation_id: Optional[str]
    ) -> DebugResponse:
        """
        Analyzes error and provides debugging guidance
        
        Args:
            error_message: Error text from compiler/runtime
            code: Code snippet causing the error
            language: Target language for explanation
            user_id: User identifier
            conversation_id: For multi-turn debugging sessions
            
        Returns:
            DebugResponse with problem, explanation, solution, prevention
        """
```

**Implementation Strategy**:
- Retrieve user's debugging history from DynamoDB
- Identify common error patterns (e.g., frequent TypeError)
- Build contextual prompt with user's skill level and past errors
- Use Claude 3.5 Sonnet for better reasoning about code execution
- Structure response: problem → meaning → location → fix → prevention
- Update user context with error type for learning gap analysis
- Support multi-turn conversations via conversation_id

**Key Features**:
- Maintains conversation context across turns
- Personalizes based on user's error history
- Uses encouraging tone for beginners
- Provides step-by-step solutions

### 3. Hinglish Query Parser

**Purpose**: Parses code-switched queries and generates appropriate solutions

**Interface**:
```python
class HinglishQueryParser:
    def parse_query(
        query: str,
        user_language: str
    ) -> QueryIntent:
        """
        Extracts intent from code-switched query
        
        Args:
            query: Mixed language query (e.g., "array me duplicate kaise remove kare")
            user_language: User's primary language
            
        Returns:
            QueryIntent with task, programming_language, difficulty, concepts
        """
    
    def generate_solution(
        intent: QueryIntent,
        language: str
    ) -> SolutionResponse:
        """
        Generates code solution with explanation
        
        Args:
            intent: Parsed query intent
            language: Target language for explanation
            
        Returns:
            SolutionResponse with code, explanation, complexity, tips
        """
```

**Implementation Strategy**:
- Check cache using hash(query) - 40-50% hit rate expected
- Use Claude 3 Haiku for fast intent parsing
- Extract: programming_task, programming_language, difficulty_level, concepts
- Use Claude 3.5 Sonnet for solution generation
- Provide working code with comments
- Explain in native language with technical terms in English
- Cache complete response (1-hour TTL)

**Optimization**:
- Two-stage approach: fast parsing (Haiku) + detailed solution (Sonnet)
- Aggressive caching for common queries
- Batch similar queries when possible

### 4. Documentation Translator Service

**Purpose**: Translates technical documentation while preserving code and formatting

**Interface**:
```python
class DocumentationTranslator:
    def translate_page(
        url: str,
        content_sections: List[str],
        target_language: str
    ) -> TranslationResponse:
        """
        Translates documentation page content
        
        Args:
            url: Documentation page URL
            content_sections: Extracted text sections
            target_language: Target language code
            
        Returns:
            TranslationResponse with translated sections
        """
```

**Implementation Strategy**:
- Extract text nodes, skip code blocks
- Check S3 for cached translations (24-hour TTL)
- For technical content: use Bedrock for context-aware translation
- For simple text: use Amazon Translate (faster, cheaper)
- Protect code blocks with placeholders during translation
- Restore code blocks after translation
- Store in S3 for future requests
- Return with original/translated toggle metadata

**Chrome Extension Integration**:
- Content script detects documentation sites
- Extracts content and sends to API
- Receives translations and overlays on page
- Provides toggle button for original view

### 5. Learning Path Engine

**Purpose**: Generates personalized curriculum based on user profile and goals

**Interface**:
```python
class LearningPathEngine:
    def generate_path(
        user_id: str,
        target_skill: str,
        current_level: str,
        hours_per_week: int
    ) -> LearningPath:
        """
        Creates personalized 12-week curriculum
        
        Args:
            user_id: User identifier
            target_skill: Goal (e.g., "Full Stack Development")
            current_level: beginner/intermediate/advanced
            hours_per_week: Available study time
            
        Returns:
            LearningPath with weekly modules, projects, assessments
        """
    
    def update_progress(
        user_id: str,
        module_id: str,
        completion_status: str,
        assessment_score: Optional[float]
    ) -> None:
        """Updates user progress and adjusts path if needed"""
```

**Implementation Strategy**:
- Retrieve user progress from DynamoDB
- Get learning style preferences and weak areas
- Use Claude 3.5 Sonnet to generate structured curriculum
- Include: weekly topics, hands-on projects, checkpoints, resources
- Focus on Indian tech industry requirements
- Store learning path in DynamoDB
- Track completion and adjust dynamically
- Identify weak areas from assessment scores

**Personalization Factors**:
- Completed topics
- Weak areas (from assessments and errors)
- Learning style (visual, hands-on, reading)
- Time availability
- Career goals

### 6. Authentication Service

**Purpose**: Manages user authentication and authorization using Cognito

**Interface**:
```python
class AuthenticationService:
    def authenticate_user(
        auth_method: str,
        credentials: Dict[str, str]
    ) -> AuthResponse:
        """
        Authenticates user via email, Google, or phone
        
        Returns:
            AuthResponse with JWT token and user profile
        """
    
    def validate_token(
        token: str
    ) -> TokenValidation:
        """Validates JWT token and returns user claims"""
    
    def create_guest_session() -> GuestSession:
        """Creates anonymous session with limited features"""
```

**Implementation Strategy**:
- Use Cognito User Pools for user management
- Support email/password, Google OAuth, phone OTP
- Issue JWT tokens for API authentication
- Store tokens in ElastiCache for fast validation
- Implement role-based access (free, pro tiers)
- Guest sessions: limited to 10 queries/day
- Refresh tokens for long-lived sessions

### 7. Cache Management Service

**Purpose**: Manages ElastiCache (Redis) for response caching and session management

**Interface**:
```python
class CacheService:
    def get_cached_response(
        cache_key: str
    ) -> Optional[CachedResponse]:
        """Retrieves cached response if exists"""
    
    def cache_response(
        cache_key: str,
        response: Any,
        ttl_seconds: int
    ) -> None:
        """Caches response with specified TTL"""
    
    def invalidate_cache(
        pattern: str
    ) -> None:
        """Invalidates cache entries matching pattern"""
```

**Caching Strategy**:
- Code explanations: 1-hour TTL (3600s)
- Documentation translations: 24-hour TTL (86400s)
- Error solutions: 2-hour TTL (7200s)
- User sessions: 30-minute TTL (1800s)
- Query intents: 1-hour TTL (3600s)

**Cache Key Design**:
- Explanations: `explain:{hash(code)}:{query_hash}:{language}`
- Translations: `translate:{url_hash}:{language}`
- Queries: `query:{hash(query)}:{language}`
- Sessions: `session:{user_id}:{session_id}`

**Expected Performance**:
- Cache hit rate: 40-50%
- Cache response time: <200ms
- Cost savings: ~30% reduction in Bedrock calls

### 8. Model Selection Service

**Purpose**: Routes queries to appropriate Bedrock model based on complexity

**Interface**:
```python
class ModelSelector:
    def select_model(
        query_type: str,
        input_length: int,
        expected_output_length: str
    ) -> ModelConfig:
        """
        Determines which Bedrock model to use
        
        Returns:
            ModelConfig with model_id, max_tokens, temperature
        """
```

**Selection Logic**:
```python
def select_model(query_type, input_length, output_length):
    # Fast, simple queries → Haiku
    if query_type == "simple_explanation" and input_length < 100:
        return ModelConfig(
            model_id="anthropic.claude-3-haiku-20240307-v1:0",
            max_tokens=1000,
            temperature=0.5
        )
    
    # Complex reasoning → Sonnet
    if query_type in ["debugging", "code_review", "learning_path"]:
        return ModelConfig(
            model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
            max_tokens=2048,
            temperature=0.7
        )
    
    # Query parsing → Haiku (fast)
    if query_type == "query_parsing":
        return ModelConfig(
            model_id="anthropic.claude-3-haiku-20240307-v1:0",
            max_tokens=500,
            temperature=0.3
        )
    
    # Default to Haiku for cost efficiency
    return haiku_config
```

**Cost Impact**:
- Haiku: $0.25 per 1M input tokens, $1.25 per 1M output tokens
- Sonnet: $3 per 1M input tokens, $15 per 1M output tokens
- Target distribution: 60% Haiku, 40% Sonnet
- Expected savings: ~60% vs using only Sonnet

## Data Models

### User Profile

```python
class UserProfile:
    user_id: str  # Primary key
    email: str
    name: str
    preferred_language: str  # hi, ta, te, bn, mr, gu, en
    skill_level: str  # beginner, intermediate, advanced
    created_at: datetime
    last_active: datetime
    subscription_tier: str  # free, pro
    preferences: UserPreferences

class UserPreferences:
    learning_style: str  # visual, hands-on, reading
    hours_per_week: int
    notification_enabled: bool
    theme: str  # light, dark
```

**DynamoDB Table**: `codesaathi-users`
- Partition Key: `user_id`
- GSI: `email-index` for email lookup

### User Context

```python
class UserContext:
    user_id: str  # Primary key
    context_type: str  # Sort key: "progress", "errors", "preferences"
    completed_topics: List[str]
    weak_areas: List[str]
    frequent_errors: List[ErrorPattern]
    recent_topics: List[str]
    total_queries: int
    last_updated: datetime

class ErrorPattern:
    error_type: str  # TypeError, SyntaxError, etc.
    count: int
    last_occurrence: datetime
    language: str  # Python, JavaScript, etc.
```

**DynamoDB Table**: `codesaathi-context`
- Partition Key: `user_id`
- Sort Key: `context_type`
- Enables efficient queries for specific context types

### Learning Path

```python
class LearningPath:
    path_id: str  # Primary key
    user_id: str  # GSI partition key
    target_skill: str
    current_level: str
    duration_weeks: int
    created_at: datetime
    modules: List[Module]
    overall_progress: float  # 0.0 to 1.0

class Module:
    module_id: str
    week_number: int
    title: str
    topics: List[str]
    projects: List[Project]
    resources: List[Resource]
    assessment: Assessment
    completed: bool
    completion_date: Optional[datetime]

class Project:
    project_id: str
    title: str
    description: str
    difficulty: str
    estimated_hours: int
    
class Assessment:
    assessment_id: str
    questions: List[Question]
    passing_score: float
    user_score: Optional[float]
```

**DynamoDB Table**: `codesaathi-learning-paths`
- Partition Key: `path_id`
- GSI: `user_id-index` for user's paths

### Query History

```python
class QueryHistory:
    query_id: str  # Primary key
    user_id: str  # GSI partition key
    timestamp: datetime  # Sort key
    query_text: str
    query_type: str  # explanation, debugging, hinglish, etc.
    language: str
    response_cached: bool
    model_used: str  # haiku, sonnet
    tokens_used: int
    latency_ms: int
    user_feedback: Optional[str]  # thumbs_up, thumbs_down
```

**DynamoDB Table**: `codesaathi-queries`
- Partition Key: `query_id`
- GSI: `user_id-timestamp-index` for user history

### Cached Translations

```python
class CachedTranslation:
    translation_id: str  # S3 key
    source_url: str
    source_language: str
    target_language: str
    content_hash: str
    translated_sections: List[TranslatedSection]
    created_at: datetime
    last_accessed: datetime

class TranslatedSection:
    section_id: str
    original_text: str
    translated_text: str
    translation_method: str  # bedrock, translate
```

**S3 Bucket**: `codesaathi-translations`
- Key structure: `docs/{url_hash}/{target_language}.json`
- Lifecycle policy: Delete after 30 days of no access

### Code Samples Library

```python
class CodeSample:
    sample_id: str
    programming_language: str
    topic: str
    difficulty: str
    code: str
    explanation: Dict[str, str]  # language -> explanation
    tags: List[str]
    upvotes: int
```

**S3 Bucket**: `codesaathi-code-samples`
- Key structure: `samples/{language}/{topic}/{sample_id}.json`


## Error Handling

### Error Categories and Strategies

**1. Bedrock API Errors**

Errors: Rate limiting, model unavailable, timeout, invalid request

Strategy:
- Implement exponential backoff with jitter for rate limits
- Fallback to Haiku if Sonnet unavailable
- Timeout after 10 seconds, return cached response if available
- Log all Bedrock errors to CloudWatch with request context
- Return user-friendly error messages in their language

```python
def call_bedrock_with_retry(prompt, model_id, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = bedrock_runtime.converse(
                modelId=model_id,
                messages=[{"role": "user", "content": [{"text": prompt}]}],
                inferenceConfig={"maxTokens": 2048}
            )
            return response
        except ThrottlingException:
            wait_time = (2 ** attempt) + random.uniform(0, 1)
            time.sleep(wait_time)
        except ModelNotReadyException:
            # Fallback to Haiku
            if model_id == "sonnet":
                return call_bedrock_with_retry(prompt, "haiku", max_retries=1)
        except TimeoutException:
            # Check cache for similar query
            cached = check_cache_fallback(prompt)
            if cached:
                return cached
    
    raise BedrockServiceError("Unable to process request after retries")
```

**2. Translation Errors**

Errors: Unsupported language, translation failure, encoding issues

Strategy:
- Validate language codes before calling Translate
- Return English response if translation fails
- Handle special characters and encoding properly
- Preserve code blocks and technical terms
- Log translation failures for analysis

```python
def safe_translate(text, target_language):
    try:
        # Validate language
        if target_language not in SUPPORTED_LANGUAGES:
            logger.warning(f"Unsupported language: {target_language}")
            return text  # Return original
        
        # Protect code blocks
        text_with_placeholders, code_blocks = extract_code_blocks(text)
        
        # Translate
        response = translate_client.translate_text(
            Text=text_with_placeholders,
            SourceLanguageCode='en',
            TargetLanguageCode=target_language
        )
        
        # Restore code blocks
        translated = restore_code_blocks(
            response['TranslatedText'],
            code_blocks
        )
        
        return translated
        
    except Exception as e:
        logger.error(f"Translation failed: {e}")
        return text  # Fallback to original
```

**3. Cache Errors**

Errors: Redis connection failure, cache miss, serialization errors

Strategy:
- Gracefully degrade if cache unavailable
- Continue processing without cache
- Log cache failures for monitoring
- Implement circuit breaker pattern
- Auto-reconnect on connection loss

```python
class CacheService:
    def __init__(self):
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=5,
            recovery_timeout=60
        )
    
    def get(self, key):
        if self.circuit_breaker.is_open():
            return None  # Skip cache
        
        try:
            value = redis_client.get(key)
            self.circuit_breaker.record_success()
            return value
        except RedisConnectionError:
            self.circuit_breaker.record_failure()
            logger.warning("Cache unavailable, proceeding without cache")
            return None
```

**4. Database Errors**

Errors: DynamoDB throttling, item not found, conditional check failures

Strategy:
- Use exponential backoff for throttling
- Return default values for missing items
- Implement optimistic locking for updates
- Use batch operations where possible
- Monitor capacity and adjust provisioning

```python
def get_user_context(user_id):
    try:
        response = dynamodb_table.get_item(
            Key={'user_id': user_id}
        )
        return response.get('Item', create_default_context(user_id))
    except ClientError as e:
        if e.response['Error']['Code'] == 'ProvisionedThroughputExceededException':
            time.sleep(random.uniform(0.1, 0.5))
            return get_user_context(user_id)  # Retry once
        logger.error(f"DynamoDB error: {e}")
        return create_default_context(user_id)
```

**5. Authentication Errors**

Errors: Invalid token, expired token, unauthorized access

Strategy:
- Return 401 for invalid/expired tokens
- Provide clear error messages for token refresh
- Log authentication failures for security monitoring
- Rate limit failed authentication attempts
- Support token refresh flow

```python
def validate_request(event):
    token = event['headers'].get('Authorization', '').replace('Bearer ', '')
    
    if not token:
        return error_response(401, "Missing authentication token")
    
    try:
        claims = cognito_client.verify_token(token)
        return claims
    except TokenExpiredException:
        return error_response(401, "Token expired, please refresh")
    except InvalidTokenException:
        logger.warning(f"Invalid token attempt from IP: {event['requestContext']['identity']['sourceIp']}")
        return error_response(401, "Invalid authentication token")
```

**6. Input Validation Errors**

Errors: Missing required fields, invalid data types, malicious input

Strategy:
- Validate all inputs at API Gateway level
- Use JSON schemas for request validation
- Sanitize user inputs before processing
- Limit input sizes (code: 10KB, query: 1KB)
- Return 400 with specific validation errors

```python
def validate_code_explanation_request(body):
    errors = []
    
    if 'code' not in body:
        errors.append("Missing required field: code")
    elif len(body['code']) > 10240:  # 10KB limit
        errors.append("Code exceeds maximum size of 10KB")
    
    if 'language' not in body:
        errors.append("Missing required field: language")
    elif body['language'] not in SUPPORTED_LANGUAGES:
        errors.append(f"Unsupported language: {body['language']}")
    
    if errors:
        return {'valid': False, 'errors': errors}
    
    return {'valid': True}
```

### Error Response Format

All errors follow consistent JSON format:

```json
{
  "error": {
    "code": "BEDROCK_TIMEOUT",
    "message": "Request timed out while processing your query",
    "message_localized": "आपकी क्वेरी प्रोसेस करते समय टाइमआउट हो गया",
    "retry_after": 5,
    "request_id": "abc-123-def"
  }
}
```

### Monitoring and Alerting

**CloudWatch Alarms**:
- Bedrock error rate > 5%
- Cache hit rate < 30%
- API Gateway 5xx errors > 1%
- Lambda cold start > 3 seconds
- DynamoDB throttling events

**X-Ray Tracing**:
- Trace all requests end-to-end
- Identify slow components
- Track error propagation
- Monitor downstream dependencies

## Testing Strategy

### Dual Testing Approach

CodeSaathi uses both unit tests and property-based tests for comprehensive coverage:

**Unit Tests**: Verify specific examples, edge cases, and error conditions
- Test specific error messages and responses
- Validate integration points between components
- Check edge cases like empty inputs, special characters
- Verify error handling paths

**Property-Based Tests**: Verify universal properties across all inputs
- Test that explanations always contain code blocks unchanged
- Verify translations preserve technical terms
- Ensure cache keys are deterministic
- Validate that all responses include required fields

Both approaches are complementary and necessary for production quality.

### Unit Testing Strategy

**Framework**: pytest with moto for AWS service mocking

**Test Coverage Areas**:

1. **Code Explainer Tests**
   - Test explanation generation for various programming languages
   - Verify code block preservation during translation
   - Test caching behavior (hit and miss scenarios)
   - Validate model selection logic
   - Test error handling (Bedrock failures, translation errors)

2. **Debug Assistant Tests**
   - Test error message parsing for common error types
   - Verify context retrieval and personalization
   - Test multi-turn conversation handling
   - Validate structured response format
   - Test error pattern tracking

3. **Query Parser Tests**
   - Test Hinglish query parsing accuracy
   - Verify intent extraction for various query types
   - Test solution generation
   - Validate cache key generation
   - Test fallback behavior

4. **Translation Tests**
   - Test code block protection and restoration
   - Verify technical term preservation
   - Test batch translation
   - Validate S3 caching
   - Test error handling for unsupported languages

5. **Authentication Tests**
   - Test token validation
   - Verify role-based access control
   - Test guest session creation
   - Validate token refresh flow
   - Test rate limiting

**Example Unit Test**:
```python
def test_code_explanation_preserves_code_blocks():
    """Test that code blocks remain unchanged during translation"""
    code = "def hello(): print('world')"
    query = "Explain this function"
    language = "hi"
    
    response = code_explainer.explain_code(code, query, language, "user123")
    
    # Verify code appears unchanged in response
    assert code in response.explanation
    # Verify response is in Hindi
    assert contains_hindi_text(response.explanation)
    # Verify structure
    assert response.complexity is not None
```

### Property-Based Testing Strategy

**Framework**: Hypothesis (Python) for property-based testing

**Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with feature name and property number
- Tag format: `# Feature: codesaathi-platform, Property {N}: {description}`

**Key Properties to Test**:

Each correctness property from the design will be implemented as a property-based test. Properties will be identified through prework analysis of acceptance criteria.

**Example Property Test Structure**:
```python
from hypothesis import given, strategies as st

# Feature: codesaathi-platform, Property 1: Code preservation
@given(
    code=st.text(min_size=10, max_size=1000),
    language=st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu'])
)
def test_code_blocks_never_modified(code, language):
    """
    For any code and any target language,
    the code should appear unchanged in the explanation
    """
    query = "Explain this code"
    response = code_explainer.explain_code(code, query, language, "test_user")
    
    # Property: Original code must be present unchanged
    assert code in response.explanation
```

### Integration Testing

**Test Scenarios**:
1. End-to-end code explanation flow (API → Lambda → Bedrock → Response)
2. WebSocket debugging session with multiple turns
3. Chrome extension → API → Translation → Response
4. Learning path generation and progress tracking
5. Authentication flow with Cognito

**Tools**:
- AWS SAM Local for local Lambda testing
- Postman/Newman for API testing
- Selenium for Chrome extension testing

### Performance Testing

**Load Testing**:
- Simulate 1000 concurrent users
- Test cache hit rate under load
- Measure response times at different load levels
- Verify auto-scaling behavior

**Tools**: Locust, AWS CloudWatch Synthetics

**Target Metrics**:
- 95th percentile latency < 2 seconds
- Cache hit rate > 40%
- Zero errors under normal load
- Graceful degradation under extreme load

### Security Testing

**Areas**:
- Input validation and sanitization
- SQL injection attempts (though using DynamoDB)
- XSS prevention in responses
- Authentication bypass attempts
- Rate limiting effectiveness
- Token security

**Tools**: OWASP ZAP, AWS Inspector

### Monitoring in Production

**Key Metrics**:
- Request latency (p50, p95, p99)
- Error rates by error type
- Cache hit rates
- Bedrock token usage
- Cost per request
- User satisfaction (thumbs up/down)

**Dashboards**:
- Real-time operations dashboard
- Cost analysis dashboard
- User engagement metrics
- Model performance comparison (Haiku vs Sonnet)


## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property 1: Code Block Preservation During Translation

*For any* code snippet and any target language, when the code is included in an explanation and that explanation is translated, the code snippet should appear unchanged in the translated explanation.

**Validates: Requirements 1.6**

**Rationale**: This is a critical round-trip property. Code is the universal language of programming and must never be modified during translation. This property ensures that students can copy-paste code examples without worrying about translation artifacts.

### Property 2: Language-Specific Response Generation

*For any* user query with a specified target language, the response explanation should contain text in the requested language (verified by language detection or character set analysis).

**Validates: Requirements 1.1, 2.1, 6.5, 7.6**

**Rationale**: This property ensures that the platform actually delivers on its core promise of multilingual support. Every response must be in the user's chosen language.

### Property 3: Technical Term Preservation

*For any* code explanation containing technical programming terms (function, variable, array, loop, etc.), those terms should appear in English within the explanation, even when the explanation is in another language.

**Validates: Requirements 1.2, 4.3**

**Rationale**: Technical terms are the vocabulary of programming. Preserving them in English while explaining concepts in native languages helps students build the technical vocabulary needed for their careers while understanding concepts in their mother tongue.

### Property 4: Structured Explanation Format

*For any* code explanation request, the response should contain structured content with numbered steps, bullet points, or clear sections.

**Validates: Requirements 1.3**

**Rationale**: Structured explanations are easier to follow and understand. This property ensures consistency in how information is presented to learners.

### Property 5: Complexity Analysis Inclusion

*For any* code explanation, the response should include time and/or space complexity information (detected by keywords like "O(n)", "complexity", "time", "space").

**Validates: Requirements 1.8, 3.8**

**Rationale**: Understanding algorithmic complexity is crucial for writing efficient code. This property ensures that every explanation includes this important information.

### Property 6: Inefficiency Detection

*For any* code snippet containing known inefficiencies (e.g., nested loops with O(n²) when O(n) is possible, missing memoization in recursion), the explanation should identify and mention these inefficiencies.

**Validates: Requirements 1.4**

**Rationale**: Helping students recognize inefficient patterns is key to their growth as developers. This property ensures the platform actively teaches optimization.

### Property 7: Debug Response Structure

*For any* debugging request with an error message and code, the response should contain all required sections: problem identification, error meaning, location reference, solution steps, and prevention tips.

**Validates: Requirements 2.3**

**Rationale**: Consistent structure helps students learn a systematic approach to debugging. This property ensures every debugging session follows best practices.

### Property 8: Line Number Reference in Debugging

*For any* error message that includes line number information, the debugging response should reference that specific line number.

**Validates: Requirements 2.2**

**Rationale**: Precise error location is critical for efficient debugging. This property ensures students know exactly where to look.

### Property 9: Context-Aware Debugging

*For any* user with existing error history in their context, when they request debugging help, the response should reference or consider their past error patterns (detectable by checking if response mentions "similar to before" or references past errors).

**Validates: Requirements 2.4**

**Rationale**: Personalization makes learning more effective. This property ensures the platform learns from each user's mistakes and provides tailored guidance.

### Property 10: Multi-Turn Context Preservation

*For any* conversation with multiple turns (debugging or interview), later responses should reference or build upon earlier exchanges in the conversation.

**Validates: Requirements 2.5, 7.4, 7.7**

**Rationale**: Maintaining context is essential for natural, effective conversations. This property ensures the AI doesn't "forget" what was discussed earlier.

### Property 11: Corrected Code Provision

*For any* debugging request where a fix is suggested, the response should include corrected code (detectable by code blocks in the response).

**Validates: Requirements 2.6**

**Rationale**: Showing the fix helps students learn by example. This property ensures debugging help is actionable, not just theoretical.

### Property 12: Error Pattern Tracking

*For any* error processed through the debug assistant, the user's context should be updated to include that error type in their history.

**Validates: Requirements 2.8**

**Rationale**: Tracking error patterns enables personalized learning and helps identify knowledge gaps. This property ensures the system learns about each user over time.

### Property 13: Structured Intent Extraction

*For any* code-switched query, the parser should return a structured intent object containing at minimum: programming_task, programming_language, and concepts fields.

**Validates: Requirements 3.1**

**Rationale**: Structured intent extraction is the foundation of understanding user queries. This property ensures queries are properly parsed before generating solutions.

### Property 14: Mixed Language Query Handling

*For any* query containing words from multiple languages (detected by mixed scripts or language markers), the parser should successfully extract intent without errors.

**Validates: Requirements 3.2**

**Rationale**: Code-switching is natural for Indian developers. This property ensures the platform handles the way users actually communicate.

### Property 15: Solution Completeness

*For any* parsed query intent, the generated solution should contain both working code and an explanation (verified by presence of code blocks and explanatory text).

**Validates: Requirements 3.4**

**Rationale**: Complete solutions include both the "what" (code) and the "why" (explanation). This property ensures students learn, not just copy-paste.

### Property 16: Documentation Code Block Preservation

*For any* documentation page containing code blocks, after translation, all code blocks should be identical to the original (byte-for-byte match).

**Validates: Requirements 4.1**

**Rationale**: This is the same critical property as Property 1, but specifically for documentation translation. Code must never be corrupted during translation.

### Property 17: Translation Caching Consistency

*For any* documentation URL and target language, requesting translation multiple times should return identical results (deterministic translation).

**Validates: Requirements 4.5**

**Rationale**: Caching requires determinism. This property ensures translations are consistent and cacheable, improving performance and reducing costs.

### Property 18: Learning Path Structure

*For any* generated learning path, it should contain exactly 12 weeks of content, with each week containing modules, projects, and assessments.

**Validates: Requirements 5.1, 5.3**

**Rationale**: Consistent structure ensures quality and completeness. This property validates that every learning path meets the platform's standards.

### Property 19: Context-Aware Learning Path Generation

*For any* user with completed topics or weak areas in their context, the generated learning path should reference or account for this information (detectable by checking if path avoids completed topics or emphasizes weak areas).

**Validates: Requirements 5.2**

**Rationale**: Personalization is key to effective learning. This property ensures learning paths are tailored to each user's needs.

### Property 20: Progress Tracking Round-Trip

*For any* module completion event, updating the user's progress and then retrieving their context should reflect the completed module.

**Validates: Requirements 5.5, 5.8**

**Rationale**: This is a round-trip property ensuring data persistence works correctly. Progress tracking is meaningless if data isn't reliably stored and retrieved.

### Property 21: Learning Path Language Consistency

*For any* user with a preferred language, all content in their generated learning path should be in that language.

**Validates: Requirements 5.6**

**Rationale**: Language consistency throughout the learning journey is essential for comprehension. This property ensures no English-only content sneaks into non-English paths.

### Property 22: Weak Area Identification

*For any* user with assessment scores below 60% on specific topics, those topics should appear in their weak_areas list in the user context.

**Validates: Requirements 5.7**

**Rationale**: Identifying weak areas is the first step to addressing them. This property ensures the system accurately tracks where users need help.

### Property 23: Code Review Structure

*For any* code review request, the response should contain sections for: what's done well, bugs/issues, better approaches, style improvements, and learning resources.

**Validates: Requirements 6.1, 6.2**

**Rationale**: Comprehensive code reviews cover multiple dimensions. This property ensures reviews are thorough and educational.

### Property 24: Code Review Explanation Completeness

*For any* improvement suggestion in a code review, there should be an accompanying explanation of why the improvement is beneficial.

**Validates: Requirements 6.6**

**Rationale**: Suggestions without explanations don't teach. This property ensures every recommendation is a learning opportunity.

### Property 25: Interview Difficulty Progression

*For any* interview simulation with multiple questions, the difficulty level of questions should be non-decreasing (later questions should be at least as difficult as earlier ones).

**Validates: Requirements 7.2**

**Rationale**: Progressive difficulty helps build confidence and accurately assesses skill level. This property ensures interviews follow pedagogical best practices.

### Property 26: Interview Feedback Provision

*For any* completed interview session, a feedback response should be generated containing performance analysis.

**Validates: Requirements 7.5**

**Rationale**: Feedback is essential for improvement. This property ensures every interview concludes with actionable insights.

### Property 27: Authentication Context Retrieval

*For any* successful user sign-in, the user's context should be retrievable from storage immediately after authentication.

**Validates: Requirements 8.2**

**Rationale**: This is a round-trip property ensuring authentication and data retrieval work together. Users expect their data to be available after signing in.

### Property 28: Protected Resource Access Control

*For any* request to a protected resource without a valid authentication token, the request should be rejected with a 401 status code.

**Validates: Requirements 8.4**

**Rationale**: Access control is fundamental to security. This property ensures unauthorized users cannot access protected features.

### Property 29: Role-Based Feature Access

*For any* user with a specific role (free/pro), they should only be able to access features permitted for that role.

**Validates: Requirements 8.5**

**Rationale**: Role-based access control ensures fair usage and supports the business model. This property validates the authorization system.

### Property 30: Authentication Error Clarity

*For any* failed authentication attempt, an error response with a clear error message should be returned.

**Validates: Requirements 8.6**

**Rationale**: Clear error messages help users understand and resolve authentication issues. This property ensures good user experience even in error cases.

### Property 31: Rate Limiting Enforcement

*For any* IP address or user exceeding the configured rate limit, subsequent requests should be throttled or rejected with a 429 status code.

**Validates: Requirements 9.3, 16.3**

**Rationale**: Rate limiting protects the platform from abuse and ensures fair resource allocation. This property validates the throttling mechanism.

### Property 32: Request Validation

*For any* request with invalid schema (missing required fields, wrong data types), the API should reject it with a 400 status code and validation error details.

**Validates: Requirements 9.4**

**Rationale**: Input validation is the first line of defense against bad data. This property ensures only well-formed requests are processed.

### Property 33: Request Logging

*For any* API request, a corresponding log entry should be created in the logging system.

**Validates: Requirements 9.7**

**Rationale**: Comprehensive logging is essential for debugging, monitoring, and security auditing. This property ensures no request goes unlogged.

### Property 34: Cache Key Determinism

*For any* content (code, query, documentation), generating a cache key multiple times should produce the same key (deterministic hashing).

**Validates: Requirements 10.6**

**Rationale**: Deterministic cache keys are essential for cache hits. This property ensures the caching system works reliably.

### Property 35: Model Selection for Simple Queries

*For any* query classified as "simple" (short input, short expected output, simple explanation), the system should select Claude 3 Haiku as the model.

**Validates: Requirements 11.1**

**Rationale**: Cost optimization requires intelligent model selection. This property ensures simple queries use the cheaper, faster model.

### Property 36: Model Selection for Complex Queries

*For any* query classified as "complex" (debugging, code review, learning path generation), the system should select Claude 3.5 Sonnet as the model.

**Validates: Requirements 11.2**

**Rationale**: Complex reasoning requires the more capable model. This property ensures quality is maintained for difficult tasks.

### Property 37: Metrics Publication

*For any* significant operation (API call, Bedrock invocation, cache hit/miss), corresponding metrics should be published to CloudWatch.

**Validates: Requirements 12.1**

**Rationale**: Metrics enable monitoring and optimization. This property ensures the platform is observable.

### Property 38: Request Tracing

*For any* request processed by Lambda functions, an X-Ray trace should be created.

**Validates: Requirements 12.2**

**Rationale**: Distributed tracing helps identify performance bottlenecks. This property ensures every request is traceable.

### Property 39: Error Logging

*For any* error or exception, a detailed log entry should be created containing error type, message, stack trace, and request context.

**Validates: Requirements 12.4**

**Rationale**: Detailed error logs are essential for debugging production issues. This property ensures errors are properly captured.

### Property 40: User Profile Storage Round-Trip

*For any* user profile, storing it in DynamoDB and then retrieving it should return an equivalent profile (all fields match).

**Validates: Requirements 13.1**

**Rationale**: This is a fundamental round-trip property for data persistence. User data must be reliably stored and retrieved.

### Property 41: Code Sample Storage Round-Trip

*For any* code sample, storing it in S3 and then retrieving it should return identical content (byte-for-byte match).

**Validates: Requirements 13.2**

**Rationale**: Code samples must be stored without corruption. This property ensures S3 storage is reliable for code.

### Property 42: Data Consistency After Updates

*For any* write operation to user data, a subsequent read should reflect the written value (read-after-write consistency).

**Validates: Requirements 13.6**

**Rationale**: Data consistency is fundamental to user trust. This property ensures updates are immediately visible.

### Property 43: Code Sample Organization

*For any* code sample stored with language and topic metadata, it should be retrievable by querying for that language and topic combination.

**Validates: Requirements 13.7**

**Rationale**: Proper organization enables efficient retrieval. This property ensures the storage schema supports the required access patterns.

### Property 44: Native Language Comment to Code Generation

*For any* comment written in a supported native language (Hindi, Tamil, etc.), the VS Code extension should generate appropriate code that implements the comment's intent.

**Validates: Requirements 14.3**

**Rationale**: This feature enables developers to think in their native language while coding. This property ensures the translation from intent to code works correctly.

### Property 45: VS Code Error Explanation Language

*For any* error in VS Code with a user who has a preferred language set, the error explanation should be in that language.

**Validates: Requirements 14.5**

**Rationale**: Consistent language support across all features is essential. This property ensures VS Code integration respects language preferences.

### Property 46: VS Code Extension Caching

*For any* explanation request in VS Code, making the same request again should return a cached result (faster response, no Bedrock call).

**Validates: Requirements 14.8**

**Rationale**: Caching improves performance and reduces costs. This property ensures the VS Code extension benefits from caching.

### Summary of Properties

Total Properties: 46
- Round-trip properties: 7 (Properties 1, 16, 20, 27, 40, 41, 42)
- Structural properties: 11 (Properties 4, 7, 13, 15, 18, 23, 24, 26, 30, 39, 43)
- Language consistency properties: 5 (Properties 2, 3, 21, 44, 45)
- Context awareness properties: 5 (Properties 9, 10, 12, 19, 22)
- Access control properties: 4 (Properties 28, 29, 31, 32)
- Caching properties: 4 (Properties 17, 34, 46, and implicit in others)
- Model selection properties: 2 (Properties 35, 36)
- Monitoring properties: 3 (Properties 37, 38, 39)
- Other correctness properties: 5 (Properties 5, 6, 8, 11, 25)

These properties provide comprehensive coverage of the platform's correctness requirements and will be implemented as property-based tests during the implementation phase.
