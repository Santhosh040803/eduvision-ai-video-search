import axios from 'axios'

const BASE = '/api'

export async function search(query, mode = 'semantic', limit = 10) {
  const { data } = await axios.get(`${BASE}/search`, {
    params: { q: query, mode, limit },
  })
  return data
}

export async function listVideos() {
  const { data } = await axios.get(`${BASE}/videos`)
  return data
}

export async function getVideo(id) {
  const { data } = await axios.get(`${BASE}/videos/${id}`)
  return data
}

export function videoStreamUrl(id) {
  return `${BASE}/videos/${id}/stream`
}

export function thumbnailUrl(id) {
  return `${BASE}/videos/${id}/thumbnail`
}
















// import axios from 'axios'

// const BASE = '/api'

// export async function search(query, mode = 'semantic', limit = 10) {
//   const { data } = await axios.get(`${BASE}/search`, {
//     params: { q: query, mode, limit },
//   })
//   return data
// }

// export async function askQuestion(question, limit = 5) {
//   const { data } = await axios.post(`${BASE}/ask`, { question, limit })
//   return data
// }

// export async function listVideos() {
//   const { data } = await axios.get(`${BASE}/videos`)
//   return data
// }

// export async function getVideo(id) {
//   const { data } = await axios.get(`${BASE}/videos/${id}`)
//   return data
// }

// export function videoStreamUrl(id) {
//   return `${BASE}/videos/${id}/stream`
// }

// export function thumbnailUrl(id) {
//   return `${BASE}/videos/${id}/thumbnail`
// }
