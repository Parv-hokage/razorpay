import { motion } from 'framer-motion';
import { Check } from 'lucide-react';
import './TransactionFlow.css';

export default function TransactionFlow({ stages, stageStatuses }) {
  return (
    <motion.div
      className="transaction-flow"
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
    >
      {stages.map((stage, i) => {
        const status = stageStatuses[stage.id] || 'pending';
        const isLast = i === stages.length - 1;

        return (
          <div key={stage.id} className="transaction-step">
            <div className="transaction-step-indicator">
              <div className={`transaction-step-dot transaction-step-dot--${status}`}>
                {status === 'active' && <div className="progress-step-spinner" />}
                {status === 'complete' && (
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    transition={{ type: 'spring', stiffness: 400, damping: 15 }}
                  >
                    <Check size={16} />
                  </motion.div>
                )}
              </div>
              {!isLast && (
                <div className={`transaction-step-line ${status === 'complete' ? 'transaction-step-line--complete' : ''}`} />
              )}
            </div>
            <div className="transaction-step-content">
              <span className={`transaction-step-label transaction-step-label--${status}`}>
                {stage.label}
              </span>
            </div>
          </div>
        );
      })}
    </motion.div>
  );
}
