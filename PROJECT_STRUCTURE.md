# 📁 Project Structure

Complete overview of the YouTube Shorts Generator project architecture.

```
youtube-shorts-generator/
│
├── 🎨 FRONTEND (React + Vite)
│   ├── src/
│   │   ├── App.tsx              # Main React component with UI
│   │   ├── main.tsx             # React entry point
│   │   ├── index.css            # Global styles
│   │   ├── vite-env.d.ts        # TypeScript environment types
│   │   └── utils/
│   │       └── cn.ts            # Utility functions
│   │
│   ├── public/                  # Static assets
│   ├── index.html               # HTML entry point
│   ├── package.json             # Node dependencies
│   ├── tsconfig.json            # TypeScript config
│   ├── tailwind.config.js       # Tailwind CSS config
│   ├── vite.config.ts           # Vite bundler config
│   ├── vercel.json              # Vercel deployment config
│   ├── .env.example             # Environment template
│   └── .env                     # Environment variables (create this)
│
├── 🐍 BACKEND (Python + Modal.com)
│   ├── backend/
│   │   ├── modal_app.py         # Main Modal.com serverless app
│   │   ├── huggingface_app.py   # Alternative: Hugging Face Spaces
│   │   ├── cloud_storage.py     # Cloud storage implementations
│   │   ├── requirements.txt     # Python dependencies
│   │   ├── Dockerfile           # Docker config for HF Spaces
│   │   ├── README.md            # Backend documentation
│   │   └── .gitignore           # Git ignore rules
│   │
├── 📜 SCRIPTS (Automation)
│   ├── scripts/
│   │   ├── setup-backend.sh     # Quick backend setup
│   │   └── test-backend.sh      # Test backend locally
│   │
└── 📚 DOCUMENTATION
    ├── README.md                # Main project documentation
    ├── DEPLOYMENT.md            # Complete deployment guide
    └── PROJECT_STRUCTURE.md    # This file
```

## 📄 File Descriptions

### Frontend Files

**`src/App.tsx`**
- Main React component
- UI with input form, loading animation, video players
- API integration with backend
- Tailwind CSS styling
- TypeScript for type safety

**`src/main.tsx`**
- React application entry point
- Renders App component into DOM
- Sets up React strict mode

**`src/index.css`**
- Global CSS styles
- Tailwind CSS directives
- Custom animations

**`src/vite-env.d.ts`**
- TypeScript definitions for environment variables
- Defines `VITE_API_ENDPOINT` type

**`index.html`**
- HTML entry point
- Loads React app via script tag
- Meta tags for SEO

**`vercel.json`**
- Vercel deployment configuration
- Build commands and output directory
- Security headers

**`.env`** (create from `.env.example`)
```bash
VITE_API_ENDPOINT=https://your-modal-endpoint.modal.run
```

### Backend Files

**`backend/modal_app.py`** ⭐ **MAIN BACKEND**
- Modal.com serverless application
- GPU-accelerated video processing
- Functions:
  - `process_video()` - Main processing logic
  - `web_process_video()` - HTTP endpoint
  - `add_hormozi_captions()` - Caption styling
  - `upload_to_storage()` - Cloud upload
- Uses: Whisper, MoviePy, yt-dlp

**`backend/huggingface_app.py`** (Alternative)
- FastAPI application for Hugging Face Spaces
- Same processing logic as Modal
- Serves files via static directory
- CORS enabled for frontend

**`backend/cloud_storage.py`**
- Reusable cloud storage functions
- Supports S3, R2, and GCS
- Auto-detection based on env vars

**`backend/requirements.txt`**
```
modal>=0.63.0
yt-dlp>=2023.12.30
openai-whisper>=20231117
moviepy>=1.0.3
torch>=2.0.0
boto3>=1.34.0
google-cloud-storage>=2.10.0
```

**`backend/Dockerfile`**
- Docker configuration for Hugging Face Spaces
- Installs ffmpeg, Python dependencies
- Runs FastAPI with uvicorn

### Scripts

**`scripts/setup-backend.sh`**
- Interactive setup wizard
- Installs Modal CLI
- Authenticates user
- Configures cloud storage
- Deploys to Modal

**`scripts/test-backend.sh`**
- Tests backend locally
- Uses sample YouTube URL
- Runs Modal function in dev mode

### Documentation

**`README.md`**
- Project overview
- Quick start guide
- Feature list
- Architecture diagram
- Tech stack

**`DEPLOYMENT.md`** ⭐ **COMPLETE GUIDE**
- Step-by-step deployment instructions
- Modal.com setup
- Hugging Face Spaces setup
- Vercel deployment
- Cloud storage configuration
- Troubleshooting

**`PROJECT_STRUCTURE.md`**
- This file
- Project organization
- File descriptions

## 🔄 Data Flow

1. **User Input** → Frontend (React)
   ```
   User enters YouTube URL → Submit button
   ```

2. **API Request** → Backend (Modal.com)
   ```
   POST https://your-endpoint.modal.run
   Body: { "youtube_url": "..." }
   ```

3. **Video Processing** → Python Backend
   ```
   Download → Transcribe → Split → Caption → Upload
   ```

