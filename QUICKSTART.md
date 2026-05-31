# ⚡ Quick Start Guide

Get your YouTube Shorts Generator running in **15 minutes**!

## 🎯 What You'll Deploy

- ✅ **Frontend**: Beautiful React UI on Vercel
- ✅ **Backend**: AI-powered Python on Modal.com
- ✅ **Storage**: Videos hosted on AWS S3/Cloudflare R2

---

## 📋 Prerequisites

Before you start, ensure you have:

- [ ] Node.js 18+ installed
- [ ] Python 3.11+ installed
- [ ] Git installed
- [ ] A Modal.com account (free tier: https://modal.com)
- [ ] A Vercel account (free: https://vercel.com)
- [ ] Cloud storage (AWS S3 OR Cloudflare R2 OR Google Cloud)

---

## 🚀 Step-by-Step Setup

### 1️⃣ Clone & Install Frontend

```bash
# Clone the repository
git clone <your-repo-url>
cd youtube-shorts-generator

# Install dependencies
npm install
```

✅ **Checkpoint**: You should see "added X packages" message.

---

### 2️⃣ Deploy Backend to Modal.com

```bash
# Install Modal CLI
pip install modal

# Authenticate (opens browser)
modal token new

# Deploy the backend
cd backend
modal deploy modal_app.py
```

📋 **IMPORTANT**: Copy the endpoint URL from the output!

Example:
```
Web endpoint: https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

✅ **Checkpoint**: You should see "App deployed! 🎉"

---

### 3️⃣ Configure Cloud Storage

Choose **ONE** option:

#### Option A: AWS S3 (Recommended for production)

```bash
# Create secrets in Modal
modal secret create shorts-secrets \
  AWS_ACCESS_KEY_ID=your_access_key_id \
  AWS_SECRET_ACCESS_KEY=your_secret_access_key \
  BUCKET_NAME=your-bucket-name \
  AWS_REGION=us-east-1
```

**S3 Setup Requirements**:
1. Create S3 bucket in AWS Console
2. Enable public read access
3. Add CORS configuration (see DEPLOYMENT.md)

#### Option B: Cloudflare R2 (Recommended for free tier)

```bash
modal secret create shorts-secrets \
  R2_ACCESS_KEY_ID=your_access_key_id \
  R2_SECRET_ACCESS_KEY=your_secret_access_key \
  R2_ENDPOINT=https://your-account-id.r2.cloudflarestorage.com \
  R2_BUCKET_NAME=your-bucket-name \
  R2_PUBLIC_URL=https://pub-xxxxx.r2.dev
```

**R2 Setup**:
1. Go to Cloudflare Dashboard → R2
2. Create bucket
3. Generate API tokens
4. Enable public access

✅ **Checkpoint**: Secrets created successfully.

---

### 4️⃣ Configure Frontend

```bash
# Go back to project root
cd ..

# Create .env file
cat > .env << EOF
VITE_API_ENDPOINT=https://yourname--youtube-shorts-generator-web-process-video.modal.run
EOF
```

**Replace** `yourname--youtube-shorts-generator-web-process-video.modal.run` with **YOUR** actual Modal endpoint!

✅ **Checkpoint**: `.env` file created with your endpoint URL.

---

### 5️⃣ Test Locally

```bash
# Start development server
npm run dev
```

Open http://localhost:5173 in your browser.

**Test it**:
1. Paste a YouTube URL (e.g., `https://www.youtube.com/watch?v=dQw4w9WgXcQ`)
2. Click "Generate 3 Shorts with Captions"
3. Wait 2-5 minutes for processing
4. Download your shorts!

✅ **Checkpoint**: Videos appear in the UI.

---

### 6️⃣ Deploy Frontend to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel
```

Follow the prompts:
- **Set up and deploy?** → Yes
- **Which scope?** → Your account
- **Link to existing project?** → No
- **Project name?** → youtube-shorts-generator
- **Directory?** → ./
- **Modify settings?** → No

Then deploy to production:
```bash
vercel --prod
```

**Add Environment Variable in Vercel**:
1. Go to https://vercel.com/dashboard
2. Select your project
3. Settings → Environment Variables
4. Add:
   - Name: `VITE_API_ENDPOINT`
   - Value: Your Modal endpoint URL
   - Environments: Production, Preview, Development
5. Redeploy: `vercel --prod`

✅ **Checkpoint**: Site live at `https://your-project.vercel.app`

---

## 🎉 You're Done!

Your app is now live! Share the Vercel URL with others.

**Your Live App**:
- Frontend: `https://your-project.vercel.app`
- Backend: `https://yourname--youtube-shorts-generator-web-process-video.modal.run`

---

## 🧪 Testing Your Deployment

### Test 1: Backend Health Check

```bash
curl https://your-modal-endpoint.modal.run
```

Should return: `{"detail":"Not Found"}` or similar (endpoint exists).

### Test 2: Process a Video

```bash
curl -X POST https://your-modal-endpoint.modal.run \
  -H "Content-Type: application/json" \
  -d '{"youtube_url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

Should return JSON with video URLs after 2-5 minutes.

### Test 3: Frontend End-to-End

1. Visit your Vercel URL
2. Paste: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
3. Click "Generate 3 Shorts with Captions"
4. Wait for processing
5. Watch and download videos

---

## 🐛 Troubleshooting Quick Fixes

### "Failed to fetch" error
```bash
# Check your .env file
cat .env

# Should show:
# VITE_API_ENDPOINT=https://your-endpoint.modal.run
```

### "Video download failed"
- Try a different YouTube URL
- Use a public, non-restricted video
- Check video is available in your region

### "No cloud storage configured"
```bash
# Verify secrets are set
modal secret list

# Should show: shorts-secrets
```

### Videos won't play
- Check cloud storage bucket is public
- Verify CORS is configured on bucket
- Test video URL directly in browser

---

## 📊 What Happens Behind the Scenes

```
1. User submits YouTube URL
   ↓
2. Frontend sends POST to Modal.com
   ↓
3. Backend downloads video (yt-dlp)
   ↓
4. AI transcribes audio (Whisper)
   ↓
5. Splits into 3 shorts (MoviePy)
   ↓
6. Burns Hormozi-style captions
   ↓
7. Uploads to S3/R2 (boto3)
   ↓
8. Returns video URLs to frontend
   ↓
9. User watches & downloads videos
```

---

## 💰 Cost Estimates (Free Tier)

- **Modal.com**: $30/month free credit → ~600 videos
- **Vercel**: Unlimited for hobby projects
- **Cloudflare R2**: 10GB free → ~500-1000 shorts
- **Total**: **FREE** for moderate use! 🎉

---

## 📚 Next Steps

1. **Customize captions** → Edit `add_hormozi_captions()` in `backend/modal_app.py`
2. **Adjust video length** → Change split duration
3. **Use different Whisper model** → `tiny`, `base`, `small`, `large`
4. **Add more features** → Custom fonts, colors, effects

---

## 🆘 Need Help?

1. **Full Documentation**: See `DEPLOYMENT.md`
2. **Project Structure**: See `PROJECT_STRUCTURE.md`
3. **Backend Details**: See `backend/README.md`
4. **Create an Issue**: GitHub issues

---

## ✅ Checklist

Before launching:

- [ ] Backend deployed to Modal.com
- [ ] Cloud storage configured (S3/R2/GCS)
- [ ] Secrets created in Modal
- [ ] Frontend .env file created
- [ ] Tested locally
- [ ] Frontend deployed to Vercel
- [ ] Environment variable set in Vercel
- [ ] End-to-end test passed
- [ ] Videos play correctly
- [ ] Download buttons work

---

**Congratulations! 🎊 You've built a professional AI-powered video app!**

Start generating viral shorts → `https://your-project.vercel.app`
