import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Plus, Wallet, ArrowUpRight, ArrowDownLeft, CheckCircle2 } from 'lucide-react';
import { addWalletCredits } from '../services/backendAdapter';
import './CreditsModal.css';

export default function CreditsModal({ isOpen, onClose, walletData, onCreditsUpdated }) {
  const [selectedQuickAmount, setSelectedQuickAmount] = useState(1000);
  const [customAmount, setCustomAmount] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successMessage, setSuccessMessage] = useState(null);

  if (!isOpen) return null;

  const currentBalance = walletData?.balance ?? 7100;
  const transactions = walletData?.transactions || [];

  const handleQuickSelect = (amt) => {
    setSelectedQuickAmount(amt);
    setCustomAmount('');
  };

  const handleCustomChange = (e) => {
    const val = e.target.value.replace(/[^\d]/g, '');
    setCustomAmount(val);
    if (val) {
      setSelectedQuickAmount(null);
    }
  };

  const handleAddCredits = async () => {
    const amount = customAmount ? parseFloat(customAmount) : selectedQuickAmount;
    if (!amount || amount <= 0) return;

    setIsSubmitting(true);
    setSuccessMessage(null);

    try {
      const res = await addWalletCredits(amount, 'Credits Added');
      setSuccessMessage(`Successfully added ₹${amount.toLocaleString('en-IN')} to your Sanchay wallet!`);
      if (onCreditsUpdated) {
        onCreditsUpdated(res.new_balance);
      }
      setTimeout(() => {
        setSuccessMessage(null);
        setCustomAmount('');
      }, 1800);
    } catch (err) {
      console.error('Failed to add credits:', err);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AnimatePresence>
      <div className="credits-modal-overlay" onClick={onClose}>
        <motion.div
          className="credits-modal-card"
          initial={{ opacity: 0, scale: 0.95, y: 15 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 15 }}
          transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="credits-modal-header">
            <div className="credits-modal-title-group">
              <div className="credits-wallet-icon-wrap">
                <Wallet size={20} className="credits-wallet-icon" />
              </div>
              <div>
                <h3 className="credits-modal-title">Sanchay Credits</h3>
                <p className="credits-modal-subtitle">Instant demo wallet for autonomous purchases</p>
              </div>
            </div>
            <button className="credits-modal-close" onClick={onClose} aria-label="Close modal">
              <X size={18} />
            </button>
          </div>

          {/* Balance Hero */}
          <div className="credits-balance-hero">
            <span className="credits-balance-label">Current Available Balance</span>
            <div className="credits-balance-val">
              <span className="currency-symbol">₹</span>
              {currentBalance.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
            </div>
          </div>

          {/* Success Banner */}
          {successMessage && (
            <motion.div
              className="credits-success-banner"
              initial={{ opacity: 0, y: -6 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <CheckCircle2 size={16} />
              <span>{successMessage}</span>
            </motion.div>
          )}

          {/* Quick Add Amounts */}
          <div className="credits-section">
            <label className="credits-section-label">Select Top-Up Amount</label>
            <div className="credits-quick-grid">
              {[500, 1000, 2000, 5000].map((amt) => (
                <button
                  key={amt}
                  type="button"
                  className={`credits-quick-btn ${selectedQuickAmount === amt ? 'active' : ''}`}
                  onClick={() => handleQuickSelect(amt)}
                >
                  +₹{amt.toLocaleString('en-IN')}
                </button>
              ))}
            </div>

            {/* Custom Amount */}
            <div className="credits-custom-wrap">
              <span className="credits-custom-prefix">₹</span>
              <input
                type="text"
                className="credits-custom-input"
                placeholder="Or enter custom amount"
                value={customAmount}
                onChange={handleCustomChange}
              />
            </div>
          </div>

          {/* Action Button */}
          <button
            className="credits-submit-btn"
            onClick={handleAddCredits}
            disabled={isSubmitting || (!selectedQuickAmount && !customAmount)}
          >
            <Plus size={18} />
            <span>
              {isSubmitting
                ? 'Adding Credits...'
                : `Add ₹${(customAmount ? parseFloat(customAmount) || 0 : selectedQuickAmount || 0).toLocaleString('en-IN')} Credits`}
            </span>
          </button>

          {/* Transaction History */}
          <div className="credits-history-section">
            <h4 className="credits-history-title">Recent Transactions</h4>
            {transactions.length === 0 ? (
              <div className="credits-history-empty">No transactions yet</div>
            ) : (
              <div className="credits-history-list">
                {transactions.slice(0, 5).map((tx) => (
                  <div key={tx.id} className="credits-history-item">
                    <div className="credits-history-left">
                      <div className={`credits-history-icon ${tx.type}`}>
                        {tx.type === 'credit' ? <ArrowDownLeft size={14} /> : <ArrowUpRight size={14} />}
                      </div>
                      <div>
                        <div className="credits-history-desc">{tx.description}</div>
                        <div className="credits-history-time">{tx.timestamp}</div>
                      </div>
                    </div>
                    <div className={`credits-history-amount ${tx.type}`}>
                      {tx.type === 'credit' ? '+' : '−'}₹{tx.amount.toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
