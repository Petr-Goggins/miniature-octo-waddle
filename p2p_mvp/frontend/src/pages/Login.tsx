import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import { login } from '../store/slices/authSlice';
import { useNavigate } from 'react-router-dom';

const Login = () => {
const [email, setEmail] = useState('');
const [password, setPassword] = useState('');
const dispatch = useDispatch();
const navigate = useNavigate();

const handleSubmit = async (e: React.FormEvent) => {
 e.preventDefault();
 await dispatch(login({ email, password }) as any);
 navigate('/');
};

return (
 <form onSubmit={handleSubmit}>
   <h2>Вход</h2>
   <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
   <input type="password" placeholder="Пароль" value={password} onChange={(e) => setPassword(e.target.value)} required />
   <button type="submit">Войти</button>
 </form>
);
};

export default Login;