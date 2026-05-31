#!/bin/bash
# Quick setup script for Modal.com backend

set -e

echo "🚀 YouTube Shorts Generator - Backend Setup"
echo "=========================================="
echo ""

# Check if Modal is installed
if ! command -v modal &> /dev/null; then
    echo "📦 Installing Modal CLI..."
    pip install modal
else
    echo "✅ Modal CLI already installed"
fi

echo ""
echo "🔐 Authenticating with Modal..."
echo "This will open your browser for authentication."
read -p "Press Enter to continue..."

modal token new

echo ""
echo "📝 Configuring Cloud Storage"
echo ""
echo "Choose your cloud storage provider:"
echo "1) AWS S3 (Recommended)"
echo "2) Cloudflare R2 (Free tier)"
echo "3) Google Cloud Storage"
echo "4) Skip for now"
echo ""
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        echo ""
        echo "AWS S3 Configuration"
        echo "-------------------"
        read -p "AWS Access Key ID: " aws_key_id
        read -sp "AWS Secret Access Key: " aws_secret_key
        echo ""
        read -p "S3 Bucket Name: " bucket_name
        read -p "AWS Region (default: us-east-1): " aws_region
        aws_region=${aws_region:-us-east-1}
        
        modal secret create shorts-secrets \
            AWS_ACCESS_KEY_ID="$aws_key_id" \
            AWS_SECRET_ACCESS_KEY="$aws_secret_key" \
            BUCKET_NAME="$bucket_name" \
            AWS_REGION="$aws_region"
        
        echo "✅ AWS S3 configured!"
        ;;
    
    2)
        echo ""
        echo "Cloudflare R2 Configuration"
        echo "--------------------------"
        read -p "R2 Access Key ID: " r2_key_id
        read -sp "R2 Secret Access Key: " r2_secret_key
        echo ""
        read -p "R2 Endpoint URL: " r2_endpoint
        read -p "R2 Bucket Name: " r2_bucket
        read -p "R2 Public URL: " r2_public_url
        
        modal secret create shorts-secrets \
            R2_ACCESS_KEY_ID="$r2_key_id" \
            R2_SECRET_ACCESS_KEY="$r2_secret_key" \
            R2_ENDPOINT="$r2_endpoint" \
            R2_BUCKET_NAME="$r2_bucket" \
            R2_PUBLIC_URL="$r2_public_url"
        
        echo "✅ Cloudflare R2 configured!"
        ;;
    
    3)
        echo ""
        echo "Google Cloud Storage Configuration"
        echo "----------------------------------"
        read -p "GCS Bucket Name: " gcs_bucket
        
        modal secret create shorts-secrets \
            GCS_BUCKET_NAME="$gcs_bucket"
        
        echo "✅ Google Cloud Storage configured!"
        echo "⚠️  Remember to set GOOGLE_APPLICATION_CREDENTIALS"
        ;;
    
    4)
        echo "⚠️  Skipping cloud storage configuration"
        echo "You can configure it later with 'modal secret create'"
        ;;
esac

echo ""
echo "🚀 Deploying to Modal.com..."
cd backend
modal deploy modal_app.py

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📋 Next steps:"
echo "1. Copy your endpoint URL from the output above"
echo "2. Create a .env file in the project root:"
echo "   VITE_API_ENDPOINT=https://your-endpoint.modal.run"
echo "3. Deploy frontend to Vercel"
echo ""
echo "🎉 You're all set!"
