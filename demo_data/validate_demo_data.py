"""
Validate demo data for CodeSaathi platform
This script checks that all demo data files are present and valid
"""

import json
import os
from pathlib import Path

def validate_json_file(file_path, expected_keys=None):
    """Validate that a JSON file exists and is valid"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if expected_keys:
            for key in expected_keys:
                if key not in data:
                    return False, f"Missing key: {key}"
        
        return True, "Valid"
    except FileNotFoundError:
        return False, "File not found"
    except json.JSONDecodeError as e:
        return False, f"Invalid JSON: {e}"
    except Exception as e:
        return False, f"Error: {e}"

def validate_code_samples():
    """Validate code sample files"""
    print("\n" + "="*60)
    print("Validating Code Samples")
    print("="*60)
    
    samples = [
        ('code_samples/python_samples.json', ['samples']),
        ('code_samples/javascript_samples.json', ['samples']),
        ('code_samples/java_samples.json', ['samples'])
    ]
    
    all_valid = True
    total_samples = 0
    
    for file_path, keys in samples:
        full_path = os.path.join('demo_data', file_path)
        valid, message = validate_json_file(full_path, keys)
        
        if valid:
            with open(full_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                count = len(data['samples'])
                total_samples += count
                print(f"✓ {file_path}: {count} samples")
        else:
            print(f"✗ {file_path}: {message}")
            all_valid = False
    
    print(f"\nTotal code samples: {total_samples}")
    return all_valid

def validate_error_messages():
    """Validate error message files"""
    print("\n" + "="*60)
    print("Validating Error Messages")
    print("="*60)
    
    errors = [
        ('error_messages/python_errors.json', ['errors']),
        ('error_messages/javascript_errors.json', ['errors'])
    ]
    
    all_valid = True
    total_errors = 0
    
    for file_path, keys in errors:
        full_path = os.path.join('demo_data', file_path)
        valid, message = validate_json_file(full_path, keys)
        
        if valid:
            with open(full_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                count = len(data['errors'])
                total_errors += count
                print(f"✓ {file_path}: {count} errors")
        else:
            print(f"✗ {file_path}: {message}")
            all_valid = False
    
    print(f"\nTotal error scenarios: {total_errors}")
    return all_valid

def validate_hinglish_queries():
    """Validate Hinglish query files"""
    print("\n" + "="*60)
    print("Validating Hinglish Queries")
    print("="*60)
    
    file_path = 'demo_data/hinglish_queries/sample_queries.json'
    valid, message = validate_json_file(file_path, ['queries'])
    
    if valid:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            count = len(data['queries'])
            print(f"✓ sample_queries.json: {count} queries")
            
            # Validate query structure
            for query in data['queries']:
                required_fields = ['id', 'query', 'language_mix', 'expected_intent']
                missing = [f for f in required_fields if f not in query]
                if missing:
                    print(f"  ✗ Query {query.get('id', 'unknown')} missing: {missing}")
                    return False
        
        print(f"\nTotal Hinglish queries: {count}")
        return True
    else:
        print(f"✗ sample_queries.json: {message}")
        return False

def validate_user_accounts():
    """Validate user account files"""
    print("\n" + "="*60)
    print("Validating User Accounts")
    print("="*60)
    
    file_path = 'demo_data/user_accounts/demo_users.json'
    valid, message = validate_json_file(file_path, ['users', 'metadata'])
    
    if valid:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            users = data['users']
            print(f"✓ demo_users.json: {len(users)} users")
            
            # Validate user structure
            for user in users:
                required_fields = ['user_id', 'email', 'name', 'role', 'preferred_language', 
                                 'skill_level', 'context', 'learning_progress']
                missing = [f for f in required_fields if f not in user]
                if missing:
                    print(f"  ✗ User {user.get('name', 'unknown')} missing: {missing}")
                    return False
            
            # Count by role
            roles = {}
            for user in users:
                role = user['role']
                roles[role] = roles.get(role, 0) + 1
            
            print(f"\nUsers by role:")
            for role, count in roles.items():
                print(f"  - {role}: {count}")
        
        return True
    else:
        print(f"✗ demo_users.json: {message}")
        return False

def validate_scripts():
    """Validate Python scripts"""
    print("\n" + "="*60)
    print("Validating Scripts")
    print("="*60)
    
    scripts = [
        'demo_data/upload_to_s3.py',
        'demo_data/user_accounts/create_demo_users.py',
        'demo_data/validate_demo_data.py'
    ]
    
    all_valid = True
    
    for script in scripts:
        if os.path.exists(script):
            # Check if file is not empty
            size = os.path.getsize(script)
            if size > 0:
                print(f"✓ {script} ({size} bytes)")
            else:
                print(f"✗ {script}: Empty file")
                all_valid = False
        else:
            print(f"✗ {script}: Not found")
            all_valid = False
    
    return all_valid

def validate_documentation():
    """Validate documentation files"""
    print("\n" + "="*60)
    print("Validating Documentation")
    print("="*60)
    
    docs = [
        'demo_data/README.md',
        'demo_data/DEMO_DATA_SUMMARY.md',
        'demo_data/user_accounts/README.md',
        'demo_data/demo_script/presentation_guide.md',
        'demo_data/demo_script/quick_reference.md',
        'demo_data/demo_script/technical_faq.md'
    ]
    
    all_valid = True
    
    for doc in docs:
        if os.path.exists(doc):
            size = os.path.getsize(doc)
            if size > 0:
                print(f"✓ {doc} ({size} bytes)")
            else:
                print(f"✗ {doc}: Empty file")
                all_valid = False
        else:
            print(f"✗ {doc}: Not found")
            all_valid = False
    
    return all_valid

def validate_demo_scenarios():
    """Validate that demo scenarios have required data"""
    print("\n" + "="*60)
    print("Validating Demo Scenarios")
    print("="*60)
    
    scenarios = [
        {
            'name': 'Code Explanation',
            'user': 'demo_user_001',
            'sample': 'py_004',
            'language': 'hi'
        },
        {
            'name': 'Debugging',
            'user': 'demo_user_001',
            'error': 'py_err_002',
            'language': 'hi'
        },
        {
            'name': 'Hinglish Query',
            'query': 'hq_001'
        }
    ]
    
    all_valid = True
    
    # Load data files
    with open('demo_data/user_accounts/demo_users.json', 'r') as f:
        users_data = json.load(f)
        users = {u['user_id']: u for u in users_data['users']}
    
    with open('demo_data/code_samples/python_samples.json', 'r') as f:
        python_samples = json.load(f)
        samples = {s['id']: s for s in python_samples['samples']}
    
    with open('demo_data/error_messages/python_errors.json', 'r') as f:
        python_errors = json.load(f)
        errors = {e['id']: e for e in python_errors['errors']}
    
    with open('demo_data/hinglish_queries/sample_queries.json', 'r') as f:
        hinglish_data = json.load(f)
        queries = {q['id']: q for q in hinglish_data['queries']}
    
    # Validate scenarios
    for scenario in scenarios:
        print(f"\nScenario: {scenario['name']}")
        
        if 'user' in scenario:
            if scenario['user'] in users:
                user = users[scenario['user']]
                print(f"  ✓ User: {user['name']} ({user['role']}, {user['skill_level']})")
            else:
                print(f"  ✗ User not found: {scenario['user']}")
                all_valid = False
        
        if 'sample' in scenario:
            if scenario['sample'] in samples:
                sample = samples[scenario['sample']]
                print(f"  ✓ Sample: {sample['title']}")
            else:
                print(f"  ✗ Sample not found: {scenario['sample']}")
                all_valid = False
        
        if 'error' in scenario:
            if scenario['error'] in errors:
                error = errors[scenario['error']]
                print(f"  ✓ Error: {error['error_type']}")
            else:
                print(f"  ✗ Error not found: {scenario['error']}")
                all_valid = False
        
        if 'query' in scenario:
            if scenario['query'] in queries:
                query = queries[scenario['query']]
                print(f"  ✓ Query: {query['query']}")
            else:
                print(f"  ✗ Query not found: {scenario['query']}")
                all_valid = False
    
    return all_valid

def main():
    """Run all validations"""
    print("="*60)
    print("CodeSaathi Demo Data Validation")
    print("="*60)
    
    results = {
        'Code Samples': validate_code_samples(),
        'Error Messages': validate_error_messages(),
        'Hinglish Queries': validate_hinglish_queries(),
        'User Accounts': validate_user_accounts(),
        'Scripts': validate_scripts(),
        'Documentation': validate_documentation(),
        'Demo Scenarios': validate_demo_scenarios()
    }
    
    # Summary
    print("\n" + "="*60)
    print("Validation Summary")
    print("="*60)
    
    all_passed = True
    for category, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {category}")
        if not passed:
            all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("✓ All validations passed! Demo data is ready.")
        print("="*60)
        return 0
    else:
        print("✗ Some validations failed. Please fix the issues above.")
        print("="*60)
        return 1

if __name__ == '__main__':
    import sys
    sys.exit(main())
