import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { createInteraction, listInteractions } from '../api/client'

export const submitInteraction = createAsyncThunk('interactions/submit', async (payload) => {
  return await createInteraction(payload)
})

export const fetchInteractions = createAsyncThunk('interactions/fetchAll', async (hcp_name) => {
  return await listInteractions(hcp_name)
})

const interactionsSlice = createSlice({
  name: 'interactions',
  initialState: {
    items: [],
    submitting: false,
    lastResult: null,
    error: null,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(submitInteraction.pending, (state) => { state.submitting = true; state.error = null })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.submitting = false
        state.lastResult = action.payload
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.submitting = false
        state.error = action.error.message
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.items = action.payload
      })
  }
})

export default interactionsSlice.reducer
