import React, { useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { fetchTrade, confirmPayment, releaseCrypto } from '../store/slices/tradesSlice';
import TradeSteps from '../components/TradeSteps';
import { AppDispatch } from '../store'; // Импортируем тип

const TradePage = () => {
  const { id } = useParams<{ id: string }>();
  const dispatch = useDispatch<AppDispatch>(); // типизируем dispatch
  const trade = useSelector((state: any) => state.trades.currentTrade);
  const user = useSelector((state: any) => state.auth.user);

  useEffect(() => {
    if (id) dispatch(fetchTrade(parseInt(id)));
  }, [id, dispatch]);

  if (!trade) return <p>Загрузка...</p>;

  const isBuyer = user?.id === trade.buyer_id;
  const isSeller = user?.id === trade.seller_id;

  const handleConfirm = () => {
    if (id) dispatch(confirmPayment(parseInt(id)));
  };
  const handleRelease = () => {
    if (id) dispatch(releaseCrypto(parseInt(id)));
  };

  return (
    <div>
      <h2>Сделка #{trade.id}</h2>
      <TradeSteps
        status={trade.status}
        isBuyer={isBuyer}
        isSeller={isSeller}
        onConfirmPayment={handleConfirm}
        onRelease={handleRelease}
      />
      <p>Сумма: {trade.crypto_amount} USDT</p>
      <p>Стоимость: {trade.fiat_amount}</p>
      {trade.payment_details && <p>Реквизиты продавца: {trade.payment_details}</p>}
    </div>
  );
};

export default TradePage;