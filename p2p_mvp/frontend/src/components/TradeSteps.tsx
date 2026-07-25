import React from 'react';

const steps = ['Ожидание оплаты', 'Оплачено', 'Завершено'];

const TradeSteps = ({ status, isBuyer, isSeller, onConfirmPayment, onRelease }) => {
const active = status === 'pending_payment' ? 0 : status === 'paid' ? 1 : status === 'completed' ? 2 : -1;

return (
 <div>
   <div style={{ display: 'flex', justifyContent: 'space-around', margin: '20px 0' }}>
     {steps.map((label, idx) => (
       <div key={idx} style={{ fontWeight: idx === active ? 'bold' : 'normal' }}>{label}</div>
     ))}
   </div>
   {status === 'pending_payment' && isBuyer && (
     <button onClick={onConfirmPayment}>Я оплатил</button>
   )}
   {status === 'paid' && isSeller && (
     <button onClick={onRelease}>Подтвердить получение</button>
   )}
   {status === 'completed' && <p>✅ Сделка завершена!</p>}
 </div>
);
};

export default TradeSteps;