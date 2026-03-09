# Chrome Extension Backend Status

## Critical Issue: Backend Endpoint Not Implemented

The Chrome extension is trying to call `/translate-docs` endpoint, but this **does not exist** in the backend.

### Current Error:
```
Translation failed: API error: 403
```

### Root Cause:
- The `/translate-docs` endpoint is not defined in `infrastructure/template.yaml`
- No Lambda handler exists for documentation translation
- API Gateway rejects the request with 403

## Available Backend Endpoints

Current endpoints (from lambda handlers):
- `/auth/*` - Authentication
- `/code-review` - Code review
- `/code-explainer` - Code explanation
- `/debug-assistant` - Debug help
- `/hinglish-query` - Hinglish queries
- `/interview` - Interview bot
- `/learning-path` - Learning paths
- `/progress` - Progress tracking
- `/query-history` - Query history

**Missing**: `/translate-docs`

## Solution: Implement Backend Endpoint

### Step 1: Create Lambda Handler

Create `lambda/handler_translate_docs.py`:

```python
import json
import boto3
from typing import Dict, List, Any

translate_client = boto3.client('translate')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    try:
        body = json.loads(event['body'])
        
        content_sections = body.get('content_sections', [])
        target_language = body.get('target_language', 'hi')
        
        translated_sections = []
        for section in content_sections:
            response = translate_client.translate_text(
                Text=section,
                SourceLanguageCode='en',
                TargetLanguageCode=target_language
            )
            
            translated_sections.append({
                'original_text': section,
                'translated_text': response['TranslatedText']
            })
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'translated_sections': translated_sections
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
```

### Step 2: Update SAM Template

Add to `infrastructure/template.yaml`:

```yaml
TranslateDocsFunction:
  Type: AWS::Serverless::Function
  Properties:
    CodeUri: ../lambda/
    Handler: handler_translate_docs.lambda_handler
    Policies:
      - TranslateFullAccess
    Events:
      TranslateDocs:
        Type: Api
        Properties:
          RestApiId: !Ref ApiGateway
          Path: /translate-docs
          Method: POST
          Auth:
            Authorizer: CognitoAuthorizer
```

### Step 3: Deploy

```bash
cd infrastructure
sam build
sam deploy --stack-name codesaathi-platform --region ap-south-1
```

## Temporary Workaround

Until backend is implemented, the extension cannot function. Options:

1. **Wait for backend implementation** (recommended)
2. **Use different endpoint** (not ideal, requires modification)
3. **Mock the API** (testing only)

## Status

- ❌ Backend not implemented
- ✅ Chrome extension ready
- ✅ Frontend API key display working
- ⏳ Need backend implementation

## Estimated Time

- Create Lambda handler: 1-2 hours
- Update SAM template: 30 min
- Deploy and test: 30 min
- **Total**: 2-3 hours
