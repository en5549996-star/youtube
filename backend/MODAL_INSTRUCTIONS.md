# 🚀 Modal.com Deployment Instructions

Complete guide for deploying the Python backend to Modal.com.

---

## 📖 What is Modal.com?

Modal is a serverless platform for running Python code in the cloud with:
- ⚡ **Instant deployment** - Push code, get an API
- 🎮 **GPU support** - Access NVIDIA GPUs on-demand
- 📦 **No Docker needed** - Define environment in Python
- 💰 **Pay per second** - No idle costs
- 🔄 **Auto-scaling** - Handle any traffic

Perfect for AI/ML workloads like our YouTube Shorts Generator!

---

## 🎯 Step-by-Step Deployment

### 1. Create Modal Account

1. Go to https://modal.com
2. Sign up with GitHub or Email
3. Free tier includes $30/month credit

### 2. Install Modal CLI

```bash
pip install modal
```

Verify installation:
```bash
modal --version
# Should show: Modal client 0.63.x or higher
```

### 3. Authenticate

```bash
modal token new
```

This will:
1. Open your browser
2. Ask you to log in to Modal
3. Create an API token
4. Save it to `~/.modal.toml`

### 4. Understand the Code

Open `backend/modal_app.py` and review:

**Key Components**:

```python
# App definition
app = modal.App("youtube-shorts-generator")

# Docker image with dependencies
image = modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "git")
    .pip_install("yt-dlp", "openai-whisper", "moviepy", ...)

# GPU-accelerated function
@app.function(
    image=image,
    gpu="T4",           # NVIDIA T4 GPU
    timeout=1800,       # 30 minutes max
    volumes={...},      # Storage
    secrets=[...]       # Environment variables
)
def process_video(youtube_url: str) -> dict:
    # Processing logic here
    ...

# Web endpoint (HTTP API)
@app.function(image=image)
@modal.web_endpoint(method="POST")
def web_process_video(data: dict):
    # HTTP endpoint that calls process_video
    ...
```

### 5. Configure Secrets (Cloud Storage)

Before deploying, set up cloud storage credentials.

**For AWS S3**:
```bash
modal secret create shorts-secrets \
  AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE \
  AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY \
  BUCKET_NAME=my-shorts-bucket \
  AWS_REGION=us-east-1
```

**For Cloudflare R2**:
```bash
modal secret create shorts-secrets \
  R2_ACCESS_KEY_ID=your_r2_key_id \
  R2_SECRET_ACCESS_KEY=your_r2_secret \
  R2_ENDPOINT=https://1234567890abcdef.r2.cloudflarestorage.com \
  R2_BUCKET_NAME=my-r2-bucket \
  R2_PUBLIC_URL=https://pub-xxxxx.r2.dev
```

**For Google Cloud Storage**:
```bash
modal secret create shorts-secrets \
  GCS_BUCKET_NAME=my-gcs-bucket

# Also upload service account key
modal secret create gcs-credentials --from-env GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
```

Verify secrets:
```bash
modal secret list
# Should show: shorts-secrets
```

### 6. Deploy

```bash
cd backend
modal deploy modal_app.py
```

Expected output:
```
✓ Initialized. View app at https://modal.com/apps/yourname/youtube-shorts-generator
✓ Created function process_video
✓ Created web function web_process_video

Deployed app!

Web endpoint: https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

**🎉 Your API is now live!**

### 7. Copy Your Endpoint URL

The endpoint URL will look like:
```
https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

**SAVE THIS URL** - you'll need it for the frontend!

---

## 🧪 Testing Your Deployment

### Test 1: Local Run (Before Deployment)

Test the function locally:
```bash
modal run backend/modal_app.py --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

This runs the function on Modal's infrastructure but from your terminal.

### Test 2: Test Deployed Endpoint

```bash
curl -X POST https://yourname--youtube-shorts-generator-web-process-video.modal.run \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

Wait 2-5 minutes, then you should see:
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

### Test 3: Check Logs

```bash
modal app logs youtube-shorts-generator
```

You'll see real-time processing logs.

---

## 📊 Monitor Your App

### View in Dashboard

1. Go to https://modal.com/apps
2. Find `youtube-shorts-generator`
3. Click to view:
   - Function runs
   - Logs
   - Metrics
   - Costs

### Check Function Logs

```bash
# Stream live logs
modal app logs youtube-shorts-generator --follow

# View recent logs
modal app logs youtube-shorts-generator --lines 100
```

### View Function Details

```bash
modal app list
modal function list youtube-shorts-generator
```

---

## 💰 Cost Optimization

### Current Configuration

```python
@app.function(
    gpu="T4",           # ~$0.40/hour
    timeout=1800,       # 30 minutes max
)
```

**Estimated Cost per Video**:
- Short video (2-5 min): ~$0.02-0.03
- Medium video (5-10 min): ~$0.03-0.05
- Long video (10-20 min): ~$0.05-0.10

