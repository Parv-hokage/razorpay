import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Star,
  CheckCircle2,
  Clock,
  Sparkles,
  ChevronDown,
  ChevronUp,
  ArrowRight,
  TrendingDown,
  ShieldCheck,
  AlertCircle,
} from 'lucide-react';
import './ShoppingResults.css';

export default function ShoppingResults({
  finalWinner,
  alternative,
  previousRoundWinners = [],
  initialOffers = [],
  onSelectDeal,
}) {
  const [showInitialOptions, setShowInitialOptions] = useState(false);

  // Exclude current winner from previous round winners to prevent duplicate/self-referential display
  const validPreviousWinners = (previousRoundWinners || []).filter(
    (pw) =>
      pw.deal &&
      (pw.deal.site !== finalWinner?.site ||
       pw.deal.price !== finalWinner?.price ||
       pw.deal.product_name !== finalWinner?.product_name)
  );

  // Compute savings between winner and competitor if not directly on finalWinner
  const competitorOffer = initialOffers.find((o) => o.site !== finalWinner?.site);
  const priceSavingVsCompetitor =
    competitorOffer && competitorOffer.price > finalWinner?.price
      ? competitorOffer.price - finalWinner.price
      : 0;

  // Format currency
  const formatInr = (num) => (num != null ? num.toLocaleString('en-IN') : 'N/A');

  return (
    <div className="shopping-results">
      {/* ====================================================================
          1. CURRENT WINNER (PRIMARY FOCUS)
          ==================================================================== */}
      <section className="current-winner-section">
        <div className="section-eyebrow">
          <Star size={14} fill="currentColor" />
          <span>Final AI Recommendation</span>
        </div>

        <div className={`primary-deals-grid ${alternative ? 'primary-deals-grid--dual' : ''}`}>
          {/* Current Winner Card */}
          {finalWinner && (
            <motion.div
              className="current-winner-card"
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4 }}
            >
              {/* Header / Badges */}
              <div className="winner-card-header">
                <div className="winner-badges">
                  <span className="badge-top-winner">
                    <Star size={12} fill="currentColor" />
                    CURRENT WINNER · BEST DEAL
                  </span>
                  <span className="badge-seller">{finalWinner.site}</span>
                  <span className="badge-delivery">
                    <Clock size={12} />
                    {finalWinner.delivery}
                  </span>
                  {finalWinner.stock && (
                    <span className="badge-seller">
                      <ShieldCheck size={12} style={{ marginRight: 3, color: 'var(--success)' }} />
                      In Stock
                    </span>
                  )}
                </div>
              </div>

              {/* Product & Price */}
              <div>
                <h2 className="winner-product-title">{finalWinner.product_name}</h2>
                <div className="winner-pricing-block">
                  <div className="winner-price">
                    <span className="winner-price-symbol">₹</span>
                    {formatInr(finalWinner.price)}
                  </div>
                  {priceSavingVsCompetitor > 0 && (
                    <span className="winner-savings-pill">
                      <TrendingDown size={14} />
                      Saves ₹{formatInr(priceSavingVsCompetitor)} vs {competitorOffer.site}
                    </span>
                  )}
                </div>
                {finalWinner.quantity > 1 && (
                  <div className="quantity-breakdown-row">
                    <span className="quantity-badge">Qty: {finalWinner.quantity}</span>
                    {finalWinner.unit_price && (
                      <span className="unit-price-label">
                        ₹{Number(finalWinner.unit_price).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} / unit
                      </span>
                    )}
                    {finalWinner.bulk_discount_percent > 0 && (
                      <span className="bulk-discount-tag">
                        {finalWinner.bulk_discount_percent}% bulk discount · ₹{formatInr(finalWinner.discount_amount)} saved
                      </span>
                    )}
                  </div>
                )}
              </div>

              {/* Why this is the best deal */}
              <div className="why-won-box">
                <div className="why-won-title">
                  <Sparkles size={16} />
                  <span>Why this is the best deal</span>
                </div>
                <ul className="why-won-list">
                  {finalWinner.why_won && finalWinner.why_won.length > 0 ? (
                    finalWinner.why_won.map((reason, idx) => (
                      <li key={idx} className="why-won-item">
                        <CheckCircle2 size={16} className="why-won-icon" />
                        <span>{reason}</span>
                      </li>
                    ))
                  ) : (
                    <>
                      <li className="why-won-item">
                        <CheckCircle2 size={16} className="why-won-icon" />
                        <span>Lowest verified price across all competing sellers (₹{formatInr(finalWinner.price)})</span>
                      </li>
                      <li className="why-won-item">
                        <CheckCircle2 size={16} className="why-won-icon" />
                        <span>Delivery in {finalWinner.delivery} directly from {finalWinner.site}</span>
                      </li>
                      <li className="why-won-item">
                        <CheckCircle2 size={16} className="why-won-icon" />
                        <span>Fully satisfies budget and exact product match criteria</span>
                      </li>
                    </>
                  )}
                </ul>
                <div className="data-notice-note">
                  Seller rating: Not provided by seller catalogue API
                </div>
              </div>

              {/* Primary Action Button */}
              <button
                className="winner-cta-btn"
                onClick={() => onSelectDeal(finalWinner)}
                id="purchase-current-winner-btn"
              >
                <span>Purchase Current Winner — ₹{formatInr(finalWinner.price)}</span>
                <ArrowRight size={18} />
              </button>
            </motion.div>
          )}

          {/* Alternative Deal Card (If discovered during bargaining) */}
          {alternative && (
            <motion.div
              className="alternative-deal-card"
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.1 }}
            >
              <div className="alternative-card-header">
                <div className="winner-badges">
                  <span className="badge-alternative">
                    <Sparkles size={12} />
                    BETTER VALUE ALTERNATIVE
                  </span>
                  <span className="badge-seller">{alternative.site}</span>
                  <span className="badge-delivery">
                    <Clock size={12} />
                    {alternative.delivery}
                  </span>
                </div>
              </div>

              <div>
                <h3 className="winner-product-title">
                  {alternative.product_name}
                </h3>
                <div className="winner-pricing-block">
                  <div className="winner-price">
                    <span className="winner-price-symbol">₹</span>
                    {formatInr(alternative.price)}
                  </div>
                  {finalWinner && finalWinner.price > alternative.price && (
                    <span className="winner-savings-pill">
                      <TrendingDown size={14} />
                      Saves ₹{formatInr(finalWinner.price - alternative.price)}
                    </span>
                  )}
                </div>
                {alternative.quantity > 1 && (
                  <div className="quantity-breakdown-row">
                    <span className="quantity-badge">Qty: {alternative.quantity}</span>
                    {alternative.unit_price && (
                      <span className="unit-price-label">
                        ₹{Number(alternative.unit_price).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} / unit
                      </span>
                    )}
                  </div>
                )}
              </div>

              {alternative.why_alternative && (
                <div className="why-won-box" style={{ background: 'transparent' }}>
                  <div className="why-won-title" style={{ color: 'var(--success)' }}>
                    <span>Why this alternative was discovered:</span>
                  </div>
                  <ul className="why-won-list">
                    {alternative.why_alternative.map((reason, idx) => (
                      <li key={idx} className="why-won-item">
                        <CheckCircle2 size={16} style={{ color: 'var(--success)', marginTop: 3, flexShrink: 0 }} />
                        <span>{reason}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <button
                className="alternative-cta-btn"
                onClick={() => onSelectDeal(alternative)}
                id="choose-alternative-btn"
              >
                <span>Choose Alternative — ₹{formatInr(alternative.price)}</span>
                <ArrowRight size={16} />
              </button>
            </motion.div>
          )}
        </div>
      </section>

      {/* ====================================================================
          2. PREVIOUS ROUND WINNERS
          ==================================================================== */}
      {validPreviousWinners.length > 0 && (
        <section className="previous-winners-section">
          <h3 className="section-heading">
            <Clock size={16} style={{ color: 'var(--text-muted)' }} />
            <span>Previous Round Winners</span>
          </h3>

          <div className="previous-winners-grid">
            {validPreviousWinners.map((pw, index) => (
              <div key={index} className="previous-winner-card">
                <span className="round-badge">Round {pw.round}: Initial Selection</span>
                <div className="previous-card-title">{pw.deal?.product_name}</div>
                <div className="previous-card-meta">
                  <span>{pw.deal?.site}</span>
                  <span className="previous-card-price">₹{formatInr(pw.deal?.price)}</span>
                </div>
                <div className="previous-card-delivery">
                  <Clock size={12} style={{ verticalAlign: 'middle', marginRight: 4 }} />
                  {pw.deal?.delivery}
                </div>
                {pw.reason && (
                  <div className="previous-card-reason">
                    {pw.reason}
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>
      )}

      {/* ====================================================================
          3. ALL INITIALLY PROPOSED OPTIONS (COLLAPSIBLE)
          ==================================================================== */}
      {initialOffers.length > 0 && (
        <section className="initial-options-section">
          <button
            className="initial-options-toggle"
            onClick={() => setShowInitialOptions(!showInitialOptions)}
            aria-expanded={showInitialOptions}
            id="toggle-initial-options-btn"
          >
            <div className="toggle-title-group">
              <span>See all originally proposed options</span>
              <span className="count-pill">{initialOffers.length} options</span>
            </div>
            {showInitialOptions ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
          </button>

          <AnimatePresence>
            {showInitialOptions && (
              <motion.div
                className="initial-options-body"
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.3 }}
              >
                <p style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-muted)', margin: 0 }}>
                  These options were collected directly from seller endpoints during Round 1 before bargaining.
                </p>

                <div className="initial-options-grid">
                  {initialOffers.map((option, idx) => (
                    <div
                      key={idx}
                      className={`initial-option-card ${
                        option.isInitialWinner ? 'initial-option-card--winner' : ''
                      }`}
                    >
                      <div className="initial-card-header">
                        <span className="badge-seller">{option.site}</span>
                        {option.isInitialWinner ? (
                          <span className="initial-status-tag initial-status-tag--winner">
                            Won Round 1
                          </span>
                        ) : (
                          <span className="initial-status-tag initial-status-tag--lost">
                            Lost Round 1
                          </span>
                        )}
                      </div>

                      <div className="initial-card-product">{option.product_name}</div>

                      <div className="initial-card-price-row">
                        <div className="initial-card-price">₹{formatInr(option.price)}</div>
                        <div className="initial-card-delivery">
                          <Clock size={12} />
                          {option.delivery}
                        </div>
                      </div>

                      {/* Explanation of Why Option Won or Lost */}
                      {option.why_lost ? (
                        <div className="why-lost-box">
                          <AlertCircle size={14} style={{ flexShrink: 0, marginTop: 2 }} />
                          <span>{option.why_lost}</span>
                        </div>
                      ) : option.isInitialWinner ? (
                        <div className="why-won-initial-box">
                          <CheckCircle2 size={14} style={{ flexShrink: 0, marginTop: 2 }} />
                          <span>Selected in Round 1: lowest price among initial offers.</span>
                        </div>
                      ) : null}

                      {/* Action to select this option directly */}
                      <button
                        className="select-option-btn"
                        onClick={() => onSelectDeal(option)}
                        id={`select-initial-option-${option.site.toLowerCase()}-btn`}
                      >
                        Select this option instead
                      </button>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </section>
      )}
    </div>
  );
}
