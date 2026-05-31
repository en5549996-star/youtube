# YouTube Shorts Generator - Backend

This is the Python backend for processing YouTube videos into viral shorts with AI-powered captions.

## Architecture

- **Platform**: Modal.com (Serverless GPU computing)
- **Features**:
  - YouTube video download (yt-dlp)
  - AI transcription (OpenAI Whisper)
  - Video editing (MoviePy)
  - Hormozi-style caption burning
  - Cloud storage integration

## Deployment to Modal.com

### 1. Install Modal CLI

```bash
pip install modal
```

### 2. Authenticate with Modal

```bash
modal token new
```

This will open your browser to authenticate.

### 3. Deploy the Application

```bash
modal deploy backend/modal_app.py
```

This will:
- Build the Docker image with all dependencies
- Deploy your function to Modal's infrastructure
- Output your web endpoint URL

Example output:
```
✓ Created web function web_process_video
View your function at: https://modal.com/apps/...
Web endpoint: https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

### 4. Get Your Endpoint URL

After deployment, Modal will provide you with a web endpoint URL like:
```
https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

Copy this URL!

### 5. Configure Frontend

Create a `.env` file in the frontend root directory:

```bash
VITE_API_ENDPOINT=https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

## Cloud Storage Setup (Required for Production)

The current implementation uses placeholder URLs. For production, you need to set up cloud storage:

### Option 1: AWS S3

1. Create an S3 bucket with public read access
2. Get AWS credentials (Access Key ID + Secret Access Key)
3. Add secrets to Modal:

```bash
modal secret create shorts-secrets \
  AWS_ACCESS_KEY_ID=your_access_key \
  AWS_SECRET_ACCESS_KEY=your_secret_key \
  BUCKET_NAME=your-bucket-name
```

4. Uncomment the S3 upload code in `upload_to_storage()` function

### Option 2: Cloudflare R2

Similar to S3 but cheaper/free tier:

```bash
modal secret create shorts-secrets \
  R2_ACCESS_KEY_ID=your_access_key \
  R2_SECRET_ACCESS_KEY=your_secret_key \
  R2_ENDPOINT=your_endpoint \
  BUCKET_NAME=your-bucket-name
```

### Option 3: Google Cloud Storage

```bash
modal secret create shorts-secrets \
  GCS_BUCKET_NAME=your-bucket-name
```

Then upload your service account JSON key file separately.

## Testing Locally

Test the function locally (requires Modal CLI):

```bash
modal run backend/modal_app.py --url "https://www.youtube.com/watch?v=your-video-id"
```

## Testing the API Endpoint

Once deployed, test with curl:

```bash
curl -X POST https://your-endpoint.modal.run \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

Expected response:
```json
{
  "success": true,
  "videos": [
    {
      "url": "https://storage.../short_1.mp4",
      "title": "Short 1 - Video Title",
      "duration": 45
    },
    ...
  ],
  "message": "Successfully generated 3 shorts"
}
```

## Cost Optimization

Modal.com pricing:
- **GPU (T4)**: ~$0.40/hour
- **Storage**: Free for first 50GB
- **Bandwidth**: Free for first 100GB

Tips to reduce costs:
1. Use smaller Whisper model (`tiny` or `base` instead of `large`)
2. Limit video length (e.g., max 10 minutes)
3. Use CPU instead of GPU for smaller videos
4. Set reasonable timeouts

## Monitoring

View logs and metrics:
```bash
modal app logs youtube-shorts-generator
```

Or visit the Modal dashboard: https://modal.com/apps

## Alternative: Hugging Face Spaces

If you prefer Hugging Face Spaces:

1. Create a new Space with Docker template
2. Copy the backend code
3. Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y ffmpeg git
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

4. Use FastAPI or Flask to create HTTP endpoints
5. Deploy to Hugging Face Spaces with GPU

However, Modal.com is recommended for this use case due to:
- Better GPU availability
- Simpler deployment
- Auto-scaling
- Built-in serverless functions

## Troubleshooting

### Error: "GPU not available"
- Modal automatically provisions GPUs, but they may be temporarily unavailable
- Try changing GPU type: `gpu="A10G"` or `gpu="any"`

### Error: "Video download failed"
- Check if the YouTube URL is valid
- Some videos may be geo-restricted or private

### Error: "Timeout"
- Increase timeout in `@app.function(timeout=...)`
- For very long videos, consider pre-processing or chunking

### Error: "Out of memory"
- Use smaller Whisper model
- Reduce video resolution in yt-dlp options
- Request more memory: `memory=8192`

## Support

- Modal.com Docs: https://modal.com/docs
- Modal.com Discord: https://discord.gg/modal
- Whisper Docs: https://github.com/openai/whisper
- MoviePy Docs: https://zulko.github.io/moviepy/
