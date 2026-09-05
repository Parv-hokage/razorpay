import { motion, AnimatePresence } from 'framer-motion';
import { Check } from 'lucide-react';
import './ProgressSteps.css';

export default function ProgressSteps({ stages, stageStatuses }) {
  return (
    <motion.div
      className="progress-steps"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
    >
      {stages.map((stage) => {
        const status = stageStatuses[stage.id] || 'pending';
        return (
          <div
            key={stage.id}
            className={`progress-step progress-step--${status}`}
          >
            <div className="progress-step-icon">
              {status === 'active' && <div className="progress-step-spinner" />}
              {status === 'complete' && (
                <motion.div
                  className="progress-step-check"
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ type: 'spring', stiffness: 400, damping: 15 }}
                >
                  <Check size={16} />
                </motion.div>
              )}
              {status === 'pending' && <div className="progress-step-dot" />}
            </div>
            <span className="progress-step-label">{stage.label}</span>
          </div>
        );
      })}
    </motion.div>
  );
}
