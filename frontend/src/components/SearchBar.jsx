import { useState } from 'react'

const MODES = [
  { value: 'semantic', label: 'Semantic' },
  { value: 'keyword', label: 'Keyword' },
]

export default function SearchBar({ onSearch, loading }) {
  const [query, setQuery] = useState('')
  const [mode, setMode] = useState('semantic')

  function handleSubmit(e) {
    e.preventDefault()
    if (query.trim()) onSearch(query.trim(), mode)
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3 w-full max-w-3xl">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search videos… e.g. 'gradient descent explained'"
        className="flex-1 rounded-xl bg-gray-800 border border-gray-700 px-4 py-3 text-base
                   placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
      />
      <div className="flex gap-2">
        <select
          value={mode}
          onChange={(e) => setMode(e.target.value)}
          className="rounded-xl bg-gray-800 border border-gray-700 px-3 py-3 text-sm
                     focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          {MODES.map((m) => (
            <option key={m.value} value={m.value}>{m.label}</option>
          ))}
        </select>
        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40
                     px-6 py-3 font-semibold text-sm transition-colors"
        >
          {loading ? 'Searching…' : 'Search'}
        </button>
      </div>
    </form>
  )
}

















// import { useState } from 'react'

// const MODES = [
//   { value: 'semantic', label: 'Semantic' },
//   { value: 'keyword', label: 'Keyword' },
//   { value: 'hybrid', label: 'Hybrid' },
// ]

// export default function SearchBar({ onSearch, loading }) {
//   const [query, setQuery] = useState('')
//   const [mode, setMode] = useState('semantic')

//   function handleSubmit(e) {
//     e.preventDefault()
//     if (query.trim()) onSearch(query.trim(), mode)
//   }

//   return (
//     <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3 w-full max-w-3xl">
//       <input
//         type="text"
//         value={query}
//         onChange={(e) => setQuery(e.target.value)}
//         placeholder="Search videos… e.g. 'gradient descent explained'"
//         className="flex-1 rounded-xl bg-gray-800 border border-gray-700 px-4 py-3 text-base
//                    placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
//       />
//       <div className="flex gap-2">
//         <select
//           value={mode}
//           onChange={(e) => setMode(e.target.value)}
//           className="rounded-xl bg-gray-800 border border-gray-700 px-3 py-3 text-sm
//                      focus:outline-none focus:ring-2 focus:ring-indigo-500"
//         >
//           {MODES.map((m) => (
//             <option key={m.value} value={m.value}>{m.label}</option>
//           ))}
//         </select>
//         <button
//           type="submit"
//           disabled={loading || !query.trim()}
//           className="rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40
//                      px-6 py-3 font-semibold text-sm transition-colors"
//         >
//           {loading ? 'Searching…' : 'Search'}
//         </button>
//       </div>
//     </form>
//   )
// }
