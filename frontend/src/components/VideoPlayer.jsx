import { useEffect, useRef } from 'react'
import { videoStreamUrl } from '../services/api'

function formatTime(seconds) {
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
}

export default function VideoPlayer({ result, onClose }) {
  const videoRef = useRef(null)

  // Seek to the matched timestamp once the video metadata is loaded
  useEffect(() => {
    const video = videoRef.current
    if (!video) return

    function seekToTimestamp() {
      video.currentTime = result.start_time
      video.play().catch(() => {})
    }

    video.addEventListener('loadedmetadata', seekToTimestamp)
    return () => video.removeEventListener('loadedmetadata', seekToTimestamp)
  }, [result])

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
      <div className="bg-gray-900 rounded-2xl overflow-hidden w-full max-w-4xl shadow-2xl border border-gray-700">
        {/* Header */}
        <div className="flex items-start justify-between p-4 border-b border-gray-800">
          <div>
            <h2 className="text-base font-semibold text-white">{result.video_title}</h2>
            <p className="text-xs text-indigo-400 mt-0.5">
              Starts at {formatTime(result.start_time)}
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-white transition-colors ml-4 flex-shrink-0"
            aria-label="Close"
          >
            <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Video */}
        <video
          ref={videoRef}
          src={videoStreamUrl(result.video_id)}
          controls
          className="w-full bg-black"
          style={{ maxHeight: '70vh' }}
        />

        {/* Matched segment text */}
        <div className="p-4 border-t border-gray-800">
          <p className="text-xs text-gray-400 uppercase tracking-wide mb-1">Matched segment</p>
          <p className="text-sm text-gray-300 leading-relaxed">{result.chunk_text}</p>
        </div>
      </div>
    </div>
  )
}
