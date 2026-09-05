import { motion } from 'framer-motion';
import { TrendingDown, Clock } from 'lucide-react';
import './SellerCard.css';

export default function SellerCard({
  deal,
  isAlternative = false,
  selectable = false,
  selected = false,
  onSelect,
  onChoose,
  savings,
  delay: animDelay = 0,
}) {
  const badgeClass = isAlternative ? 'alternative' : 'exact';
  const badgeText = isAlternative ? 'Better Alternative' : 'Exact Match';

  return (
    <motion.div
      className={`seller-card ${selectable ? 'seller-card--selectable' : ''} ${selected ? 'seller-card--selected' : ''}`}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: animDelay, ease: [0.16, 1, 0.3, 1] }}
      onClick={selectable ? onSelect : undefined}
    >
      <span className={`seller-card-badge seller-card-badge--${badgeClass}`}>
        {badgeText}
      </span>

      <div className="seller-card-seller">{deal.site}</div>
      <div className="seller-card-product">{deal.product_name}</div>

      <div className="seller-card-price">
        <span className="seller-card-price-symbol">₹</span>
        {deal.price?.toLocaleString('en-IN')}
      </div>

      <div className="seller-card-delivery">
        <Clock size={14} style={{ verticalAlign: 'middle', marginRight: 4 }} />
        {deal.delivery}
      </div>

      {isAlternative && savings && (
        <div className="seller-card-savings">
          {savings.priceSaving > 0 && (
            <span className="seller-card-saving-tag">
              <TrendingDown size={14} />
              Save ₹{savings.priceSaving.toLocaleString('en-IN')}
            </span>
          )}
          {savings.fasterDelivery && (
            <span className="seller-card-saving-tag">
              <Clock size={14} />
              Faster delivery
            </span>
          )}
        </div>
      )}

      {onChoose && (
        <button
          className={`seller-card-action ${isAlternative ? 'seller-card-action--primary' : 'seller-card-action--secondary'}`}
          onClick={(e) => { e.stopPropagation(); onChoose(); }}
        >
          {isAlternative ? 'Choose alternative' : 'Choose exact product'}
        </button>
      )}
    </motion.div>
  );
}
