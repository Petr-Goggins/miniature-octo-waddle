import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import { register } from '../store/slices/authSlice';
import { useNavigate } from 'react-router-dom';

const Register = () => {
const [email, setEmail] = useState('');
const [password, setPassword] = useState('');
const [fullName, setFullName] = useState('');
const dispatch = useDispatch();
const navigate = useNavigate();

const handleSubmit = async (e: React.FormEvent) => {
 e.preventDefault();
 await dispatch(register({ email, password, full_name: fullName }) as any);
 navigate('/login');
};

return (
 <form onSubmit={handleSubmit}>
   <h2>Регистрация</h2>
   <input type="text" placeholder="Имя" value={fullName} onChange={(e) => setFullName(e.target.value)} />
   <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
   <input type="password" placeholder="Пароль" value={password} onChange={(e) => setPassword(e.target.value)} required />
   <button type="submit">Зарегистрироваться</button>
 </form>
);
};

export default Register;