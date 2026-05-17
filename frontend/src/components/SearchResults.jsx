import VideoCard from './VideoCard'

export default function SearchResults({ results, query, mode, loading, onPlayResult }) {
  if (loading) {
    return (
      <div className="flex justify-center items-center py-20 text-gray-500">
        <svg className="animate-spin h-8 w-8 mr-3 text-indigo-500" viewBox="0 0 24 24" fill="none">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor"
            d="M4 12a8 8 0 018-8v8H4z" />
        </svg>
        Searching…
      </div>
    )
  }

  if (!results) return null

  if (results.length === 0) {
    return (
      <div className="text-center py-20 text-gray-500">
        <p className="text-2xl mb-2">🔍</p>
        <p>No results found for <strong className="text-gray-300">"{query}"</strong></p>
        <p className="text-sm mt-1">Try different keywords or switch to Hybrid mode.</p>
      </div>
    )
  }

  return (
    <div className="w-full max-w-3xl">
      <p className="text-xs text-gray-500 mb-3">
        {results.length} result{results.length !== 1 ? 's' : ''} for{' '}
        <span className="text-gray-300 font-medium">"{query}"</span>{' '}
        <span className="text-gray-600">· {mode}</span>
      </p>
      <div className="flex flex-col gap-3">
        {results.map((r, i) => (
          <VideoCard key={`${r.video_id}-${r.start_time}-${i}`} result={r} onPlay={onPlayResult} />
        ))}
      </div>
    </div>
  )
}
