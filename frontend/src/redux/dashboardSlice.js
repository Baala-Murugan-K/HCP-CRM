import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { fetchStats, fetchHcps } from '../api/client'

export const loadStats = createAsyncThunk('dashboard/loadStats', async () => await fetchStats())
export const loadHcps = createAsyncThunk('dashboard/loadHcps', async () => await fetchHcps())

const dashboardSlice = createSlice({
  name: 'dashboard',
  initialState: {
    stats: { total_interactions: 0, total_hcps: 0, positive_sentiment: 0, follow_ups_scheduled: 0 },
    hcps: [],
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(loadStats.fulfilled, (state, action) => { state.stats = action.payload })
      .addCase(loadHcps.fulfilled, (state, action) => { state.hcps = action.payload })
  }
})

export default dashboardSlice.reducer
