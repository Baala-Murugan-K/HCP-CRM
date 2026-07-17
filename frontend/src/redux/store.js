import { configureStore } from '@reduxjs/toolkit'
import chatReducer from './chatSlice'
import interactionsReducer from './interactionsSlice'
import dashboardReducer from './dashboardSlice'

export const store = configureStore({
  reducer: {
    chat: chatReducer,
    interactions: interactionsReducer,
    dashboard: dashboardReducer,
  },
})
