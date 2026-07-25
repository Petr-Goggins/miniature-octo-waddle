import { configureStore } from '@reduxjs/toolkit';
import authReducer from './slices/authSlice';
import offersReducer from './slices/offersSlice';
import tradesReducer from './slices/tradesSlice';

export const store = configureStore({
reducer: {
 auth: authReducer,
 offers: offersReducer,
 trades: tradesReducer,
},
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;