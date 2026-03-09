# CodeSaathi Demo Data

This directory contains demo data for the CodeSaathi platform, including code samples, error messages, and Hinglish queries for demonstration purposes.

## Directory Structure

```
demo_data/
├── code_samples/           # Sample code snippets
│   ├── python_samples.json
│   ├── javascript_samples.json
│   └── java_samples.json
├── error_messages/         # Sample error messages for debugging demos
│   ├── python_errors.json
│   └── javascript_errors.json
├── hinglish_queries/       # Sample Hinglish queries
│   └── sample_queries.json
├── user_accounts/          # Demo user account data
│   └── demo_users.json
├── demo_script/            # Demo script for judges
│   └── presentation_guide.md
├── upload_to_s3.py         # Script to upload data to S3
└── README.md               # This file
```

## Contents

### Code Samples

Sample code snippets in multiple programming languages for demonstration:

- **Python**: 6 samples covering functions, list comprehension, dictionaries, classes, error handling, and recursion
- **JavaScript**: 6 samples covering arrow functions, array methods, async/await, destructuring, classes, and promises
- **Java**: 5 samples covering basics, collections, OOP, exception handling, and interfaces

Each sample includes:
- Unique ID
- Title and description
- Programming language
- Difficulty level (beginner/intermediate)
- Code snippet
- Topic and tags

### Error Messages

Sample error messages with code for debugging demonstrations:

- **Python**: 8 common errors (NameError, TypeError, IndexError, KeyError, IndentationError, AttributeError, ZeroDivisionError, ValueError)
- **JavaScript**: 7 common errors (ReferenceError, TypeError, SyntaxError, RangeError)

Each error includes:
- Error type and message
- Code causing the error
- Line number
- Difficulty level
- Description

### Hinglish Queries

Sample code-switched queries demonstrating natural language understanding:

- 12 queries mixing Hindi and English
- Cover various programming tasks (arrays, loops, strings, recursion, API calls, OOP, file I/O, algorithms)
- Include expected intent extraction (task, language, difficulty, concepts)

## Usage

### Upload to S3

To upload demo data to S3 for quick access during demos:

```bash
# Set the S3 bucket name (optional, defaults to 'codesaathi-demo-data')
export DEMO_DATA_BUCKET=your-bucket-name

# Run the upload script
python demo_data/upload_to_s3.py
```

The script will:
1. Create the S3 bucket if it doesn't exist
2. Upload all demo data files
3. Verify the uploads
4. Display a summary

### Access from Application

Demo data can be accessed via S3 URLs:

```python
import boto3
import json

s3_client = boto3.client('s3')

# Get Python samples
response = s3_client.get_object(
    Bucket='codesaathi-demo-data',
    Key='samples/python/python_samples.json'
)
samples = json.loads(response['Body'].read())
```

### Local Testing

For local testing without S3:

```python
import json

# Load Python samples
with open('demo_data/code_samples/python_samples.json', 'r') as f:
    samples = json.load(f)

# Access specific sample
first_sample = samples['samples'][0]
print(first_sample['code'])
```

## Demo Scenarios

### Scenario 1: Code Explanation
- Use sample: `py_001` (Hello World function)
- Language: Hindi
- Demonstrates: Basic code explanation in native language

### Scenario 2: Debugging Assistant
- Use error: `py_err_002` (TypeError in string concatenation)
- Language: Hindi
- Demonstrates: Error explanation and solution in native language

### Scenario 3: Hinglish Query
- Use query: `hq_001` (Remove duplicates from array)
- Demonstrates: Natural language understanding and code generation

### Scenario 4: Complex Code Explanation
- Use sample: `js_003` (Async/Await API call)
- Language: Hindi
- Demonstrates: Complex concept explanation with technical terms

### Scenario 5: Multi-turn Debugging
- Use error: `js_err_005` (Infinite recursion)
- Demonstrates: Interactive debugging with follow-up questions

## Requirements Validation

This demo data validates the following requirements:

- **Requirement 13.2**: Storage of code samples in S3
- **Requirement 13.7**: Quick access to demo data
- **Requirement 1.1**: Multilingual code explanation
- **Requirement 2.1**: Interactive debugging in native language
- **Requirement 3.1**: Hinglish query parsing

## Notes

- All JSON files use UTF-8 encoding to support Hindi text
- Code samples are production-ready and can be executed
- Error messages are realistic and commonly encountered by beginners
- Hinglish queries represent natural code-switching patterns of Indian developers
