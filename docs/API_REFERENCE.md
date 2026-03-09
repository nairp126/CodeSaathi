# CodeSaathi Platform - API Reference

**Version:** 1.0.0  
**Last Updated:** March 9, 2026  
**Base URL:** `https://api.codesaathi.com/v1`

---

## 📋 Table of Contents

1. [Authentication](#authentication)
2. [Code Explanation API](#code-explanation-api)
3. [Debug Assistant API](#debug-assistant-api)
4. [Hinglish Query API](#hinglish-query-api)
5. [Interview Bot API](#interview-bot-api)
6. [Code Review API](#code-review-api)
7. [Learning Path API](#learning-path-api)
8. [Documentation Translation API](#documentation-translation-api)
9. [User Management API](#user-management-api)
10. [Error Codes](#error-codes)
11. [Rate Limiting](#rate-limiting)

---

## Authentication

All API requests require authentication using JWT tokens obtained from the authentication endpoints.

### Sign Up

Create a new user account.

**Endpoint:** `POST /auth/signup`

**Request:**
```json
{
  "email": "student@example.com",
  "password": "SecurePass123!",
  "name": "Rahul Kumar",
  "preferred_language": "hi"
}
```

**Response:** `201 Created`
```json
{
  "user_id": "usr_abc123",
  "email": "student@example.com",
  "name": "Rahul Kumar",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

### Sign In

Authenticate an existing user.

**Endpoint:** `POST /auth/signin`

**Request:**
```json
{
  "email": "student@example.com",
  "password": "SecurePass123!"
}
```

**Response:** `200 OK`
```json
{
  "user_id": "usr_abc123",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

### Refresh Token

Get a new access token using refresh token.

**Endpoint:** `POST /auth/refresh`

**Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

### Authorization Header

Include the access token in all authenticated requests:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## Code Explanation API

### Explain Code

Get code explained in your native language.

**Endpoint:** `POST /explain`

**Headers:**
```
Authorization: Bearer {access_token}
Content-Type: application/json
```

**Request:**
```json
{
  "code": "def factorial(n):\n    return 1 if n <= 1 else n * factorial(n-1)",
  "query": "Explain this function",
  "language": "hi",
  "programming_language": "python"
}
```

**Parameters:**
- `code` (string, required): The code to explain
- `query` (string, optional): Specific question about the code
- `language` (string, required): Target language (hi, ta, te, bn, mr, gu, en)
- `programming_language` (string, required): Programming language of the code

**Response:** `200 OK`
```json
{
  "explanation": "यह फ़ंक्शन factorial की गणना करता है। यह recursive approach का उपयोग करता है...",
  "complexity": {
    "time": "O(n)",
    "space": "O(n)"
  },
  "suggestions": [
    "Consider using iterative approach for better space complexity",
    "Add input validation for negative numbers"
  ],
  "cached": false,
  "response_time_ms": 1250,
  "model_used": "claude-3-5-sonnet"
}
```

**Error Response:** `400 Bad Request`
```json
{
  "error": "invalid_request",
  "message": "Code parameter is required",
  "details": {
    "field": "code",
    "issue": "missing"
  }
}
```

---

## Debug Assistant API

### Start Debug Session

Start a new debugging conversation.

**Endpoint:** `POST /debug`

**Request:**
```json
{
  "error_message": "TypeError: 'str' object is not callable",
  "code": "name = 'John'\nprint(name())",
  "language": "hi",
  "programming_language": "python",
  "conversation_id": null
}
```

**Parameters:**
- `error_message` (string, required): The error message
- `code` (string, required): The problematic code
- `language` (string, required): Target language
- `programming_language` (string, required): Programming language
- `conversation_id` (string, optional): For multi-turn conversations

**Response:** `200 OK`
```json
{
  "conversation_id": "conv_xyz789",
  "problem": "आप string को function की तरह call कर रहे हैं",
  "explanation": "name एक string variable है, function नहीं। Python में () का उपयोग functions को call करने के लिए होता है।",
  "location": "Line 2: print(name())",
  "solution": [
    "print(name) का उपयोग करें, print(name()) नहीं",
    "Parentheses को हटा दें"
  ],
  "corrected_code": "name = 'John'\nprint(name)",
  "prevention": "याद रखें कि () केवल functions के साथ use होते हैं, variables के साथ नहीं",
  "response_time_ms": 1450
}
```

### Continue Debug Conversation

Continue an existing debugging conversation.

**Endpoint:** `POST /debug`

**Request:**
```json
{
  "conversation_id": "conv_xyz789",
  "message": "But what if I want to make name a function?",
  "language": "hi"
}
```

**Response:** `200 OK`
```json
{
  "conversation_id": "conv_xyz789",
  "response": "अगर आप name को function बनाना चाहते हैं, तो आप इस तरह define कर सकते हैं:\n\ndef name():\n    return 'John'\n\nprint(name())",
  "code_example": "def name():\n    return 'John'\n\nprint(name())",
  "response_time_ms": 980
}
```

---

## Hinglish Query API

### Parse Hinglish Query

Parse code-switched queries and generate code.

**Endpoint:** `POST /query`

**Request:**
```json
{
  "query": "array me duplicate kaise remove kare python me",
  "language": "hi"
}
```

**Parameters:**
- `query` (string, required): The Hinglish query
- `language` (string, required): Target language for explanation

**Response:** `200 OK`
```json
{
  "intent": "remove_duplicates",
  "programming_language": "python",
  "code": "# Method 1: Using set\nunique_list = list(set(my_array))\n\n# Method 2: Using dict.fromkeys()\nunique_list = list(dict.fromkeys(my_array))\n\n# Method 3: Using loop\nunique_list = []\nfor item in my_array:\n    if item not in unique_list:\n        unique_list.append(item)",
  "explanation": "Python में array से duplicates हटाने के तीन तरीके हैं:\n\n1. set() का उपयोग - सबसे आसान और fast\n2. dict.fromkeys() - order maintain करता है\n3. Loop - manual control के लिए",
  "complexity": {
    "method1": "O(n) time, O(n) space",
    "method2": "O(n) time, O(n) space",
    "method3": "O(n²) time, O(n) space"
  },
  "tips": [
    "set() method सबसे fast है लेकिन order maintain नहीं करता",
    "Python 3.7+ में dict order maintain करता है"
  ],
  "response_time_ms": 1100
}
```

---

## Interview Bot API

### Start Interview

Start a new mock interview session.

**Endpoint:** `POST /interview/start`

**Request:**
```json
{
  "topic": "Data Structures",
  "language": "hi",
  "skill_level": "intermediate"
}
```

**Parameters:**
- `topic` (string, required): Interview topic (Data Structures, Algorithms, Python, etc.)
- `language` (string, required): Target language
- `skill_level` (string, required): beginner, intermediate, advanced

**Response:** `200 OK`
```json
{
  "interview_id": "int_abc123",
  "question": {
    "number": 1,
    "text": "Array और Linked List में क्या अंतर है?",
    "difficulty": "easy",
    "topic": "Data Structures"
  },
  "total_questions": 5,
  "is_complete": false
}
```

### Submit Answer

Submit an answer to an interview question.

**Endpoint:** `POST /interview/answer`

**Request:**
```json
{
  "interview_id": "int_abc123",
  "answer": "Array में elements contiguous memory में store होते हैं जबकि linked list में scattered होते हैं...",
  "request_hint": false
}
```

**Parameters:**
- `interview_id` (string, required): Interview session ID
- `answer` (string, required): Your answer
- `request_hint` (boolean, optional): Request a hint instead of submitting

**Response (Next Question):** `200 OK`
```json
{
  "interview_id": "int_abc123",
  "feedback": "अच्छा जवाब! आपने memory organization का अंतर सही बताया। Time complexity के बारे में भी बता सकते थे।",
  "score": 7,
  "question": {
    "number": 2,
    "text": "Binary Search Tree में element insert करने का time complexity क्या है?",
    "difficulty": "easy",
    "topic": "Data Structures"
  },
  "is_complete": false
}
```

**Response (Interview Complete):** `200 OK`
```json
{
  "interview_id": "int_abc123",
  "is_complete": true,
  "performance_summary": {
    "overall_rating": "Good",
    "total_score": 32,
    "max_score": 50,
    "percentage": 64,
    "summary": "आपने interview में अच्छा performance दिया...",
    "strengths": [
      "Basic concepts की अच्छी समझ",
      "Clear explanations"
    ],
    "improvements": [
      "Time complexity analysis पर ध्यान दें",
      "Edge cases के बारे में सोचें"
    ],
    "study_topics": [
      "Tree traversal algorithms",
      "Dynamic programming basics"
    ],
    "questions": [
      {
        "number": 1,
        "difficulty": "easy",
        "score": 7,
        "max_score": 10
      },
      {
        "number": 2,
        "difficulty": "easy",
        "score": 8,
        "max_score": 10
      }
    ],
    "hints_used": 2
  }
}
```

### Request Hint

Get a hint for the current question.

**Request:**
```json
{
  "interview_id": "int_abc123",
  "answer": "",
  "request_hint": true
}
```

**Response:** `200 OK`
```json
{
  "interview_id": "int_abc123",
  "hint": "सोचें कि BST में left subtree और right subtree कैसे organized होते हैं...",
  "hint_level": 1,
  "question": {
    "number": 2,
    "text": "Binary Search Tree में element insert करने का time complexity क्या है?",
    "difficulty": "easy"
  }
}
```

---

## Code Review API

### Request Code Review

Get code reviewed for best practices.

**Endpoint:** `POST /review`

**Request:**
```json
{
  "code": "def calculate(a, b):\n    return a + b",
  "language": "hi",
  "programming_language": "python",
  "review_type": "comprehensive"
}
```

**Parameters:**
- `code` (string, required): Code to review
- `language` (string, required): Target language
- `programming_language` (string, required): Programming language
- `review_type` (string, optional): quick, comprehensive, security

**Response:** `200 OK`
```json
{
  "overall_rating": "Good",
  "score": 7.5,
  "issues": [
    {
      "severity": "medium",
      "category": "documentation",
      "line": 1,
      "message": "Function में docstring नहीं है",
      "suggestion": "Function के purpose को explain करने के लिए docstring add करें"
    },
    {
      "severity": "low",
      "category": "naming",
      "line": 1,
      "message": "Function name ज्यादा descriptive हो सकता है",
      "suggestion": "'calculate' की जगह 'add_numbers' use करें"
    }
  ],
  "strengths": [
    "Code simple और readable है",
    "Function properly defined है"
  ],
  "improvements": [
    "Type hints add करें",
    "Input validation add करें",
    "Docstring add करें"
  ],
  "improved_code": "def add_numbers(a: float, b: float) -> float:\n    \"\"\"\n    Add two numbers and return the result.\n    \n    Args:\n        a: First number\n        b: Second number\n    \n    Returns:\n        Sum of a and b\n    \"\"\"\n    return a + b",
  "response_time_ms": 1350
}
```

---

## Learning Path API

### Generate Learning Path

Generate a personalized learning path.

**Endpoint:** `POST /learning-path`

**Request:**
```json
{
  "goal": "Learn web development",
  "current_level": "beginner",
  "language": "hi",
  "time_commitment": "2 hours/day",
  "duration": "3 months"
}
```

**Response:** `200 OK`
```json
{
  "path_id": "path_xyz789",
  "title": "Web Development Learning Path",
  "duration": "3 months",
  "modules": [
    {
      "week": 1,
      "title": "HTML Basics",
      "topics": [
        "HTML structure",
        "Common tags",
        "Forms and inputs"
      ],
      "resources": [
        {
          "type": "tutorial",
          "title": "HTML Tutorial",
          "url": "https://..."
        }
      ],
      "practice": [
        "Create a personal webpage",
        "Build a contact form"
      ]
    }
  ],
  "milestones": [
    {
      "week": 4,
      "title": "Build your first website"
    }
  ]
}
```

---

## Documentation Translation API

### Translate Documentation Page

Translate a documentation page into an Indian language while preserving code blocks.

**Endpoint:** `POST /translate-docs`

**Request:**
```json
{
  "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
  "content": "<html content or extracted text>",
  "target_language": "hi",
  "source_language": "en"
}
```

**Parameters:**
- `url` (string, optional): Source URL for cache key generation
- `content` (string, required): Page text content to translate
- `target_language` (string, required): Target language code (hi, ta, te, bn, mr, gu)
- `source_language` (string, optional): Source language, default `en`

**Response:** `200 OK`
```json
{
  "translated_content": "JavaScript एक lightweight, interpreted programming language है...",
  "target_language": "hi",
  "cached": false,
  "code_blocks_preserved": 12,
  "response_time_ms": 980
}
```

**Note:** Code blocks (` ``` ` and inline `` ` `` ) are extracted before translation and re-inserted unchanged to preserve code accuracy.

---

## User Management API

### Get User Profile

**Endpoint:** `GET /user/profile`

**Response:** `200 OK`
```json
{
  "user_id": "usr_abc123",
  "email": "student@example.com",
  "name": "Rahul Kumar",
  "preferred_language": "hi",
  "skill_level": "intermediate",
  "created_at": "2026-01-15T10:30:00Z",
  "stats": {
    "total_queries": 150,
    "interviews_completed": 5,
    "code_reviews": 12,
    "learning_paths": 2
  }
}
```

### Update User Profile

**Endpoint:** `PUT /user/profile`

**Request:**
```json
{
  "name": "Rahul Kumar",
  "preferred_language": "ta",
  "skill_level": "advanced"
}
```

**Response:** `200 OK`
```json
{
  "user_id": "usr_abc123",
  "message": "Profile updated successfully"
}
```

---

## Error Codes

| Code | Message | Description |
|------|---------|-------------|
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Missing or invalid authentication |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Service temporarily unavailable |

### Error Response Format

```json
{
  "error": "error_code",
  "message": "Human-readable error message",
  "details": {
    "field": "parameter_name",
    "issue": "specific_issue"
  },
  "request_id": "req_abc123"
}
```

---

## Rate Limiting

### Limits

| Tier | Requests per Minute | Requests per Day |
|------|---------------------|------------------|
| Free | 20 | 1,000 |
| Basic | 60 | 5,000 |
| Pro | 120 | 20,000 |
| Enterprise | Custom | Custom |

### Rate Limit Headers

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1678901234
```

### Rate Limit Exceeded Response

```json
{
  "error": "rate_limit_exceeded",
  "message": "Rate limit exceeded. Please try again later.",
  "retry_after": 60
}
```

---

## Supported Languages

| Language | Code | Native Name |
|----------|------|-------------|
| Hindi | `hi` | हिन्दी |
| Tamil | `ta` | தமிழ் |
| Telugu | `te` | తెలుగు |
| Bengali | `bn` | বাংলা |
| Marathi | `mr` | मराठी |
| Gujarati | `gu` | ગુજરાતી |
| English | `en` | English |

---

## Webhooks (Coming Soon)

Subscribe to events:
- `interview.completed`
- `learning_path.milestone_reached`
- `code_review.completed`

---

## SDKs

### Python SDK

```python
from codesaathi import CodeSaathi

client = CodeSaathi(api_key="your_api_key")

# Explain code
result = client.explain_code(
    code="def hello(): print('world')",
    language="hi"
)
print(result.explanation)
```

### JavaScript SDK

```javascript
import { CodeSaathi } from 'codesaathi-sdk';

const client = new CodeSaathi({ apiKey: 'your_api_key' });

// Explain code
const result = await client.explainCode({
  code: "function hello() { console.log('world'); }",
  language: 'hi'
});
console.log(result.explanation);
```

---

## Changelog

### v1.0.0 (2026-03-09)
- Initial API release
- Code explanation endpoint (`/explain`)
- Debug assistant endpoint (`/debug`)
- Hinglish query endpoint (`/query`)
- Interview bot endpoints (`/interview/start`, `/interview/answer`)
- Code review endpoint (`/review`)
- Learning path endpoint (`/learning-path`)
- Documentation translation endpoint (`/translate-docs`)
- Authentication endpoints (`/auth/signup`, `/auth/signin`, `/auth/refresh`)

---

## Support

- 📧 Email: api-support@codesaathi.com
- 📖 Documentation: https://docs.codesaathi.com
- 💬 Discord: https://discord.gg/codesaathi
- 🐛 Issues: https://github.com/codesaathi/platform/issues

---

**Last Updated:** March 9, 2026  
**API Version:** 1.0.0
