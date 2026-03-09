"""
Lambda handler for documentation translation (Chrome Extension)
Translates technical documentation while preserving code blocks
"""

import json
import os
import time
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
import boto3
from aws_xray_sdk.core import xray_recorder
from aws_xray_sdk.core import patch_all

# Patch AWS SDK for X-Ray tracing
patch_all()

# Initialize AWS clients
translate_client = boto3.client('translate')
s3_client = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

# Environment variables
TRANSLATIONS_BUCKET = os.environ.get('TRANSLATIONS_BUCKET')
QUERIES_TABLE = os.environ.get('QUERIES_TABLE')

# Language code mapping
LANGUAGE_MAP = {
    'hi': 'hi',  # Hindi
    'ta': 'ta',  # Tamil
    'te': 'te',  # Telugu
    'bn': 'bn',  # Bengali
    'mr': 'mr',  # Marathi
    'gu': 'gu',  # Gujarati
    'kn': 'kn',  # Kannada
    'ml': 'ml',  # Malayalam
    'pa': 'pa',  # Punjabi
}


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler for documentation translation
    
    Expected input:
    {
        "url": "https://developer.mozilla.org/...",
        "content_sections": ["text1", "text2", ...],
        "target_language": "hi",
        "user_id": "user-uuid"
    }
    """
    start_time = time.time()
    
    try:
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        
        url = body.get('url', '')
        content_sections = body.get('content_sections', [])
        target_language = body.get('target_language', 'hi')
        user_id = body.get('user_id', 'anonymous')
        
        # Validate input
        if not url:
            return error_response(400, 'URL is required')
        
        if not content_sections or not isinstance(content_sections, list):
            return error_response(400, 'content_sections must be a non-empty array')
        
        if len(content_sections) > 100:
            return error_response(400, 'Maximum 100 sections allowed per request')
        
        # Validate language
        if target_language not in LANGUAGE_MAP:
            return error_response(400, f'Unsupported language: {target_language}')
        
        # Check cache first
        cache_key = generate_cache_key(url, target_language)
        cached_translation = get_cached_translation(cache_key)
        
        if cached_translation:
            print(f"Cache hit for {cache_key}")
            return success_response(cached_translation, from_cache=True)
        
        # Translate sections
        translated_sections = translate_sections(
            content_sections,
            target_language,
            user_id
        )
        
        # Prepare response
        result = {
            'url': url,
            'target_language': target_language,
            'translated_sections': translated_sections,
            'total_sections': len(translated_sections),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Cache the translation
        cache_translation(cache_key, result)
        
        # Log query
        log_translation_query(user_id, url, target_language, len(content_sections))
        
        # Record metrics
        duration = time.time() - start_time
        print(f"Translation completed in {duration:.2f}s")
        
        return success_response(result, from_cache=False)
        
    except json.JSONDecodeError as e:
        print(f"JSON decode error: {str(e)}")
        return error_response(400, 'Invalid JSON in request body')
    
    except Exception as e:
        print(f"Error in translate_docs handler: {str(e)}")
        import traceback
        traceback.print_exc()
        return error_response(500, f'Translation failed: {str(e)}')


def translate_sections(
    sections: List[str],
    target_language: str,
    user_id: str
) -> List[Dict[str, Any]]:
    """
    Translate multiple text sections while preserving code blocks
    """
    translated_sections = []
    
    for i, section in enumerate(sections):
        try:
            # Skip empty sections
            if not section or not section.strip():
                translated_sections.append({
                    'original_text': section,
                    'translated_text': section,
                    'is_code': False,
                    'skipped': True
                })
                continue
            
            # Check if section is code
            if is_code_block(section):
                translated_sections.append({
                    'original_text': section,
                    'translated_text': section,  # Don't translate code
                    'is_code': True,
                    'skipped': False
                })
                continue
            
            # Translate text
            translated_text = translate_text(section, target_language)
            
            translated_sections.append({
                'original_text': section,
                'translated_text': translated_text,
                'is_code': False,
                'skipped': False
            })
            
        except Exception as e:
            print(f"Error translating section {i}: {str(e)}")
            # Return original text on error
            translated_sections.append({
                'original_text': section,
                'translated_text': section,
                'is_code': False,
                'error': str(e)
            })
    
    return translated_sections


def translate_text(text: str, target_language: str) -> str:
    """
    Translate text using AWS Translate
    """
    try:
        # Limit text length (AWS Translate has 10KB limit per request)
        if len(text.encode('utf-8')) > 10000:
            # Split into chunks if too large
            return translate_long_text(text, target_language)
        
        response = translate_client.translate_text(
            Text=text,
            SourceLanguageCode='en',
            TargetLanguageCode=LANGUAGE_MAP[target_language]
        )
        
        return response['TranslatedText']
        
    except Exception as e:
        print(f"AWS Translate error: {str(e)}")
        raise


def translate_long_text(text: str, target_language: str) -> str:
    """
    Translate text longer than 10KB by splitting into sentences
    """
    # Split by sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    translated_sentences = []
    
    current_chunk = ""
    
    for sentence in sentences:
        # If adding this sentence exceeds limit, translate current chunk
        if len((current_chunk + sentence).encode('utf-8')) > 9000:
            if current_chunk:
                translated = translate_text(current_chunk, target_language)
                translated_sentences.append(translated)
                current_chunk = sentence
            else:
                # Single sentence too long, truncate
                truncated = sentence[:9000]
                translated = translate_text(truncated, target_language)
                translated_sentences.append(translated)
        else:
            current_chunk += (" " if current_chunk else "") + sentence
    
    # Translate remaining chunk
    if current_chunk:
        translated = translate_text(current_chunk, target_language)
        translated_sentences.append(translated)
    
    return " ".join(translated_sentences)


def is_code_block(text: str) -> bool:
    """
    Detect if text is a code block
    """
    # Code indicators
    code_patterns = [
        r'function\s+\w+\s*\(',  # JavaScript function
        r'def\s+\w+\s*\(',  # Python function
        r'class\s+\w+',  # Class definition
        r'import\s+\w+',  # Import statement
        r'const\s+\w+\s*=',  # Const declaration
        r'let\s+\w+\s*=',  # Let declaration
        r'var\s+\w+\s*=',  # Var declaration
        r'<\w+[^>]*>',  # HTML tags
        r'\{[\s\S]*\}',  # JSON-like
        r'^\s*[#/]\s*',  # Comments
        r'^\s*\w+\s*:\s*\w+',  # Key-value pairs
        r'^\s*\d+\.',  # Numbered lists (might be code)
    ]
    
    for pattern in code_patterns:
        if re.search(pattern, text):
            return True
    
    # Check for high density of special characters
    special_chars = sum(1 for c in text if c in '{}[]()<>;:=+-*/%&|^~')
    if len(text) > 0 and special_chars / len(text) > 0.2:
        return True
    
    return False


def generate_cache_key(url: str, target_language: str) -> str:
    """
    Generate cache key for translation
    """
    import hashlib
    url_hash = hashlib.md5(url.encode()).hexdigest()
    return f"docs/{target_language}/{url_hash}.json"


def get_cached_translation(cache_key: str) -> Optional[Dict[str, Any]]:
    """
    Get cached translation from S3
    """
    try:
        response = s3_client.get_object(
            Bucket=TRANSLATIONS_BUCKET,
            Key=cache_key
        )
        
        data = json.loads(response['Body'].read().decode('utf-8'))
        
        # Check if cache is still valid (30 days)
        cached_time = datetime.fromisoformat(data.get('timestamp', ''))
        age_days = (datetime.utcnow() - cached_time).days
        
        if age_days < 30:
            return data
        else:
            # Cache expired
            return None
            
    except s3_client.exceptions.NoSuchKey:
        return None
    except Exception as e:
        print(f"Error reading cache: {str(e)}")
        return None


def cache_translation(cache_key: str, data: Dict[str, Any]) -> None:
    """
    Cache translation to S3
    """
    try:
        s3_client.put_object(
            Bucket=TRANSLATIONS_BUCKET,
            Key=cache_key,
            Body=json.dumps(data),
            ContentType='application/json',
            # Auto-delete after 30 days
            Expires=datetime.utcnow().replace(day=datetime.utcnow().day + 30)
        )
        print(f"Cached translation: {cache_key}")
    except Exception as e:
        print(f"Error caching translation: {str(e)}")
        # Don't fail the request if caching fails


def log_translation_query(
    user_id: str,
    url: str,
    target_language: str,
    section_count: int
) -> None:
    """
    Log translation query to DynamoDB
    """
    try:
        table = dynamodb.Table(QUERIES_TABLE)
        
        import uuid
        query_id = str(uuid.uuid4())
        
        table.put_item(
            Item={
                'query_id': query_id,
                'user_id': user_id,
                'query_type': 'translate_docs',
                'url': url,
                'target_language': target_language,
                'section_count': section_count,
                'timestamp': datetime.utcnow().isoformat(),
                'ttl': int(time.time()) + (90 * 24 * 60 * 60)  # 90 days
            }
        )
    except Exception as e:
        print(f"Error logging query: {str(e)}")
        # Don't fail the request if logging fails


def success_response(data: Dict[str, Any], from_cache: bool = False) -> Dict[str, Any]:
    """
    Return success response
    """
    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,Authorization',
            'X-Cache-Hit': 'true' if from_cache else 'false'
        },
        'body': json.dumps(data)
    }


def error_response(status_code: int, message: str) -> Dict[str, Any]:
    """
    Return error response
    """
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,Authorization'
        },
        'body': json.dumps({
            'error': message,
            'timestamp': datetime.utcnow().isoformat()
        })
    }
