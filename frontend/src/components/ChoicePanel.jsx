import { motion } from 'framer-motion';
import SellerCard from './SellerCard';
import './ChoicePanel.css';

export default function ChoicePanel({ exactDeal, alternativeDeal, onChoose }) {
  const priceSaving = exactDeal.price - alternativeDeal.price;

  return (
    <motion.div
      className="choice-panel"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <h2 className="choice-panel-title">Choose your deal</h2>
      <div className="choice-panel-cards">
        <SellerCard
          deal={exactDeal}
          isAlternative={false}
          onChoose={() => onChoose('exact')}
          delay={0.1}
        />
        <SellerCard
          deal={alternativeDeal}
          isAlternative={true}
          onChoose={() => onChoose('alternative')}
          savings={{ priceSaving, fasterDelivery: true }}
          delay={0.25}
        />
      </div>
    </motion.div>
  );
}
