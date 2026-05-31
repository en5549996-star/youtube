# 🚀 Complete Deployment Guide

This guide covers deploying the YouTube Shorts Generator with a professional architecture:
- **Frontend**: Vercel (React + Tailwind CSS)
- **Backend**: Modal.com or Hugging Face Spaces (Python + AI)

---

## 📋 Table of Contents

1. [Backend Deployment (Modal.com)](#backend-deployment-modalcom)
2. [Backend Deployment (Hugging Face Spaces - Alternative)](#backend-deployment-hugging-face-spaces)
3. [Frontend Deployment (Vercel)](#frontend-deployment-vercel)
4. [Cloud Storage Setup](#cloud-storage-setup)
5. [Testing](#testing)
6. [Troubleshooting](#troubleshooting)

---

## 🔧 Backend Deployment (Modal.com)

### Recommended: Modal.com (Best for GPU serverless)

#### Step 1: Install Modal CLI

```bash
pip install modal
```

#### Step 2: Authenticate

```bash
modal token new
```

This opens your browser to authenticate with Modal.

#### Step 3: Deploy

```bash
cd backend
modal deploy modal_app.py
```

Expected output:
```
✓ Created objects
✓ App deployed! 🎉

View your app at: https://modal.com/apps/yourname/youtube-shorts-generator

Web endpoint: https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

#### Step 4: Copy Your Endpoint URL

Copy the endpoint URL that looks like:
```
https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

You'll need this for the frontend!

#### Step 5: Set Up Cloud Storage (REQUIRED)

The backend needs cloud storage to host the generated videos. Choose one:

**Option A: AWS S3** (Recommended)

1. Create an S3 bucket in AWS Console
2. Enable public read access for the bucket
3. Create an IAM user with S3 write permissions
4. Add credentials to Modal:

```bash
modal secret create shorts-secrets \
  AWS_ACCESS_KEY_ID=your_access_key_id \
  AWS_SECRET_ACCESS_KEY=your_secret_access_key \
  BUCKET_NAME=your-bucket-name \
  AWS_REGION=us-east-1
```

5. Update `modal_app.py` - uncomment the S3 upload code in `upload_to_storage()`

**Option B: Cloudflare R2** (Free tier, S3-compatible)

```bash
modal secret create shorts-secrets \
  R2_ACCESS_KEY_ID=your_access_key_id \
  R2_SECRET_ACCESS_KEY=your_secret_access_key \
  R2_ENDPOINT=https://your-account-id.r2.cloudflarestorage.com \
  BUCKET_NAME=your-bucket-name
```

**Option C: Google Cloud Storage**

```bash
modal secret create shorts-secrets \
  GCS_BUCKET_NAME=your-bucket-name
```

Upload your service account JSON key separately.

#### Step 6: Test Your Backend

```bash
curl -X POST https://your-endpoint.modal.run \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

---

## 🤗 Backend Deployment (Hugging Face Spaces)

### Alternative: Hugging Face Spaces

If you prefer Hugging Face Spaces over Modal:

#### Step 1: Create a New Space

1. Go to https://huggingface.co/new-space
2. Choose:
   - **Space name**: youtube-shorts-generator
   - **License**: Apache 2.0
   - **Space SDK**: Docker
   - **Space hardware**: GPU (T4 or better)

#### Step 2: Clone Your Space

```bash
git clone https://huggingface.co/spaces/YOUR_USERNAME/youtube-shorts-generator
cd youtube-shorts-generator
```

#### Step 3: Copy Backend Files

```bash
cp backend/huggingface_app.py app.py
cp backend/Dockerfile Dockerfile
cp backend/requirements.txt requirements.txt
```

#### Step 4: Add FastAPI to Requirements

Edit `requirements.txt` and add:
```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
```

#### Step 5: Push to Hugging Face

```bash
git add .
git commit -m "Initial commit"
git push
```

#### Step 6: Get Your API Endpoint

Your API will be available at:
```
https://YOUR_USERNAME-youtube-shorts-generator.hf.space
```

Add `/process-video` for the actual endpoint:
```
https://YOUR_USERNAME-youtube-shorts-generator.hf.space/process-video
```

---

## 🌐 Frontend Deployment (Vercel)

### Step 1: Create Environment File

Create `.env` in the project root:

```bash
# For Modal.com backend
VITE_API_ENDPOINT=https://yourname--youtube-shorts-generator-web-process-video.modal.run

# OR for Hugging Face Spaces backend
# VITE_API_ENDPOINT=https://yourname-youtube-shorts-generator.hf.space/process-video
```

### Step 2: Install Vercel CLI (Optional)

```bash
npm install -g vercel
```

### Step 3: Deploy to Vercel

**Option A: Using Vercel CLI**

```bash
vercel
```

Follow the prompts:
- Link to existing project? **No**
- What's your project's name? **youtube-shorts-generator**
- In which directory is your code located? **./**
- Want to override the settings? **No**

Then deploy to production:
```bash
vercel --prod
```

**Option B: Using Vercel Website**

1. Go to https://vercel.com
2. Click "Add New Project"
3. Import your GitHub repository
4. Configure:
   - **Framework Preset**: Vite
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
5. Add Environment Variable:
   - **Name**: `VITE_API_ENDPOINT`
   - **Value**: Your Modal/HF endpoint URL
6. Click "Deploy"

### Step 4: Configure Environment Variables in Vercel

In Vercel dashboard:
1. Go to your project
2. Settings → Environment Variables
3. Add:
   - **Name**: `VITE_API_ENDPOINT`
   - **Value**: `https://your-backend-endpoint.modal.run`
   - **Environment**: Production, Preview, Development

### Step 5: Redeploy

After adding environment variables, trigger a redeploy:
```bash
vercel --prod
```

Your site will be live at: `https://your-project.vercel.app`

---

## ☁️ Cloud Storage Setup

### AWS S3 Configuration

1. **Create S3 Bucket**:
   ```bash
   aws s3 mb s3://your-shorts-bucket
   ```

2. **Enable Public Access**:
   - Go to S3 Console → Your Bucket → Permissions
   - Uncheck "Block all public access"
   - Add bucket policy:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Sid": "PublicReadGetObject",
         "Effect": "Allow",
         "Principal": "*",
         "Action": "s3:GetObject",
         "Resource": "arn:aws:s3:::your-shorts-bucket/*"
       }
     ]
   }
   ```

3. **Enable CORS**:
   ```json
   [
     {
       "AllowedHeaders": ["*"],
       "AllowedMethods": ["GET"],
       "AllowedOrigins": ["*"],
       "ExposeHeaders": []
     }
   ]
   ```

4. **Update Backend Code**:
   
   In `modal_app.py` or `huggingface_app.py`, update `upload_to_storage()`:

   ```python
   def upload_to_storage(file_path: Path, filename: str) -> str:
       import boto3
       
       s3 = boto3.client(
           's3',
           aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
           aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
           region_name=os.environ.get('AWS_REGION', 'us-east-1')
       )
       
       bucket = os.environ.get('BUCKET_NAME')
       
       # Upload file
       s3.upload_file(
           str(file_path),
           bucket,
           filename,
           ExtraArgs={'ContentType': 'video/mp4'}
       )
       
       # Return public URL
       url = f'https://{bucket}.s3.amazonaws.com/{filename}'
       return url
   ```

### Cloudflare R2 Configuration

Similar to S3 but with R2 endpoints:

```python
def upload_to_storage(file_path: Path, filename: str) -> str:
    import boto3
    
    s3 = boto3.client(
        's3',
        endpoint_url=os.environ.get('R2_ENDPOINT'),
        aws_access_key_id=os.environ.get('R2_ACCESS_KEY_ID'),
        aws_secret_access_key=os.environ.get('R2_SECRET_ACCESS_KEY'),
    )
    
    bucket = os.environ.get('BUCKET_NAME')
    s3.upload_file(str(file_path), bucket, filename)
    
    # R2 public URL
    url = f'https://pub-{your_account_id}.r2.dev/{filename}'
    return url
```

---

## 🧪 Testing

### Test Backend Locally (Modal)

```bash
modal run backend/modal_app.py --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Test Backend API

```bash
curl -X POST https://your-backend-endpoint.modal.run \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

Expected response:
```json
{
  "success": true,
  "videos": [
    {
      "url": "https://your-bucket.s3.amazonaws.com/short_1.mp4",
      "title": "Short 1 - Never Gonna Give You Up",
      "duration": 45
    },
    ...
  ],
  "message": "Successfully generated 3 shorts"
}
```

### Test Frontend Locally

```bash
npm run dev
```

Open http://localhost:5173

---

## 🐛 Troubleshooting

### Backend Issues

**"GPU not available"**
- Modal: Change GPU type in `@app.function(gpu="A10G")`
- HF Spaces: Upgrade to GPU hardware in space settings

**"Video download failed"**
- Check YouTube URL is valid and public
- Some videos are geo-restricted or age-restricted

**"Timeout"**
- Increase timeout: `@app.function(timeout=1800)`
- Limit input video length
- Use smaller Whisper model

**"Out of memory"**
- Use Whisper `tiny` or `base` model instead of `large`
- Reduce video resolution in yt-dlp options
- Request more memory: `@app.function(memory=8192)`

### Frontend Issues

**"Failed to fetch"**
- Check CORS is enabled on backend
- Verify `VITE_API_ENDPOINT` is set correctly
- Check backend is running

**Environment variables not working**
- Rebuild the project after adding `.env`
- In Vercel, redeploy after adding environment variables

**Videos not playing**
- Verify cloud storage URLs are public
- Check CORS headers on S3/R2 bucket
- Test video URL directly in browser

### Cloud Storage Issues

**"Access Denied"**
- Check S3 bucket policy allows public read
- Verify IAM credentials have write permissions

**"CORS error when playing video"**
- Add CORS configuration to S3 bucket
- Allow origin: `*` or your Vercel domain

---

## 💰 Cost Estimates

### Modal.com
- **GPU (T4)**: ~$0.40/hour (only when running)
- **Typical video**: 3-5 minutes = ~$0.03-0.05
- **Free tier**: $30/month credit

### Hugging Face Spaces
- **GPU (T4)**: $0.60/hour (continuous)
- **Pause when idle**: Enable in settings
- **Free tier**: Community GPU (limited)

### Vercel
- **Hobby**: Free for personal projects
- **Pro**: $20/month for teams

### AWS S3
- **Storage**: $0.023/GB/month
- **Bandwidth**: $0.09/GB
- **Typical**: <$5/month for moderate use

### Cloudflare R2
- **Storage**: $0.015/GB/month
- **Bandwidth**: FREE (no egress fees!)
- **Free tier**: 10GB storage

---

## 📚 Additional Resources

- [Modal.com Documentation](https://modal.com/docs)
- [Hugging Face Spaces Documentation](https://huggingface.co/docs/hub/spaces)
- [Vercel Documentation](https://vercel.com/docs)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [MoviePy Documentation](https://zulko.github.io/moviepy/)

---

## 🎉 You're Done!

Your YouTube Shorts Generator is now deployed with a professional architecture:
- ✅ Serverless backend with GPU
- ✅ Fast, responsive frontend
- ✅ Cloud storage for videos
- ✅ Auto-scaling infrastructure

Share your deployment URL and start generating viral shorts! 🚀
