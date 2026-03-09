#!/usr/bin/env python3
"""
CodeSaathi Platform - Environment Variables Auto-Populator
Fetches CloudFormation stack outputs and updates .env file
"""

import argparse
import boto3
import os
import sys
from pathlib import Path


class EnvUpdater:
    """Updates .env file with CloudFormation stack outputs"""
    
    def __init__(self, stack_name: str, region: str, env_file: str = '.env'):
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
    
    def get_account_id(self) -> str:
        """Get AWS account ID"""
        try:
            sts = boto3.client('sts')
            return sts.get_caller_identity()['Account']
        except Exception as e:
            print(f"❌ Error getting account ID: {e}")
            sys.exit(1)
    
    def read_env_file(self) -> list:
        """Read existing .env file"""
        if not self.env_file.exists():
            print(f"❌ File '{self.env_file}' not found")
            sys.exit(1)
        
        with open(self.env_file, 'r') as f:
            return f.readlines()
    
    def update_env_line(self, line: str, outputs: dict, account_id: str) -> str:
        """Update a single line in .env file"""
        line = line.rstrip('\n')
        
        # Skip comments and empty lines
        if not line or line.startswith('#'):
            return line + '\n'
        
        # Parse key=value
        if '=' not in line:
            return line + '\n'
        
        key, _ = line.split('=', 1)
        
        # Map environment variables to CloudFormation outputs
        mappings = {
            'AWS_ACCOUNT_ID': account_id,
            'AWS_REGION': self.region,
            'USERS_TABLE': outputs.get('UsersTableName'),
            'CONTEXT_TABLE': outputs.get('ContextTableName'),
            'QUERIES_TABLE': outputs.get('QueriesTableName'),
            'CODE_SAMPLES_BUCKET': outputs.get('CodeSamplesBucketName'),
            'TRANSLATIONS_BUCKET': outputs.get('TranslationsBucketName'),
            'CACHE_ENDPOINT': outputs.get('CacheEndpoint'),
            'USER_POOL_ID': outputs.get('UserPoolId'),
            'USER_POOL_CLIENT_ID': outputs.get('UserPoolClientId'),
            'COGNITO_DOMAIN': f"codesaathi-dev-{account_id}",  # Constructed from pattern
            'API_GATEWAY_URL': outputs.get('ApiGatewayUrl'),
            'BEDROCK_REGION': self.region,
        }
        
        # Update if we have a mapping for this key
        if key in mappings and mappings[key]:
            return f"{key}={mappings[key]}\n"
        
        return line + '\n'
    
    def update_env_file(self):
        """Update .env file with CloudFormation outputs"""
        print(f"🔍 Fetching outputs from stack: {self.stack_name}")
        outputs = self.get_stack_outputs()
        account_id = self.get_account_id()
        
        print(f"✅ Found {len(outputs)} stack outputs")
        print(f"📝 Updating {self.env_file}")
        
        # Read existing file
        lines = self.read_env_file()
        
        # Update lines
        updated_lines = []
        updates_made = []
        
        for line in lines:
            updated_line = self.update_env_line(line, outputs, account_id)
            updated_lines.append(updated_line)
            
            # Track what was updated
            if updated_line != line + '\n' and not line.startswith('#') and '=' in line:
                key = line.split('=', 1)[0]
                updates_made.append(key)
        
        # Write updated file
        with open(self.env_file, 'w') as f:
            f.writelines(updated_lines)
        
        # Report results
        if updates_made:
            print(f"\n✅ Updated {len(updates_made)} variables:")
            for key in updates_made:
                print(f"   • {key}")
        else:
            print("\n⚠️  No variables were updated")
        
        print(f"\n✨ Environment file updated successfully!")
        print(f"📄 File: {self.env_file.absolute()}")
        
        # Show key values
        print("\n📋 Key Configuration:")
        print(f"   Region: {self.region}")
        print(f"   Account: {account_id}")
        if 'ApiGatewayUrl' in outputs:
            print(f"   API URL: {outputs['ApiGatewayUrl']}")
        if 'UserPoolId' in outputs:
            print(f"   User Pool: {outputs['UserPoolId']}")


def main():
    parser = argparse.ArgumentParser(
        description='Update .env file with CloudFormation stack outputs'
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
        default='.env',
        help='Path to .env file (default: .env)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("CodeSaathi - Environment Variables Auto-Populator")
    print("=" * 60)
    
    updater = EnvUpdater(
        stack_name=args.stack_name,
        region=args.region,
        env_file=args.env_file
    )
    
    updater.update_env_file()
    
    print("\n" + "=" * 60)
    print("💡 Tip: Run this script after each deployment to keep .env in sync")
    print("=" * 60)


if __name__ == '__main__':
    main()