### Optimization Tips

**1. Use Smaller Whisper Model**

Change in `modal_app.py`:
```python
# Instead of:
model = whisper.load_model("base")  # ~1-2 min transcription

# Use:
model = whisper.load_model("tiny")  # ~30 sec transcription
# Trade-off: Less accurate transcription
```

**2. Reduce Timeout**

```python
@app.function(
    timeout=600,  # 10 minutes instead of 30
)
```

**3. Use CPU for Short Videos**

```python
@app.function(
    gpu=None,     # No GPU = cheaper
    cpu=4,        # Use 4 CPUs instead
)
# Only for videos <5 minutes
```

**4. Limit Video Length**

Add validation:
```python
if duration > 600:  # 10 minutes
    raise ValueError("Video too long. Max 10 minutes.")
```

---

## 🔄 Updating Your Deployment

### Update Code

1. Edit `backend/modal_app.py`
2. Run `modal deploy backend/modal_app.py`
3. Changes go live immediately

### Update Secrets

```bash
# View existing
modal secret list

# Delete old
modal secret delete shorts-secrets

# Create new
modal secret create shorts-secrets KEY=value
```

### Update Dependencies

Edit `image` definition in `modal_app.py`:
```python
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "git")
    .pip_install(
        "yt-dlp>=2024.1.1",  # Updated version
        # ... other packages
    )
)
```

Then redeploy.

---

## 🐛 Troubleshooting

### Error: "App not found"

**Solution**: Deploy first
```bash
modal deploy backend/modal_app.py
```

### Error: "GPU not available"

**Solution**: Try different GPU
```python
@app.function(gpu="A10G")  # or gpu="any"
```

### Error: "Timeout"

**Solution**: Increase timeout or use shorter video
```python
@app.function(timeout=2400)  # 40 minutes
```

### Error: "Out of memory"

**Solution**: Request more memory
```python
@app.function(memory=8192)  # 8GB RAM
```

### Error: "Secret not found"

**Solution**: Create secrets
```bash
modal secret list  # Check what exists
modal secret create shorts-secrets KEY=value
```

### Error: "Cannot import whisper"

**Solution**: Check image definition includes all packages
```python
.pip_install("openai-whisper", "torch", ...)
```

---

## 📈 Scaling

Modal automatically scales based on demand:

- **1 request** → 1 container
- **100 concurrent requests** → 100 containers
- **0 requests** → 0 containers (no cost!)

No configuration needed - it just works!

---

## 🔐 Security Best Practices

1. **Never commit secrets** - Use `modal secret create`
2. **Use environment variables** - Access via `os.environ`
3. **Rotate credentials** - Periodically update secrets
4. **Limit permissions** - Cloud storage IAM roles
5. **Set timeouts** - Prevent runaway costs

---

## 📚 Advanced Features

### Custom Volumes

Store model weights persistently:
```python
volume = modal.Volume.from_name("whisper-models", create_if_missing=True)

@app.function(volumes={"/models": volume})
def process_video(...):
    model = whisper.load_model("base", download_root="/models")
```

### Scheduled Functions

Run on a schedule:
```python
@app.function(schedule=modal.Cron("0 9 * * *"))  # Daily at 9am
def daily_cleanup():
    # Cleanup old files
    pass
```

### Async Functions

Process multiple videos in parallel:
```python
@app.function()
async def process_multiple_videos(urls: list[str]):
    results = await asyncio.gather(*[
        process_video.remote.aio(url) for url in urls
    ])
    return results
```

---

## 📞 Getting Help

### Modal Resources

- **Documentation**: https://modal.com/docs
- **Discord**: https://discord.gg/modal
- **Examples**: https://github.com/modal-labs/modal-examples
- **Support**: support@modal.com

### Common Questions

**Q: How much does Modal cost?**  
A: $30/month free credit, then ~$0.40/hour for T4 GPU

**Q: Can I use Modal for free?**  
A: Yes! Free tier is great for testing and small projects

**Q: How do I cancel?**  
A: Just stop deploying - you only pay for usage

**Q: Can I see costs before deploying?**  
A: Check Modal dashboard for cost estimates and usage

---

## ✅ Deployment Checklist

- [ ] Modal account created
- [ ] Modal CLI installed
- [ ] Authenticated with `modal token new`
- [ ] Secrets created for cloud storage
- [ ] Code reviewed and customized
- [ ] Deployed with `modal deploy`
- [ ] Endpoint URL copied
- [ ] Tested with sample video
- [ ] Logs checked for errors
- [ ] Ready for production!

---

## 🎉 Next Steps

1. ✅ Backend deployed to Modal
2. ➡️ Configure frontend with endpoint URL
3. ➡️ Deploy frontend to Vercel
4. ➡️ Test end-to-end
5. ➡️ Share with users!

See `DEPLOYMENT.md` for complete workflow.

---

**You're all set! Your AI-powered backend is running on Modal.com! 🚀**
