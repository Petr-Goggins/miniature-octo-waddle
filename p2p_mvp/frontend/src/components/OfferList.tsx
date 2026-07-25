import React from 'react';
import { Link } from 'react-router-dom';

const OfferList = ({ offers }) => {
if (!offers || !offers.length) return <p>Нет активных офферов</p>;
return (
 <div>
   {offers.map((offer) => (
     <div key={offer.id} style={{ border: '1px solid #ccc', margin: '10px', padding: '10px' }}>
       <p>Продавец: {offer.seller_email}</p>
       <p>Цена: {offer.price} {offer.fiat_currency} за USDT</p>
       <p>Доступно: {offer.available_amount} USDT</p>
       <Link to={`/trade/new?offerId=${offer.id}`}>
         <button>Купить</button>
       </Link>
     </div>
   ))}
 </div>
);
};

export default OfferList;