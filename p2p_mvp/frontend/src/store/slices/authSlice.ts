import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api';

interface AuthState {
user: any | null;
token: string | null;
loading: boolean;
error: string | null;
}

const initialState: AuthState = {
user: null,
token: localStorage.getItem('access_token'),
loading: false,
error: null,
};

export const login = createAsyncThunk('auth/login', async ({ email, password }: { email: string; password: string }) => {
const response = await api.post('/auth/login', { email, password });
return response.data;
});

export const register = createAsyncThunk('auth/register', async (userData: any) => {
const response = await api.post('/auth/register', userData);
return response.data;
});

export const fetchMe = createAsyncThunk('auth/fetchMe', async () => {
const response = await api.get('/users/me');
return response.data;
});

const authSlice = createSlice({
name: 'auth',
initialState,
reducers: {
 logout(state) {
   state.user = null;
   state.token = null;
   localStorage.removeItem('access_token');
 },
},
extraReducers: (builder) => {
 builder
   .addCase(login.fulfilled, (state, action) => {
     state.token = action.payload.access_token;
     state.loading = false;
     localStorage.setItem('access_token', action.payload.access_token);
   })
   .addCase(login.pending, (state) => { state.loading = true; })
   .addCase(login.rejected, (state, action) => { state.loading = false; state.error = action.error.message || 'Login failed'; })
   .addCase(fetchMe.fulfilled, (state, action) => {
     state.user = action.payload;
     state.loading = false;
   })
   .addCase(fetchMe.pending, (state) => { state.loading = true; })
   .addCase(fetchMe.rejected, (state) => { state.loading = false; })
   .addCase(register.fulfilled, (state) => {});
},
});

export const { logout } = authSlice.actions;
export default authSlice.reducer;