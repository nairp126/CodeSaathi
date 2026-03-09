# Demo User Accounts

This directory contains demo user account data for the CodeSaathi platform demonstration.

## Demo Users

### 1. Priya Sharma (Beginner - Free Tier)
- **Email**: priya.sharma@example.com
- **User ID**: demo_user_001
- **Role**: Free
- **Language**: Hindi
- **Skill Level**: Beginner
- **Progress**: 25% (3/12 modules completed)
- **Queries**: 45 total
- **Weak Areas**: Loops, error handling
- **Common Errors**: IndentationError, NameError

**Use Case**: Demonstrates beginner learning journey with common Python errors

### 2. Rahul Verma (Intermediate - Pro Tier)
- **Email**: rahul.verma@example.com
- **User ID**: demo_user_002
- **Role**: Pro
- **Language**: Hindi
- **Skill Level**: Intermediate
- **Progress**: 67% (8/12 modules completed)
- **Queries**: 187 total
- **Weak Areas**: Recursion, dynamic programming
- **Common Errors**: RecursionError, TypeError

**Use Case**: Demonstrates intermediate learner working on advanced topics

### 3. Amit Patel (Beginner - Free Tier, JavaScript)
- **Email**: amit.patel@example.com
- **User ID**: demo_user_003
- **Role**: Free
- **Language**: English
- **Skill Level**: Beginner
- **Progress**: 20% (2/10 modules completed)
- **Queries**: 32 total
- **Weak Areas**: Async/await, promises, closures
- **Common Errors**: ReferenceError, TypeError

**Use Case**: Demonstrates JavaScript learner struggling with async concepts

### 4. Neha Singh (Advanced - Pro Tier)
- **Email**: neha.singh@example.com
- **User ID**: demo_user_004
- **Role**: Pro
- **Language**: Hindi
- **Skill Level**: Advanced
- **Progress**: 92% (11/12 modules completed)
- **Queries**: 312 total
- **Weak Areas**: Machine learning, distributed systems
- **Common Errors**: ConcurrencyError, NullPointerException

**Use Case**: Demonstrates advanced learner exploring ML and system design

### 5. Guest User (Limited Access)
- **Email**: guest_user@example.com
- **User ID**: demo_user_005
- **Role**: Guest
- **Language**: Hindi
- **Skill Level**: Beginner
- **Progress**: 0% (just started)
- **Queries**: 8 total
- **Limitations**: 10 queries/day, limited features

**Use Case**: Demonstrates guest access with feature restrictions

## Setup Instructions

### Create Demo Accounts in DynamoDB

```bash
# Set environment variables (optional)
export USERS_TABLE=codesaathi-users
export CONTEXT_TABLE=codesaathi-context

# Create demo accounts
python demo_data/user_accounts/create_demo_users.py
```

The script will:
1. Load demo user data from `demo_users.json`
2. Create user profiles in the `codesaathi-users` table
3. Create user context entries in the `codesaathi-context` table
4. Verify all accounts were created successfully

### Delete Demo Accounts

To clean up demo accounts after the demo:

```bash
python demo_data/user_accounts/create_demo_users.py --delete
```

## Account Structure

Each demo account includes:

### User Profile (in `codesaathi-users` table)
- user_id (primary key)
- email
- name
- preferred_language
- skill_level
- subscription_tier (role)
- preferences (learning style, hours/week, theme)

### User Context (in `codesaathi-context` table)

Three context entries per user:

1. **Progress Context** (`context_type: "progress"`)
   - completed_topics
   - weak_areas
   - recent_topics
   - total_queries

2. **Errors Context** (`context_type: "errors"`)
   - frequent_errors (type, count, language)

3. **Learning Progress** (`context_type: "learning_progress"`)
   - current_module
   - modules_completed
   - overall_progress
   - last_assessment_score
   - weak_concepts

## Demo Scenarios

### Scenario 1: Beginner with Common Errors
**User**: Priya Sharma (demo_user_001)
- Show personalized debugging based on frequent IndentationError
- Demonstrate progress tracking (25% complete)
- Show weak area identification (loops, error handling)

### Scenario 2: Pro User with Advanced Topics
**User**: Rahul Verma (demo_user_002)
- Show complex query handling (recursion, dynamic programming)
- Demonstrate learning path adaptation based on weak areas
- Show high engagement (187 queries)

### Scenario 3: Guest User Limitations
**User**: Guest User (demo_user_005)
- Show limited feature access
- Demonstrate query limits (10/day)
- Show upgrade prompts for pro features

### Scenario 4: Multi-language Support
**User**: Amit Patel (demo_user_003)
- Show English language preference
- Demonstrate JavaScript-specific help
- Show async/await debugging

### Scenario 5: Context-Aware Assistance
**User**: Neha Singh (demo_user_004)
- Show advanced-level explanations
- Demonstrate multi-language support (Python + Java)
- Show system design and architecture topics

## Requirements Validation

This demo data validates:

- **Requirement 8.1**: Multiple authentication methods (email, Google, guest)
- **Requirement 8.2**: User context retrieval and personalization
- **Requirement 8.5**: Role-based access control (free, pro, guest)
- **Requirement 13.1**: User profile and progress storage
- **Requirement 13.3**: Fast data persistence (<1 second)
- **Requirement 13.6**: Data consistency across operations

## Testing

To test account creation locally:

```python
import boto3
import json

# Load demo users
with open('demo_data/user_accounts/demo_users.json', 'r') as f:
    data = json.load(f)

# Check user structure
user = data['users'][0]
print(f"User: {user['name']}")
print(f"Skill Level: {user['skill_level']}")
print(f"Progress: {user['learning_progress']['overall_progress']*100}%")
```

## Notes

- All demo accounts use example.com email addresses
- Passwords are managed through Cognito (not stored in JSON)
- Guest account has feature limitations defined
- All timestamps use ISO 8601 format with UTC timezone
- User IDs follow the pattern `demo_user_XXX` for easy identification
