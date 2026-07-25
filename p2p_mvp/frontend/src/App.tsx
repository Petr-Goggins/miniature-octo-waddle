import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import Login from './pages/Login';
import Register from './pages/Register';
import Home from './pages/Home';
import TradePage from './pages/TradePage';

const PrivateRoute = ({ children }: { children: JSX.Element }) => {
const token = useSelector((state: any) => state.auth.token);
return token ? children : <Navigate to="/login" />;
};

function App() {
return (
 <BrowserRouter>
   <Routes>
     <Route path="/login" element={<Login />} />
     <Route path="/register" element={<Register />} />
     <Route path="/" element={<PrivateRoute><Home /></PrivateRoute>} />
     <Route path="/trade/:id" element={<PrivateRoute><TradePage /></PrivateRoute>} />
   </Routes>
 </BrowserRouter>
);
}

export default App;