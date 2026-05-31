"""
Cloud storage implementations for video uploads
Supports AWS S3, Cloudflare R2, and Google Cloud Storage
"""

import os
from pathlib import Path
from typing import Optional


def upload_to_s3(file_path: Path, filename: str) -> str:
    """
    Upload file to AWS S3 bucket
    
    Required environment variables:
    - AWS_ACCESS_KEY_ID
    - AWS_SECRET_ACCESS_KEY
    - BUCKET_NAME
    - AWS_REGION (optional, defaults to us-east-1)
    """
    import boto3
    
    s3 = boto3.client(
        's3',
        aws_access_key_id=os.environ['AWS_ACCESS_KEY_ID'],
        aws_secret_access_key=os.environ['AWS_SECRET_ACCESS_KEY'],
        region_name=os.environ.get('AWS_REGION', 'us-east-1')
    )
    
    bucket = os.environ['BUCKET_NAME']
    
    # Upload with public-read ACL
    s3.upload_file(
        str(file_path),
        bucket,
        filename,
        ExtraArgs={
            'ContentType': 'video/mp4',
            'ACL': 'public-read'
        }
    )
    
    # Return public URL
    region = os.environ.get('AWS_REGION', 'us-east-1')
    if region == 'us-east-1':
        url = f'https://{bucket}.s3.amazonaws.com/{filename}'
    else:
        url = f'https://{bucket}.s3-{region}.amazonaws.com/{filename}'
    
    print(f"✅ Uploaded to S3: {url}")
    return url


def upload_to_r2(file_path: Path, filename: str) -> str:
    """
    Upload file to Cloudflare R2 bucket (S3-compatible)
    
    Required environment variables:
    - R2_ACCESS_KEY_ID
    - R2_SECRET_ACCESS_KEY
    - R2_ENDPOINT
    - R2_BUCKET_NAME
    - R2_PUBLIC_URL (e.g., https://pub-xxxxx.r2.dev)
    """
    import boto3
    
    s3 = boto3.client(
        's3',
        endpoint_url=os.environ['R2_ENDPOINT'],
        aws_access_key_id=os.environ['R2_ACCESS_KEY_ID'],
        aws_secret_access_key=os.environ['R2_SECRET_ACCESS_KEY'],
    )
    
    bucket = os.environ['R2_BUCKET_NAME']
    
    # Upload file
    s3.upload_file(
        str(file_path),
        bucket,
        filename,
        ExtraArgs={'ContentType': 'video/mp4'}
    )
    
    # Return public URL
    public_url = os.environ['R2_PUBLIC_URL']
    url = f"{public_url}/{filename}"
    
    print(f"✅ Uploaded to R2: {url}")
    return url


def upload_to_gcs(file_path: Path, filename: str) -> str:
    """
    Upload file to Google Cloud Storage
    
    Required environment variables:
    - GCS_BUCKET_NAME
    - GOOGLE_APPLICATION_CREDENTIALS (path to service account JSON)
    """
    from google.cloud import storage
    
    client = storage.Client()
    bucket = client.bucket(os.environ['GCS_BUCKET_NAME'])
    blob = bucket.blob(filename)
    
    # Upload file
    blob.upload_from_filename(str(file_path), content_type='video/mp4')
    
    # Make public
    blob.make_public()
    
    # Return public URL
    url = blob.public_url
    
    print(f"✅ Uploaded to GCS: {url}")
    return url


def upload_to_storage(file_path: Path, filename: str) -> str:
    """
    Upload file to configured cloud storage provider
    
    Automatically detects provider based on environment variables:
    - If AWS_ACCESS_KEY_ID is set: Use S3
    - If R2_ACCESS_KEY_ID is set: Use Cloudflare R2
    - If GCS_BUCKET_NAME is set: Use Google Cloud Storage
    """
    
    if os.getenv('AWS_ACCESS_KEY_ID') and os.getenv('BUCKET_NAME'):
        return upload_to_s3(file_path, filename)
    
    elif os.getenv('R2_ACCESS_KEY_ID') and os.getenv('R2_BUCKET_NAME'):
        return upload_to_r2(file_path, filename)
    
    elif os.getenv('GCS_BUCKET_NAME'):
        return upload_to_gcs(file_path, filename)
    
    else:
        raise ValueError(
            "No cloud storage configured! Set one of: "
            "AWS_ACCESS_KEY_ID, R2_ACCESS_KEY_ID, or GCS_BUCKET_NAME"
        )


# For testing
if __name__ == "__main__":
    import tempfile
    
    # Create a test file
    test_file = Path(tempfile.mktemp(suffix='.mp4'))
    test_file.write_text("test content")
    
    try:
        url = upload_to_storage(test_file, "test_video.mp4")
        print(f"Test successful! URL: {url}")
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        test_file.unlink()
