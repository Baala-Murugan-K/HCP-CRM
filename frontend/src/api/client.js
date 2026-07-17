import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({ baseURL: API_BASE })

export const sendChatMessage = (message, thread_id = 'default') =>
  api.post('/api/chat', { message, thread_id }).then(r => r.data)

export const createInteraction = (payload) =>
  api.post('/api/interactions', payload).then(r => r.data)

export const listInteractions = (hcp_name) =>
  api.get('/api/interactions', { params: hcp_name ? { hcp_name } : {} }).then(r => r.data)

export const updateInteraction = (id, payload) =>
  api.put(`/api/interactions/${id}`, payload).then(r => r.data)

export const fetchStats = () =>
  api.get('/api/interactions/stats/summary').then(r => r.data)

export const fetchHcps = () =>
  api.get('/api/interactions/hcps/all').then(r => r.data)
