import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { sendChatMessage } from '../api/client'

export const sendMessage = createAsyncThunk('chat/sendMessage', async (message) => {
  const res = await sendChatMessage(message)
  return { reply: res.reply, tools_used: res.tools_used || [] }
})

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [
      { role: 'ai', text: "Hi! I'm your CRM assistant. Tell me about an HCP interaction — e.g. \"Log a visit with Dr. Priya Sharma, cardiologist, discussed CardioMax, gave 10 samples, she was positive about efficacy data.\"", tools: [] }
    ],
    loading: false,
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', text: action.payload, tools: [] })
    },
    resetChat: (state) => {
      state.messages = [state.messages[0]]
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => { state.loading = true })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.loading = false
        state.messages.push({ role: 'ai', text: action.payload.reply, tools: action.payload.tools_used })
      })
      .addCase(sendMessage.rejected, (state) => {
        state.loading = false
        state.messages.push({ role: 'ai', text: 'Sorry, something went wrong reaching the agent.', tools: [] })
      })
  }
})

export const { addUserMessage, resetChat } = chatSlice.actions
export default chatSlice.reducer