4. **Cloud Storage** → S3/R2/GCS
   ```
   short_1.mp4 → https://bucket.s3.amazonaws.com/short_1.mp4
   short_2.mp4 → https://bucket.s3.amazonaws.com/short_2.mp4
   short_3.mp4 → https://bucket.s3.amazonaws.com/short_3.mp4
   ```

5. **API Response** → Frontend
   ```json
   {
     "success": true,
     "videos": [
       { "url": "...", "title": "...", "duration": 45 },
       { "url": "...", "title": "...", "duration": 50 },
       { "url": "...", "title": "...", "duration": 48 }
     ]
   }
   ```

6. **Display Results** → User Interface
   ```
   3 video players with download buttons
   ```

## 🌐 Deployment Targets

### Frontend → Vercel
- **Input**: `src/` directory + `index.html`
- **Build**: `npm run build` (creates `dist/`)
- **Output**: Static site at `https://your-app.vercel.app`

### Backend → Modal.com
- **Input**: `backend/modal_app.py`
- **Deploy**: `modal deploy backend/modal_app.py`
- **Output**: Serverless API at `https://*.modal.run`

### Alternative Backend → Hugging Face Spaces
- **Input**: `backend/huggingface_app.py` + `Dockerfile`
- **Deploy**: Git push to HF Spaces repository
- **Output**: API at `https://*.hf.space`

### Cloud Storage → S3/R2/GCS
- **Input**: Generated MP4 files
- **Upload**: Automated by backend
- **Output**: Public URLs for video playback

## 🔧 Configuration Files

### Environment Variables

**Frontend** (`.env`):
```bash
VITE_API_ENDPOINT=https://your-backend.modal.run
```

**Backend** (Modal secrets):
```bash
# AWS S3
AWS_ACCESS_KEY_ID=xxx
AWS_SECRET_ACCESS_KEY=xxx
BUCKET_NAME=xxx
AWS_REGION=us-east-1

# OR Cloudflare R2
R2_ACCESS_KEY_ID=xxx
R2_SECRET_ACCESS_KEY=xxx
R2_ENDPOINT=xxx
R2_BUCKET_NAME=xxx
R2_PUBLIC_URL=xxx

# OR Google Cloud Storage
GCS_BUCKET_NAME=xxx
GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
```

### Package Configuration

**`package.json`** (Frontend):
```json
{
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "typescript": "^5.0.0",
    "vite": "^5.0.0",
    "tailwindcss": "^3.4.0"
  }
}
```

**`requirements.txt`** (Backend):
```txt
modal>=0.63.0
yt-dlp>=2023.12.30
openai-whisper>=20231117
moviepy>=1.0.3
torch>=2.0.0
boto3>=1.34.0
```

## 🎯 Key Components

### Frontend Components

**Main UI** (`App.tsx`):
- Input form with YouTube URL validation
- Submit button with loading state
- Loading animation with progress steps
- Results grid with 3 video players
- Download buttons for each video
- Error handling and display

**Styling**:
- Tailwind CSS utility classes
- Gradient backgrounds
- Glassmorphism effects
- Responsive design (mobile-first)
- Smooth animations and transitions

### Backend Components

**Video Processing Pipeline**:
1. **Download** (`yt-dlp`)
   - Best quality MP4
   - Max 1080p resolution
   - Extract metadata

2. **Transcription** (`openai-whisper`)
   - Load `base` model
   - Word-level timestamps
   - High accuracy

3. **Splitting** (`moviepy`)
   - Divide into 3 equal parts
   - Max 60 seconds per short
   - Preserve audio sync

4. **Captioning** (`moviepy`)
   - UPPERCASE text
   - Yellow color, black outline
   - 70px font size
   - Bottom-center position
   - Random emoji insertion

5. **Export** (`moviepy`)
   - H.264 codec
   - AAC audio
   - 24 fps
   - Medium preset

6. **Upload** (`boto3` / `google-cloud-storage`)
   - Auto-detect provider
   - Set public permissions
   - Return public URL

## 🔐 Security Considerations

- ✅ All secrets stored in Modal/Vercel (not in code)
- ✅ HTTPS enforced on all endpoints
- ✅ CORS properly configured
- ✅ Input validation on URLs
- ✅ Timeout limits on processing
- ✅ Public read-only on storage buckets
- ✅ No API keys exposed in frontend

## 📊 Performance

**Frontend**:
- Lazy loading for videos
- Optimized bundle size with Vite
- CDN delivery via Vercel Edge Network

**Backend**:
- GPU acceleration for AI (Whisper)
- Parallel video processing possible
- Auto-scaling with Modal
- Timeout: 30 minutes per video

**Storage**:
- CloudFront/CDN for fast delivery
- Optimized MP4 encoding
- ~5-20MB per short video

## 🚀 Next Steps

After understanding the structure:

1. **Deploy Backend** → Follow `DEPLOYMENT.md`
2. **Configure Storage** → Set up S3/R2/GCS
3. **Deploy Frontend** → Push to Vercel
4. **Test End-to-End** → Process a sample video
5. **Customize** → Adjust captions, styles, etc.

## 📚 Further Reading

- [Modal.com Docs](https://modal.com/docs)
- [Whisper Documentation](https://github.com/openai/whisper)
- [MoviePy Guide](https://zulko.github.io/moviepy/)
- [Vercel Documentation](https://vercel.com/docs)
- [Tailwind CSS](https://tailwindcss.com/docs)

---

**Happy coding! 🎉**
