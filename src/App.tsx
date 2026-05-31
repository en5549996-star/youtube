import { useState } from 'react';

interface VideoResult {
  url: string;
  title: string;
  duration: number;
}

interface APIResponse {
  success: boolean;
  videos: VideoResult[];
  message?: string;
}

function App() {
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [videos, setVideos] = useState<VideoResult[]>([]);
  const [error, setError] = useState('');
  const [progress, setProgress] = useState('');

  // Replace this with your actual Modal.com endpoint URL after deployment
  const API_ENDPOINT = import.meta.env.VITE_API_ENDPOINT || 'https://your-modal-app.modal.run/process-video';

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!youtubeUrl.trim()) {
      setError('Please enter a YouTube URL');
      return;
    }

    // Validate YouTube URL
    const youtubeRegex = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.be)\/.+$/;
    if (!youtubeRegex.test(youtubeUrl)) {
      setError('Please enter a valid YouTube URL');
      return;
    }

    setLoading(true);
    setError('');
    setVideos([]);
    setProgress('Initializing...');

    try {
      const response = await fetch(API_ENDPOINT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ youtube_url: youtubeUrl }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data: APIResponse = await response.json();

      if (data.success && data.videos) {
        setVideos(data.videos);
        setProgress('Complete! 🎉');
      } else {
        throw new Error(data.message || 'Failed to process video');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred while processing the video');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
      {/* Header */}
      <header className="bg-black/30 backdrop-blur-sm border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <h1 className="text-3xl md:text-4xl font-bold text-white flex items-center gap-3">
            <span className="text-4xl">🎬</span>
            YouTube Shorts Generator
          </h1>
          <p className="text-blue-200 mt-2">AI-powered video splitting with Hormozi-style captions</p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-12 sm:px-6 lg:px-8">
        {/* Input Form */}
        <div className="bg-white/10 backdrop-blur-md rounded-2xl p-8 shadow-2xl border border-white/20 mb-12">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label htmlFor="youtube-url" className="block text-lg font-medium text-white mb-3">
                Enter YouTube URL
              </label>
              <input
                id="youtube-url"
                type="text"
                value={youtubeUrl}
                onChange={(e) => setYoutubeUrl(e.target.value)}
                placeholder="https://www.youtube.com/watch?v=..."
                className="w-full px-6 py-4 bg-white/95 border-2 border-transparent rounded-xl text-gray-900 placeholder-gray-500 text-lg focus:outline-none focus:ring-4 focus:ring-purple-500 focus:border-purple-500 transition-all"
                disabled={loading}
              />
            </div>

            {error && (
              <div className="bg-red-500/20 border border-red-500/50 text-red-100 px-6 py-4 rounded-xl flex items-start gap-3">
                <span className="text-2xl">⚠️</span>
                <span className="flex-1">{error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 disabled:from-gray-600 disabled:to-gray-700 text-white font-bold py-5 px-8 rounded-xl text-lg shadow-xl hover:shadow-2xl transform hover:scale-[1.02] transition-all disabled:cursor-not-allowed disabled:transform-none flex items-center justify-center gap-3"
            >
              {loading ? (
                <>
                  <div className="animate-spin h-6 w-6 border-3 border-white border-t-transparent rounded-full" />
                  Processing...
                </>
              ) : (
                <>
                  <span className="text-2xl">✨</span>
                  Generate 3 Shorts with Captions
                </>
              )}
            </button>
          </form>
        </div>

        {/* Loading Animation */}
        {loading && (
          <div className="bg-white/10 backdrop-blur-md rounded-2xl p-12 shadow-2xl border border-white/20 mb-12">
            <div className="text-center space-y-6">
              <div className="flex justify-center">
                <div className="relative">
                  <div className="animate-spin h-24 w-24 border-8 border-purple-400 border-t-transparent rounded-full" />
                  <div className="absolute inset-0 flex items-center justify-center">
                    <span className="text-4xl">🎥</span>
                  </div>
                </div>
              </div>
              
              <div className="space-y-3">
                <h3 className="text-2xl font-bold text-white">Processing Your Video</h3>
                <p className="text-blue-200 text-lg">{progress}</p>
              </div>

              <div className="max-w-md mx-auto space-y-3 text-left">
                <div className="flex items-start gap-3 text-white/80">
                  <span className="text-xl">📥</span>
                  <span>Downloading video from YouTube...</span>
                </div>
                <div className="flex items-start gap-3 text-white/80">
                  <span className="text-xl">🎙️</span>
                  <span>Transcribing audio with Whisper AI...</span>
                </div>
                <div className="flex items-start gap-3 text-white/80">
                  <span className="text-xl">✂️</span>
                  <span>Splitting into 3 viral shorts...</span>
                </div>
                <div className="flex items-start gap-3 text-white/80">
                  <span className="text-xl">💬</span>
                  <span>Burning Hormozi-style captions...</span>
                </div>
              </div>

              <p className="text-sm text-blue-300 mt-6">This may take 2-5 minutes depending on video length</p>
            </div>
          </div>
        )}

        {/* Results */}
        {videos.length > 0 && (
          <div className="space-y-8">
            <div className="text-center">
              <h2 className="text-3xl font-bold text-white mb-2">Your Shorts are Ready! 🎉</h2>
              <p className="text-blue-200">Download and share these viral-ready clips</p>
            </div>

            <div className="grid md:grid-cols-3 gap-6">
              {videos.map((video, index) => (
                <div
                  key={index}
                  className="bg-white/10 backdrop-blur-md rounded-2xl overflow-hidden shadow-2xl border border-white/20 hover:scale-[1.02] transition-transform"
                >
                  <div className="bg-gradient-to-r from-purple-600 to-blue-600 px-6 py-4">
                    <h3 className="text-xl font-bold text-white flex items-center gap-2">
                      <span className="text-2xl">🎬</span>
                      Short #{index + 1}
                    </h3>
                    <p className="text-blue-100 text-sm mt-1">
                      {video.duration ? `${video.duration}s` : 'Duration varies'}
                    </p>
                  </div>

                  <div className="p-6 space-y-4">
                    <video
                      controls
                      className="w-full rounded-lg bg-black"
                      poster="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='400' height='300'%3E%3Crect fill='%23000' width='400' height='300'/%3E%3Ctext fill='%23fff' font-size='24' x='50%25' y='50%25' text-anchor='middle' dominant-baseline='middle'%3ELoading...%3C/text%3E%3C/svg%3E"
                    >
                      <source src={video.url} type="video/mp4" />
                      Your browser does not support the video tag.
                    </video>

                    <a
                      href={video.url}
                      download={`short-${index + 1}.mp4`}
                      className="block w-full bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700 text-white font-bold py-3 px-6 rounded-lg text-center transition-all flex items-center justify-center gap-2"
                    >
                      <span className="text-xl">⬇️</span>
                      Download Short #{index + 1}
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Instructions */}
        {!loading && videos.length === 0 && (
          <div className="bg-white/10 backdrop-blur-md rounded-2xl p-8 shadow-2xl border border-white/20">
            <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-3">
              <span className="text-3xl">📖</span>
              How It Works
            </h2>
            
            <div className="grid md:grid-cols-2 gap-6">
              <div className="space-y-4">
                <div className="flex items-start gap-4">
                  <div className="bg-purple-600 text-white w-10 h-10 rounded-full flex items-center justify-center font-bold flex-shrink-0">
                    1
                  </div>
                  <div>
                    <h3 className="text-white font-semibold text-lg">Paste YouTube URL</h3>
                    <p className="text-blue-200 text-sm">Enter any YouTube video link</p>
                  </div>
                </div>

                <div className="flex items-start gap-4">
                  <div className="bg-purple-600 text-white w-10 h-10 rounded-full flex items-center justify-center font-bold flex-shrink-0">
                    2
                  </div>
                  <div>
                    <h3 className="text-white font-semibold text-lg">AI Processing</h3>
                    <p className="text-blue-200 text-sm">Our backend downloads, transcribes & splits the video</p>
                  </div>
                </div>

                <div className="flex items-start gap-4">
                  <div className="bg-purple-600 text-white w-10 h-10 rounded-full flex items-center justify-center font-bold flex-shrink-0">
                    3
                  </div>
                  <div>
                    <h3 className="text-white font-semibold text-lg">Get Your Shorts</h3>
                    <p className="text-blue-200 text-sm">Download 3 ready-to-post clips with captions</p>
                  </div>
                </div>
              </div>

              <div className="bg-black/30 rounded-xl p-6 border border-white/10">
                <h3 className="text-white font-bold mb-4 flex items-center gap-2">
                  <span className="text-xl">✨</span>
                  Features
                </h3>
                <ul className="space-y-2 text-blue-200 text-sm">
                  <li className="flex items-start gap-2">
                    <span>✅</span>
                    <span>Automatic video download from YouTube</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span>✅</span>
                    <span>AI-powered transcription with OpenAI Whisper</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span>✅</span>
                    <span>Alex Hormozi-style UPPERCASE captions</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span>✅</span>
                    <span>Automatic emoji insertion for engagement</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span>✅</span>
                    <span>Splits into 3 viral-ready shorts</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span>✅</span>
                    <span>Professional caption styling & positioning</span>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-black/30 backdrop-blur-sm border-t border-white/10 mt-20">
        <div className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
          <p className="text-center text-blue-200">
            Powered by Modal.com (Backend) • Vercel (Frontend) • OpenAI Whisper • MoviePy
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
