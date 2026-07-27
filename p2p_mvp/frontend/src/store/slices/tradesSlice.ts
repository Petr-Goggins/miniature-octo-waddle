import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api';

// Тип для состояния трейда
interface TradeState {
  currentTrade: any | null; // позже можно заменить на конкретный тип Trade
  loading: boolean;
  error: string | null;
}

const initialState: TradeState = {
  currentTrade: null,
  loading: false,
  error: null,
};

export const createTrade = createAsyncThunk(
  'trades/create',
  async ({ offerId, amount }: { offerId: number; amount: number }) => {
    const response = await api.post('/trades', { offer_id: offerId, crypto_amount: amount });
    return response.data;
  }
);

export const fetchTrade = createAsyncThunk(
  'trades/fetch',
  async (tradeId: number) => {
    const response = await api.get(`/trades/${tradeId}`);
    return response.data;
  }
);

export const confirmPayment = createAsyncThunk(
  'trades/confirmPayment',
  async (tradeId: number) => {
    const response = await api.post(`/trades/${tradeId}/confirm-payment`);
    return response.data;
  }
);

export const releaseCrypto = createAsyncThunk(
  'trades/release',
  async (tradeId: number) => {
    const response = await api.post(`/trades/${tradeId}/release`);
    return response.data;
  }
);

const tradesSlice = createSlice({
  name: 'trades',
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(createTrade.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createTrade.fulfilled, (state, action) => {
        state.loading = false;
        state.currentTrade = action.payload;
      })
      .addCase(createTrade.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Ошибка создания сделки'; // приводим к строке
      })
      .addCase(fetchTrade.fulfilled, (state, action) => {
        state.currentTrade = action.payload;
      })
      .addCase(confirmPayment.fulfilled, (state) => {
        if (state.currentTrade) {
          state.currentTrade.status = 'paid';
        }
      })
      .addCase(releaseCrypto.fulfilled, (state) => {
        if (state.currentTrade) {
          state.currentTrade.status = 'completed';
        }
      });
  },
});

export default tradesSlice.reducer;