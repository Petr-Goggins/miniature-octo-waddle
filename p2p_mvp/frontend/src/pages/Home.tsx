import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchOffers } from '../store/slices/offersSlice';
import OfferList from '../components/OfferList';

const Home = () => {
const dispatch = useDispatch();
const { offers, loading } = useSelector((state: any) => state.offers);

useEffect(() => {
 dispatch(fetchOffers());
}, [dispatch]);

return (
 <div>
   <h1>P2P Обмен</h1>
   {loading ? <p>Загрузка...</p> : <OfferList offers={offers} />}
 </div>
);
};

export default Home;