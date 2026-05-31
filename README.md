# 🎬 YouTube Shorts Generator

AI-powered video processing platform that converts YouTube videos into 3 viral-ready shorts with **Alex Hormozi-style captions**.

![Architecture](https://img.shields.io/badge/Architecture-Serverless-blue)
![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-brightgreen)
![Backend](https://img.shields.io/badge/Backend-Python%20%2B%20AI-orange)
![Deployment](https://img.shields.io/badge/Deploy-Vercel%20%2B%20Modal-purple)

## ✨ Features

- 🎥 **Automatic Video Download** - Downloads any YouTube video
- 🎙️ **AI Transcription** - OpenAI Whisper for accurate speech-to-text
- ✂️ **Smart Splitting** - Divides video into 3 optimal shorts
- 💬 **Hormozi-Style Captions** - UPPERCASE text with emojis and bold styling
- 🎨 **Professional UI** - Beautiful React interface with Tailwind CSS
- ⚡ **Serverless Architecture** - Scalable backend on Modal.com
- ☁️ **Cloud Storage** - Automatic upload to S3/R2/GCS

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   Browser   │ ──────▶ │   Vercel     │ ──────▶ │  Modal.com  │
│  (Frontend) │ ◀────── │  (Frontend)  │ ◀────── │  (Backend)  │
└─────────────┘         └──────────────┘         └─────────────┘
                                                         │
                                                         ▼
                                                  ┌─────────────┐
                                                  │ Cloud       │
                                                  │ Storage     │
                                                  │ (S3/R2/GCS) │
                                                  └─────────────┘
```

**Frontend (Vercel)**:
- React + TypeScript + Vite
- Tailwind CSS for styling
- Environment-based API configuration

**Backend (Modal.com)**:
- Python serverless functions
- GPU-accelerated AI processing
- Automatic scaling
- OpenAI Whisper, MoviePy, yt-dlp

**Storage**:
- AWS S3 (Recommended)
- Cloudflare R2 (Free tier)
- Google Cloud Storage

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Modal.com account (free tier available)
- Cloud storage (AWS S3, Cloudflare R2, or GCS)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd youtube-shorts-generator
```

### 2. Install Frontend Dependencies

```bash
npm install
```

### 3. Deploy Backend

```bash
# Install Modal CLI
pip install modal

# Authenticate
modal token new

# Deploy to Modal
cd backend
modal deploy modal_app.py
```

**Save your endpoint URL!** It will look like:
```
https://yourname--youtube-shorts-generator-web-process-video.modal.run
```

### 4. Configure Cloud Storage

Choose one provider and set up credentials:

**AWS S3**:
```bash
modal secret create shorts-secrets \
  AWS_ACCESS_KEY_ID=your_key \
  AWS_SECRET_ACCESS_KEY=your_secret \
  BUCKET_NAME=your-bucket \
  AWS_REGION=us-east-1
```

**Cloudflare R2**:
```bash
modal secret create shorts-secrets \
  R2_ACCESS_KEY_ID=your_key \
  R2_SECRET_ACCESS_KEY=your_secret \
  R2_ENDPOINT=your_endpoint \
  R2_BUCKET_NAME=your-bucket \
  R2_PUBLIC_URL=https://pub-xxxxx.r2.dev
```

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed storage setup.

### 5. Configure Frontend

Create `.env` file:

```bash
VITE_API_ENDPOINT=https://your-modal-endpoint.modal.run
```

### 6. Deploy Frontend to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel --prod
```

Or use the [Vercel Dashboard](https://vercel.com) to import from GitHub.

### 7. Done! 🎉

Your app is now live! Visit your Vercel URL and start generating shorts.

## 🎯 How It Works

1. **User pastes YouTube URL** in the frontend
2. **Frontend sends request** to Modal.com backend API
3. **Backend processes**:
   - Downloads video with `yt-dlp`
   - Transcribes audio with OpenAI Whisper
   - Splits into 3 equal parts
   - Burns Hormozi-style captions using MoviePy
   - Uploads to cloud storage
4. **Frontend receives video URLs** and displays them
5. **User downloads shorts** ready for TikTok/Instagram/YouTube

## 📖 Documentation

- **[DEPLOYMENT.md](./DEPLOYMENT.md)** - Complete deployment guide
- **[backend/README.md](./backend/README.md)** - Backend documentation
- **[.env.example](./.env.example)** - Environment variable template

## 🎨 Alex Hormozi Caption Style

The captions are styled to match Alex Hormozi's viral video format:

- ✅ **UPPERCASE TEXT** for emphasis
- ✅ **Yellow color** with black outline
- ✅ **Large, bold font** (70px)
- ✅ **Bottom-center positioning**
- ✅ **Random emoji insertion** (💰🔥💪🚀) for engagement
- ✅ **Word-level timing** from Whisper timestamps

Example:
```
💰 THIS IS HOW YOU MAKE MONEY
🔥 YOU NEED TO FOCUS ON VALUE
💪 WORK HARDER THAN EVERYONE
```

## 🛠️ Tech Stack

**Frontend**:
- React 18
- TypeScript
- Vite
- Tailwind CSS
- Vercel (hosting)

**Backend**:
- Python 3.11
- Modal.com (serverless)
- OpenAI Whisper (transcription)
- MoviePy (video editing)
- yt-dlp (video download)
- AWS S3 / Cloudflare R2 (storage)

**AI/ML**:
- OpenAI Whisper (base model)
- GPU-accelerated processing (NVIDIA T4)

## 💰 Cost Breakdown

**Modal.com**:
- GPU (T4): ~$0.40/hour
- Typical video: 3-5 minutes = $0.03-0.05 per video
- Free tier: $30/month credit

**Vercel**:
- Hobby: Free
- Pro: $20/month

**AWS S3**:
- Storage: $0.023/GB/month
- Bandwidth: $0.09/GB
- Typical: <$5/month

**Cloudflare R2** (Recommended):
- Storage: $0.015/GB/month
- Bandwidth: **FREE** (no egress fees)
- Free tier: 10GB storage

**Total**: ~$5-10/month for moderate use (dozens of videos)

## 🧪 Development

### Run Frontend Locally

```bash
npm run dev
```

Visit http://localhost:5173

### Run Backend Locally

```bash
modal run backend/modal_app.py --url "https://www.youtube.com/watch?v=..."
```

### Build Frontend

```bash
npm run build
```

## 🐛 Troubleshooting

**Backend Issues**:
- Check Modal logs: `modal app logs youtube-shorts-generator`
- Verify cloud storage credentials
- Test with a short video first (<2 minutes)

**Frontend Issues**:
- Check `VITE_API_ENDPOINT` is correct
- Verify CORS is enabled on backend
- Check browser console for errors

**Video Issues**:
- Some YouTube videos are restricted
- Age-restricted videos may not work
- Try with public, non-copyrighted videos first

See [DEPLOYMENT.md](./DEPLOYMENT.md#troubleshooting) for more solutions.

## 📝 License

MIT License - feel free to use for personal or commercial projects!

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 🌟 Show Your Support

If you find this useful, please ⭐ star the repository!

## 📧 Contact

Questions? Open an issue or reach out!

---

**Built with ❤️ using React, Python, and AI**

Deploy now: 
- Frontend: [![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone)
- Backend: [![Deploy on Modal](https://modal.com/deploy.svg)](https://modal.com)
