import React from 'react';
import { Swords, ArrowRight, Sparkles, TrendingDown, Clock, ShieldCheck, Zap, Layers } from 'lucide-react';

export default function HeroBargainingSection() {
  return (
    <div className="hero-bargaining-container">
      <div className="bargaining-pipeline-grid">
        {/* Step 1: Challenger Dispatch */}
        <div className="bargain-step-card step-dispatch">
          <div className="step-badge">STAGE 1 · CHALLENGE</div>
          <h4 className="step-title">Benchmark Transferred</h4>
          <div className="benchmark-card">
            <span className="bm-label">Amazon Benchmark</span>
            <span className="bm-product">Avatar Whey Protein (2 units)</span>
            <span className="bm-price">₹6,268.10</span>
            <span className="bm-delivery">2-3 days delivery</span>
          </div>
          <div className="step-arrow-out">
            <span>DISPATCHED TO FLIPKART :8002</span>
            <ArrowRight size={16} />
          </div>
        </div>

        {/* Step 2: Flipkart Autonomous Discovery */}
        <div className="bargain-step-card step-discovery">
          <div className="step-badge highlight-amber">STAGE 2 · SELLER ENGINE</div>
          <h4 className="step-title">Catalogue Discovery</h4>
          <div className="concession-box">
            <span className="concession-flag">Avatar Whey @ ₹6,798</span>
            <span className="concession-text">Cannot beat Amazon ₹6,268 on exact item</span>
          </div>
          <div className="discovery-arrow">
            <TrendingDown size={14} />
            <span>AUTONOMOUS CATALOGUE SEARCH</span>
          </div>
          <div className="alternative-discovered-card">
            <div className="alt-tag">VALUE ALTERNATIVE SURFACED</div>
            <span className="alt-title">MuscleBlaze Biozyme Whey</span>
            <div className="alt-pricing">
              <span className="alt-total">₹6,198.00</span>
              <span className="alt-savings">₹70.10 CHEAPER</span>
            </div>
            <div className="alt-perks">
              <span className="perk-chip"><Clock size={12} /> 1-2 Days (FASTER)</span>
              <span className="perk-chip"><ShieldCheck size={12} /> Verified Stock</span>
            </div>
          </div>
        </div>

        {/* Step 3: ORION Buyer Arbitration */}
        <div className="bargain-step-card step-arbitration">
          <div className="step-badge highlight-purple">STAGE 3 · BUYER ARBITRATOR</div>
          <h4 className="step-title">ORION Arbitration</h4>
          <div className="orion-header-row">
            <div className="orion-icon">
              <Zap size={18} />
            </div>
            <div>
              <span className="orion-name">ORION (Buyer Bargaining AI · M3)</span>
              <span className="orion-file">hh/bargaining_ai.py</span>
            </div>
          </div>
          <p className="orion-verdict-note">
            "Flipkart's MuscleBlaze is categorized as <strong className="code-text">alternative_offer</strong>. It is preserved as a high-value alternative without displacing the user's requested brand."
          </p>
          <div className="dual-deal-outcome">
            <div className="dual-card exact-winner">
              <span className="dual-type">EXACT WINNER</span>
              <span className="dual-brand">Avatar Whey (Amazon)</span>
              <span className="dual-price">₹6,268.10</span>
            </div>
            <div className="dual-card alt-winner">
              <span className="dual-type">BETTER VALUE</span>
              <span className="dual-brand">MuscleBlaze (Flipkart)</span>
              <span className="dual-price">₹6,198.00</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
