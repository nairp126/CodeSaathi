"""
Create demo user accounts in DynamoDB for CodeSaathi platform
This script populates DynamoDB with demo user profiles and context data
"""

import json
import os
import boto3
from datetime import datetime
from botocore.exceptions import ClientError

# DynamoDB table names
USERS_TABLE = os.environ.get('USERS_TABLE', 'codesaathi-users')
CONTEXT_TABLE = os.environ.get('CONTEXT_TABLE', 'codesaathi-context')

def load_demo_users():
    """Load demo users from JSON file"""
    with open('demo_data/user_accounts/demo_users.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['users']

def create_user_profile(dynamodb, user_data):
    """Create user profile in DynamoDB"""
    table = dynamodb.Table(USERS_TABLE)
    
    try:
        item = {
            'user_id': user_data['user_id'],
            'email': user_data['email'],
            'name': user_data['name'],
            'preferred_language': user_data['preferred_language'],
            'skill_level': user_data['skill_level'],
            'created_at': user_data['created_at'],
            'last_active': datetime.utcnow().isoformat() + 'Z',
            'subscription_tier': user_data['role'],
            'preferences': user_data['profile']
        }
        
        table.put_item(Item=item)
        print(f"✓ Created user profile: {user_data['name']} ({user_data['email']})")
        return True
    except ClientError as e:
        print(f"✗ Error creating user profile for {user_data['email']}: {e}")
        return False

def create_user_context(dynamodb, user_data):
    """Create user context entries in DynamoDB"""
    table = dynamodb.Table(CONTEXT_TABLE)
    
    context_data = user_data['context']
    user_id = user_data['user_id']
    
    # Create progress context
    try:
        progress_item = {
            'user_id': user_id,
            'context_type': 'progress',
            'completed_topics': context_data['completed_topics'],
            'weak_areas': context_data['weak_areas'],
            'recent_topics': context_data['recent_topics'],
            'total_queries': context_data['total_queries'],
            'last_updated': datetime.utcnow().isoformat() + 'Z'
        }
        
        table.put_item(Item=progress_item)
        print(f"  ✓ Created progress context for {user_data['name']}")
    except ClientError as e:
        print(f"  ✗ Error creating progress context: {e}")
        return False
    
    # Create errors context
    try:
        errors_item = {
            'user_id': user_id,
            'context_type': 'errors',
            'frequent_errors': context_data['frequent_errors'],
            'last_updated': datetime.utcnow().isoformat() + 'Z'
        }
        
        table.put_item(Item=errors_item)
        print(f"  ✓ Created errors context for {user_data['name']}")
    except ClientError as e:
        print(f"  ✗ Error creating errors context: {e}")
        return False
    
    # Create learning progress context
    if 'learning_progress' in user_data:
        try:
            learning_item = {
                'user_id': user_id,
                'context_type': 'learning_progress',
                'current_module': user_data['learning_progress']['current_module'],
                'modules_completed': user_data['learning_progress']['modules_completed'],
                'total_modules': user_data['learning_progress']['total_modules'],
                'overall_progress': user_data['learning_progress']['overall_progress'],
                'last_assessment_score': user_data['learning_progress'].get('last_assessment_score'),
                'weak_concepts': user_data['learning_progress']['weak_concepts'],
                'last_updated': datetime.utcnow().isoformat() + 'Z'
            }
            
            table.put_item(Item=learning_item)
            print(f"  ✓ Created learning progress for {user_data['name']}")
        except ClientError as e:
            print(f"  ✗ Error creating learning progress: {e}")
            return False
    
    return True

def create_demo_accounts():
    """Create all demo user accounts"""
    print("="*60)
    print("CodeSaathi Demo User Account Creation")
    print("="*60 + "\n")
    
    # Initialize DynamoDB
    dynamodb = boto3.resource('dynamodb')
    
    # Load demo users
    users = load_demo_users()
    print(f"Loaded {len(users)} demo users\n")
    
    success_count = 0
    
    for user in users:
        print(f"\nCreating account for: {user['name']}")
        print(f"  Role: {user['role']}")
        print(f"  Skill Level: {user['skill_level']}")
        print(f"  Language: {user['preferred_language']}")
        
        # Create user profile
        if create_user_profile(dynamodb, user):
            # Create user context
            if create_user_context(dynamodb, user):
                success_count += 1
                print(f"  ✓ Account created successfully")
            else:
                print(f"  ✗ Failed to create context")
        else:
            print(f"  ✗ Failed to create profile")
    
    print(f"\n{'='*60}")
    print(f"Account creation complete: {success_count}/{len(users)} accounts created")
    print(f"{'='*60}")
    
    return success_count == len(users)

def verify_accounts():
    """Verify that accounts were created correctly"""
    dynamodb = boto3.resource('dynamodb')
    users_table = dynamodb.Table(USERS_TABLE)
    context_table = dynamodb.Table(CONTEXT_TABLE)
    
    print(f"\nVerifying accounts in DynamoDB...\n")
    
    try:
        # Scan users table
        response = users_table.scan()
        users = response.get('Items', [])
        
        print(f"Users in {USERS_TABLE}:")
        for user in users:
            print(f"  - {user['name']} ({user['email']}) - {user['subscription_tier']}")
        
        print(f"\nTotal users: {len(users)}")
        
        # Scan context table
        response = context_table.scan()
        contexts = response.get('Items', [])
        
        print(f"\nContext entries in {CONTEXT_TABLE}: {len(contexts)}")
        
        # Group by user
        context_by_user = {}
        for ctx in contexts:
            user_id = ctx['user_id']
            if user_id not in context_by_user:
                context_by_user[user_id] = []
            context_by_user[user_id].append(ctx['context_type'])
        
        print("\nContext types per user:")
        for user_id, types in context_by_user.items():
            print(f"  - {user_id}: {', '.join(types)}")
        
    except ClientError as e:
        print(f"Error verifying accounts: {e}")

def delete_demo_accounts():
    """Delete all demo accounts (cleanup)"""
    print("\nDeleting demo accounts...")
    
    dynamodb = boto3.resource('dynamodb')
    users_table = dynamodb.Table(USERS_TABLE)
    context_table = dynamodb.Table(CONTEXT_TABLE)
    
    users = load_demo_users()
    
    for user in users:
        user_id = user['user_id']
        
        try:
            # Delete user profile
            users_table.delete_item(Key={'user_id': user_id})
            
            # Delete context entries
            context_types = ['progress', 'errors', 'learning_progress']
            for ctx_type in context_types:
                try:
                    context_table.delete_item(
                        Key={
                            'user_id': user_id,
                            'context_type': ctx_type
                        }
                    )
                except ClientError:
                    pass  # Context might not exist
            
            print(f"✓ Deleted account: {user['name']}")
        except ClientError as e:
            print(f"✗ Error deleting {user['name']}: {e}")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--delete':
        delete_demo_accounts()
        print("\n✓ Demo accounts deleted")
    else:
        if create_demo_accounts():
            verify_accounts()
            print("\n✓ All demo accounts created successfully!")
            print("\nTo delete these accounts later, run:")
            print("  python demo_data/user_accounts/create_demo_users.py --delete")
        else:
            print("\n✗ Some accounts failed to create. Please check the errors above.")
            sys.exit(1)
