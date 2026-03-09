#!/usr/bin/env python3
"""
CodeSaathi Platform - Frontend Environment Variables Auto-Populator
Fetches CloudFormation stack outputs and updates frontend/.env file
"""

import argparse
import boto3
import os
import sys
from pathlib import Path


class FrontendEnvUpdater:
    """Updates frontend/.env file with CloudFormation stack outputs"""
    
    def __init__(self, stack_name: str, region: str, env_file: str = 'frontend/.env'):
        self.stack_name = stack_name
        self.region = region
        self.env_file = Path(env_file)
        self.cf_client = boto3.client('cloudformation', region_name=region)
        
    def get_stack_outputs(self) -> dict:
        """Fetch CloudFormation stack outputs"""
        try:
            response = self.cf_client.describe_stacks(StackName=self.stack_name)
            stacks = response.get('Stacks', [])
            
            if not stacks:
                print(f"❌ Stack '{self.stack_name}' not found")
                sys.exit(1)
            
            outputs = stacks[0].get('Outputs', [])
            return {output['OutputKey']: output['OutputValue'] for output in outputs}
            
        except Exception as e:
            print(f"❌ Error fetching stack outputs: {e}")
            sys.exit(1)
    
    def create_frontend_env(self, outputs: dict):
        """Create frontend/.env file with values from CloudFormation"""
        
        # Map CloudFormation outputs to frontend environment variables
        api_url = outputs.get('ApiGatewayUrl', '')
        user_pool_id = outputs.get('UserPoolId', '')
        client_id = outputs.get('UserPoolClientId', '')
        
        # Create frontend/.env content
        env_content = f"""# CodeSaathi Frontend - Environment Variables
# Auto-generated from CloudFormation stack: {self.stack_name}
# Region: {self.region}

# API Configuration
VITE_API_GATEWAY_URL={api_url}

# AWS Cognito Configuration
VITE_COGNITO_USER_POOL_ID={user_pool_id}
VITE_COGNITO_CLIENT_ID={client_id}
VITE_AWS_REGION={self.region}

# Optional: CloudFront Distribution (if deployed)
# VITE_CLOUDFRONT_URL=

# Feature Flags
VITE_ENABLE_ANALYTICS=false
VITE_ENABLE_DEBUG=false

# Supported Languages
VITE_SUPPORTED_LANGUAGES=hi,ta,te,bn,mr,gu,en

# Cache Configuration
VITE_CACHE_ENABLED=true
VITE_CACHE_TTL=3600

# UI Configuration
VITE_DEFAULT_LANGUAGE=hi
VITE_THEME=light
"""
        
        # Ensure frontend directory exists
        self.env_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write the file
        with open(self.env_file, 'w') as f:
            f.write(env_content)
        
        print(f"✅ Created {self.env_file}")
        print(f"\n📋 Configuration:")
        print(f"   API URL: {api_url}")
        print(f"   User Pool: {user_pool_id}")
        print(f"   Client ID: {client_id}")
        print(f"   Region: {self.region}")
    
    def update_env_file(self):
        """Update frontend/.env file with CloudFormation outputs"""
        print(f"🔍 Fetching outputs from stack: {self.stack_name}")
        outputs = self.get_stack_outputs()
        
        print(f"✅ Found {len(outputs)} stack outputs")
        print(f"📝 Creating {self.env_file}")
        
        self.create_frontend_env(outputs)
        
        print(f"\n✨ Frontend environment file created successfully!")
        print(f"📄 File: {self.env_file.absolute()}")
        print(f"\n💡 Next steps:")
        print(f"   1. cd frontend")
        print(f"   2. npm install")
        print(f"   3. npm run dev")


def main():
    parser = argparse.ArgumentParser(
        description='Update frontend/.env file with CloudFormation stack outputs'
    )
    parser.add_argument(
        '--stack-name',
        default='codesaathi-platform',
        help='CloudFormation stack name (default: codesaathi-platform)'
    )
    parser.add_argument(
        '--region',
        default='ap-south-1',
        help='AWS region (default: ap-south-1)'
    )
    parser.add_argument(
        '--env-file',
        default='frontend/.env',
        help='Path to frontend .env file (default: frontend/.env)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("CodeSaathi - Frontend Environment Auto-Populator")
    print("=" * 60)
    
    updater = FrontendEnvUpdater(
        stack_name=args.stack_name,
        region=args.region,
        env_file=args.env_file
    )
    
    updater.update_env_file()
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
