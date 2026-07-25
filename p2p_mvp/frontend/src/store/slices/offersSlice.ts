import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api';

export const fetchOffers = createAsyncThunk('offers/fetch', async () => {
const response = await api.get('/offers');
return response.data;
});

export const createOffer = createAsyncThunk('offers/create', async (offerData: any) => {
const response = await api.post('/offers', offerData);
return response.data;
});

const offersSlice = createSlice({
name: 'offers',
initialState: { offers: [], loading: false, error: null },
reducers: {},
extraReducers: (builder) => {
 builder
   .addCase(fetchOffers.pending, (state) => { state.loading = true; })
   .addCase(fetchOffers.fulfilled, (state, action) => {
     state.loading = false;
     state.offers = action.payload;
   })
   .addCase(fetchOffers.rejected, (state, action) => {
     state.loading = false;
     state.error = action.error.message;
   })
   .addCase(createOffer.fulfilled, (state, action) => {
     state.offers.push(action.payload);
   });
},
});

export default offersSlice.reducer;