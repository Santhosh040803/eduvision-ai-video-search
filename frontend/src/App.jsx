import { useState } from 'react'
import SearchBar from './components/SearchBar'
import SearchResults from './components/SearchResults'
import VideoPlayer from './components/VideoPlayer'
import { search } from './services/api'

export default function App() {
  const [results, setResults] = useState(null)
  const [query, setQuery] = useState('')
  const [mode, setMode] = useState('semantic')
  const [searchLoading, setSearchLoading] = useState(false)
  const [searchError, setSearchError] = useState(null)

  const [activeVideo, setActiveVideo] = useState(null)

  async function handleSearch(q, m) {
    setQuery(q)
    setMode(m)
    setSearchLoading(true)
    setSearchError(null)
    try {
      const data = await search(q, m)
      setResults(data.results)
    } catch {
      setSearchError('Search failed. Is the backend running?')
      setResults(null)
    } finally {
      setSearchLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col items-center px-4 py-12">
      {/* Header */}
      <header className="mb-10 text-center">
        <h1 className="text-4xl font-bold tracking-tight text-white mb-2">
          🎬 AI Video Search
        </h1>
        <p className="text-gray-400 text-sm">
          Semantic search across educational video transcripts
        </p>
      </header>

      {/* Search Bar */}
      <SearchBar onSearch={handleSearch} loading={searchLoading} />

      {/* Divider */}
      <div className="w-full max-w-3xl mt-8">
        {searchError && (
          <p className="text-red-400 text-sm text-center mb-4">{searchError}</p>
        )}

        <SearchResults
          results={results}
          query={query}
          mode={mode}
          loading={searchLoading}
          onPlayResult={setActiveVideo}
        />
      </div>

      {/* Video Player Modal */}
      {activeVideo && (
        <VideoPlayer result={activeVideo} onClose={() => setActiveVideo(null)} />
      )}
    </div>
  )
}

















// import { useState } from 'react'
// import SearchBar from './components/SearchBar'
// import SearchResults from './components/SearchResults'
// import VideoPlayer from './components/VideoPlayer'
// import { askQuestion, search } from './services/api'

// export default function App() {
//   const [results, setResults] = useState(null)
//   const [query, setQuery] = useState('')
//   const [mode, setMode] = useState('semantic')
//   const [searchLoading, setSearchLoading] = useState(false)
//   const [searchError, setSearchError] = useState(null)

//   const [askInput, setAskInput] = useState('')
//   const [askLoading, setAskLoading] = useState(false)
//   const [askResult, setAskResult] = useState(null)
//   const [askError, setAskError] = useState(null)

//   const [activeVideo, setActiveVideo] = useState(null)

//   async function handleSearch(q, m) {
//     setQuery(q)
//     setMode(m)
//     setSearchLoading(true)
//     setSearchError(null)
//     setAskResult(null)
//     try {
//       const data = await search(q, m)
//       setResults(data.results)
//     } catch {
//       setSearchError('Search failed. Is the backend running?')
//       setResults(null)
//     } finally {
//       setSearchLoading(false)
//     }
//   }

//   async function handleAsk(e) {
//     e.preventDefault()
//     if (!askInput.trim()) return
//     setAskLoading(true)
//     setAskError(null)
//     setAskResult(null)
//     try {
//       const data = await askQuestion(askInput.trim())
//       setAskResult(data)
//     } catch {
//       setAskError('AI answer failed. Check LLM configuration in .env.')
//     } finally {
//       setAskLoading(false)
//     }
//   }

//   return (
//     <div className="min-h-screen flex flex-col items-center px-4 py-12">
//       {/* Header */}
//       <header className="mb-10 text-center">
//         <h1 className="text-4xl font-bold tracking-tight text-white mb-2">
//           🎬 AI Video Search
//         </h1>
//         <p className="text-gray-400 text-sm">
//           Semantic search across educational video transcripts
//         </p>
//       </header>

//       {/* Search Bar */}
//       <SearchBar onSearch={handleSearch} loading={searchLoading} />

//       {/* AI Ask */}
//       <form onSubmit={handleAsk} className="flex gap-2 w-full max-w-3xl mt-4">
//         <input
//           type="text"
//           value={askInput}
//           onChange={(e) => setAskInput(e.target.value)}
//           placeholder="Ask a question… e.g. 'What is backpropagation?'"
//           className="flex-1 rounded-xl bg-gray-800 border border-gray-700 px-4 py-2.5 text-sm
//                      placeholder-gray-600 focus:outline-none focus:ring-2 focus:ring-purple-500"
//         />
//         <button
//           type="submit"
//           disabled={askLoading || !askInput.trim()}
//           className="rounded-xl bg-purple-700 hover:bg-purple-600 disabled:opacity-40
//                      px-5 py-2.5 font-semibold text-sm transition-colors"
//         >
//           {askLoading ? 'Thinking…' : 'Ask AI'}
//         </button>
//       </form>

//       {/* AI Answer Panel */}
//       {askResult && (
//         <div className="w-full max-w-3xl mt-5 bg-purple-950/50 border border-purple-800 rounded-xl p-5">
//           <p className="text-xs text-purple-400 uppercase tracking-wide mb-2">AI Answer</p>
//           <p className="text-sm text-gray-200 leading-relaxed whitespace-pre-wrap">
//             {askResult.answer}
//           </p>
//           {askResult.citations?.length > 0 && (
//             <div className="mt-3 border-t border-purple-900 pt-3">
//               <p className="text-xs text-gray-500 mb-1">Sources:</p>
//               <div className="flex flex-col gap-1">
//                 {askResult.citations.map((c, i) => (
//                   <button
//                     key={i}
//                     onClick={() =>
//                       setActiveVideo({
//                         video_id: c.video_id,
//                         video_title: c.video_title,
//                         start_time: c.start_time,
//                         chunk_text: '',
//                       })
//                     }
//                     className="text-xs text-indigo-400 hover:text-indigo-300 text-left"
//                   >
//                     📹 {c.video_title} at{' '}
//                     {Math.floor(c.start_time / 60)}:
//                     {String(Math.floor(c.start_time % 60)).padStart(2, '0')}
//                   </button>
//                 ))}
//               </div>
//             </div>
//           )}
//         </div>
//       )}

//       {askError && (
//         <p className="text-red-400 text-sm mt-3">{askError}</p>
//       )}

//       {/* Divider */}
//       <div className="w-full max-w-3xl mt-8">
//         {searchError && (
//           <p className="text-red-400 text-sm text-center mb-4">{searchError}</p>
//         )}

//         <SearchResults
//           results={results}
//           query={query}
//           mode={mode}
//           loading={searchLoading}
//           onPlayResult={setActiveVideo}
//         />
//       </div>

//       {/* Video Player Modal */}
//       {activeVideo && (
//         <VideoPlayer result={activeVideo} onClose={() => setActiveVideo(null)} />
//       )}
//     </div>
//   )
// }
