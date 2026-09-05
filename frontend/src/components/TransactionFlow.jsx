import { motion } from 'framer-motion';
import { Check, AlertTriangle, ArrowLeft, PlusCircle } from 'lucide-react';
import './TransactionFlow.css';

export default function TransactionFlow({
  stages,
  stageStatuses,
  insufficientCreditsData,
  authErrorData,
  onIncreaseCredits,
  onBackToDeals
}) {
  const failureReason = authErrorData?.reasons?.[0];

  return (
    <motion.div
      className="transaction-flow-container"
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
    >
      <div className="transaction-flow">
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
                  {status === 'error' && (
                    <motion.div
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      transition={{ type: 'spring', stiffness: 400, damping: 15 }}
                    >
                      <AlertTriangle size={16} />
                    </motion.div>
                  )}
                </div>
                {!isLast && (
                  <div
                    className={`transaction-step-line ${
                      status === 'complete' ? 'transaction-step-line--complete' : ''
                    } ${status === 'error' ? 'transaction-step-line--error' : ''}`}
                  />
                )}
              </div>
              <div className="transaction-step-content">
                <span className={`transaction-step-label transaction-step-label--${status}`}>
                  {stage.label}
                  {status === 'error' && (
                    insufficientCreditsData
                      ? ' (Failed: Insufficient Credits)'
                      : failureReason
                        ? ` (Failed: ${failureReason})`
                        : ' (Failed)'
                  )}
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Insufficient Credits Card */}
      {insufficientCreditsData && (
        <motion.div
          className="insufficient-credits-card"
          initial={{ opacity: 0, scale: 0.96, y: 10 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <div className="insufficient-credits-header">
            <div className="insufficient-credits-icon">
              <AlertTriangle size={22} />
            </div>
            <div>
              <h4 className="insufficient-credits-title">Not enough Sanchay Credits</h4>
              <p className="insufficient-credits-subtitle">
                Authorization failed before payment execution because wallet balance is insufficient.
              </p>
            </div>
          </div>

          <div className="insufficient-credits-details">
            <div className="insufficient-credits-row">
              <span>Order total:</span>
              <strong>₹{Number(insufficientCreditsData.orderTotal || 0).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</strong>
            </div>
            <div className="insufficient-credits-row">
              <span>Available credits:</span>
              <span>₹{Number(insufficientCreditsData.availableCredits || 0).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
            </div>
            <div className="insufficient-credits-row highlight">
              <span>Credits needed:</span>
              <strong className="needed-amount">
                ₹{Number(insufficientCreditsData.creditsNeeded || 0).toLocaleString('en-IN', { minimumFractionDigits: 2 })} more
              </strong>
            </div>
          </div>

          <div className="insufficient-credits-actions">
            <button
              className="increase-credits-btn"
              onClick={onIncreaseCredits}
              id="increase-credits-btn"
            >
              <PlusCircle size={17} />
              <span>Increase Credits</span>
            </button>
            {onBackToDeals && (
              <button
                className="back-to-deals-btn"
                onClick={onBackToDeals}
                id="back-to-deals-btn"
              >
                <ArrowLeft size={16} />
                <span>Back to Deals</span>
              </button>
            )}
          </div>
        </motion.div>
      )}

      {/* Generic Authorization Failure Card (Non-credits reason) */}
      {!insufficientCreditsData && authErrorData && (
        <motion.div
          className="insufficient-credits-card"
          initial={{ opacity: 0, scale: 0.96, y: 10 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <div className="insufficient-credits-header">
            <div className="insufficient-credits-icon">
              <AlertTriangle size={22} />
            </div>
            <div>
              <h4 className="insufficient-credits-title">Authorization Failed</h4>
              <p className="insufficient-credits-subtitle">
                {failureReason || 'The selected transaction requires explicit review.'}
              </p>
            </div>
          </div>

          <div className="insufficient-credits-actions" style={{ marginTop: '1rem' }}>
            {onBackToDeals && (
              <button
                className="back-to-deals-btn"
                onClick={onBackToDeals}
                id="back-to-deals-btn"
              >
                <ArrowLeft size={16} />
                <span>Back to Deals</span>
              </button>
            )}
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}
