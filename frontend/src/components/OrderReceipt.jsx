import { motion } from 'framer-motion';
import { Check } from 'lucide-react';
import './OrderReceipt.css';

export default function OrderReceipt({ receipt, onShopAgain }) {
  return (
    <motion.div
      className="order-receipt"
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
    >
      <motion.div
        className="order-receipt-icon"
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ type: 'spring', stiffness: 300, damping: 15, delay: 0.2 }}
      >
        <Check size={28} strokeWidth={2.5} />
      </motion.div>

      <h2 className="order-receipt-title">Order Confirmed</h2>
      <p className="order-receipt-subtitle">Your order has been placed successfully</p>

      <div className="order-receipt-details">
        <div className="order-receipt-row">
          <span className="order-receipt-label">Product</span>
          <span className="order-receipt-value">{receipt.product_name}</span>
        </div>
        <div className="order-receipt-row">
          <span className="order-receipt-label">Seller</span>
          <span className="order-receipt-value">{receipt.site}</span>
        </div>
        <div className="order-receipt-row">
          <span className="order-receipt-label">Amount</span>
          <span className="order-receipt-value order-receipt-value--price">
            ₹{receipt.price?.toLocaleString('en-IN')}
          </span>
        </div>
        <div className="order-receipt-row">
          <span className="order-receipt-label">Delivery</span>
          <span className="order-receipt-value">{receipt.delivery}</span>
        </div>
        <div className="order-receipt-row">
          <span className="order-receipt-label">Order ID</span>
          <span className="order-receipt-value">{receipt.order_id}</span>
        </div>
        <div className="order-receipt-row">
          <span className="order-receipt-label">Payment</span>
          <span className="order-receipt-value">{receipt.payment_mode}</span>
        </div>
        <div className="order-receipt-row">
          <span className="order-receipt-label">Status</span>
          <span className="order-receipt-status">{receipt.status}</span>
        </div>
      </div>

      <button className="order-receipt-again" onClick={onShopAgain}>
        Shop again
      </button>
    </motion.div>
  );
}
