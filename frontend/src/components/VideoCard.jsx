import { thumbnailUrl } from '../services/api'

function formatTime(seconds) {
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
}

function ScoreBadge({ score }) {
  const pct = Math.round(score * 100)
  const color =
    pct >= 80 ? 'bg-emerald-500' : pct >= 60 ? 'bg-yellow-500' : 'bg-gray-600'
  return (
    <span className={`text-xs font-bold px-2 py-0.5 rounded-full text-white ${color}`}>
      {pct}%
    </span>
  )
}

export default function VideoCard({ result, onPlay }) {
  const { video_id, video_title, chunk_text, start_time, end_time, score } = result

  return (
    <div
      onClick={() => onPlay(result)}
      className="group flex gap-4 bg-gray-900 hover:bg-gray-800 rounded-xl p-4
                 border border-gray-800 hover:border-indigo-500 cursor-pointer
                 transition-all duration-150"
    >
      {/* Thumbnail */}
      <div className="flex-shrink-0 w-28 h-16 rounded-lg overflow-hidden bg-gray-800 relative">
        <img
          src={thumbnailUrl(video_id)}
          alt={video_title}
          className="w-full h-full object-cover"
          onError={(e) => {
            e.target.style.display = 'none'
          }}
        />
        {/* Timestamp badge */}
        <span className="absolute bottom-1 right-1 bg-black/70 text-white text-xs
                         px-1 rounded font-mono">
          {formatTime(start_time)}
        </span>
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1">
          <h3 className="text-sm font-semibold text-white truncate group-hover:text-indigo-300 transition-colors">
            {video_title}
          </h3>
          <ScoreBadge score={score} />
        </div>
        <p className="text-xs text-gray-400 line-clamp-2 leading-relaxed">
          {chunk_text}
        </p>
        <p className="text-xs text-gray-600 mt-1">
          {formatTime(start_time)} – {formatTime(end_time)}
        </p>
      </div>
    </div>
  )
}
