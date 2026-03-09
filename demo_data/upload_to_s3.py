"""
Upload demo data to S3 for CodeSaathi platform
This script uploads code samples, error messages, and Hinglish queries to S3
"""

import json
import os
import boto3
from botocore.exceptions import ClientError

# S3 bucket name (update with actual bucket name)
BUCKET_NAME = os.environ.get('DEMO_DATA_BUCKET', 'codesaathi-demo-data')

def upload_file_to_s3(file_path, s3_key):
    """Upload a file to S3 bucket"""
    s3_client = boto3.client('s3')
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=s3_key,
            Body=content,
            ContentType='application/json'
        )
        print(f"✓ Uploaded: {s3_key}")
        return True
    except ClientError as e:
        print(f"✗ Error uploading {s3_key}: {e}")
        return False
    except FileNotFoundError:
        print(f"✗ File not found: {file_path}")
        return False

def upload_demo_data():
    """Upload all demo data files to S3"""
    print(f"Uploading demo data to S3 bucket: {BUCKET_NAME}\n")
    
    files_to_upload = [
        # Code samples
        ('code_samples/python_samples.json', 'samples/python/python_samples.json'),
        ('code_samples/javascript_samples.json', 'samples/javascript/javascript_samples.json'),
        ('code_samples/java_samples.json', 'samples/java/java_samples.json'),
        
        # Error messages
        ('error_messages/python_errors.json', 'errors/python/python_errors.json'),
        ('error_messages/javascript_errors.json', 'errors/javascript/javascript_errors.json'),
        
        # Hinglish queries
        ('hinglish_queries/sample_queries.json', 'queries/hinglish/sample_queries.json'),
    ]
    
    success_count = 0
    total_count = len(files_to_upload)
    
    for local_path, s3_key in files_to_upload:
        full_path = os.path.join('demo_data', local_path)
        if upload_file_to_s3(full_path, s3_key):
            success_count += 1
    
    print(f"\n{'='*50}")
    print(f"Upload complete: {success_count}/{total_count} files uploaded successfully")
    print(f"{'='*50}")
    
    return success_count == total_count

def verify_uploads():
    """Verify that files were uploaded correctly"""
    s3_client = boto3.client('s3')
    
    print(f"\nVerifying uploads in bucket: {BUCKET_NAME}\n")
    
    try:
        response = s3_client.list_objects_v2(Bucket=BUCKET_NAME)
        
        if 'Contents' in response:
            print("Files in S3:")
            for obj in response['Contents']:
                size_kb = obj['Size'] / 1024
                print(f"  - {obj['Key']} ({size_kb:.2f} KB)")
            print(f"\nTotal files: {len(response['Contents'])}")
        else:
            print("No files found in bucket")
    except ClientError as e:
        print(f"Error verifying uploads: {e}")

def create_bucket_if_not_exists():
    """Create S3 bucket if it doesn't exist"""
    s3_client = boto3.client('s3')
    
    try:
        s3_client.head_bucket(Bucket=BUCKET_NAME)
        print(f"Bucket {BUCKET_NAME} already exists\n")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '404':
            print(f"Creating bucket: {BUCKET_NAME}")
            try:
                s3_client.create_bucket(Bucket=BUCKET_NAME)
                print(f"✓ Bucket created successfully\n")
            except ClientError as create_error:
                print(f"✗ Error creating bucket: {create_error}")
                return False
        else:
            print(f"✗ Error checking bucket: {e}")
            return False
    
    return True

if __name__ == '__main__':
    print("="*50)
    print("CodeSaathi Demo Data Upload Script")
    print("="*50 + "\n")
    
    # Create bucket if needed
    if not create_bucket_if_not_exists():
        print("Failed to create/verify bucket. Exiting.")
        exit(1)
    
    # Upload demo data
    if upload_demo_data():
        # Verify uploads
        verify_uploads()
        print("\n✓ All demo data uploaded successfully!")
    else:
        print("\n✗ Some files failed to upload. Please check the errors above.")
        exit(1)
