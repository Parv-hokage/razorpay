import React from 'react';
import { 
  Sparkles, CheckCircle2, ArrowRight, Shield, Swords, 
  Cpu, Wallet, CreditCard, ShoppingBag, ExternalLink, Zap, Clock, TrendingDown, Layers,
  Scale, ArrowDown, Check, AlertTriangle
} from 'lucide-react';
import NetworkTopology from './NetworkTopology';
import HeroAegisSection from './HeroAegisSection';
import HeroBargainingSection from './HeroBargainingSection';

export default function StageViewer({ currentStage, onInspectTech, onNavigateToStore, isTransitioning }) {
  const stageId = currentStage.id;

  return (
    <div className="stage-viewer-container" key={stageId}>
      {/* Stage Header Banner */}
      <div className="stage-top-meta">
        <div className="stage-index-badge">
          <span className="stage-index-num">{currentStage.number}</span>
          <span className="stage-index-total">/ 12</span>
        </div>
        <div className="stage-title-block">
          <div className="stage-actor-row">
            <span className="stage-actor-name">{currentStage.agentName}</span>
            <span className="stage-actor-sep">•</span>
            <span className="stage-actor-role">{currentStage.agentRole}</span>
          </div>
          <h2 className="stage-main-title">{currentStage.subtitle}</h2>
        </div>
        <button className="inspect-tech-btn" onClick={() => onInspectTech(currentStage)}>
          <Cpu size={14} />
          <span>Inspect Architecture</span>
        </button>
      </div>

      {/* Stage Pitch Narrative Box */}
      <div className="pitch-narrative-bar">
        <p className="narrative-text">
          <strong className="narrative-kicker">PITCH HIGHLIGHT: </strong>
          {currentStage.pitchNarrative}
        </p>
      </div>

      {/* Stage Interactive Visual Canvas */}
      <div className="stage-canvas">
        {/* STAGE 1: UNDERSTAND (NOVA) */}
        {stageId === 1 && (
          <div className="stage-grid-two">
            <div className="canvas-card raw-query-card">
              <div className="card-tag">NATURAL LANGUAGE INPUT</div>
              <p className="user-prompt-quote">
                "I need 2 packets of Avatar Whey Protein under ₹7,000 within 2 days"
              </p>
              <div className="prompt-meta-chips">
                <span className="chip">Explicit Quantity: 2</span>
                <span className="chip">Budget Constraint: ₹7,000</span>
                <span className="chip">Speed: 2 Days</span>
              </div>
            </div>

            <div className="canvas-card json-result-card">
              <div className="card-tag highlight-cyan">NOVA STRUCTURED 3-KEY JSON (hh/hh.py)</div>
              <pre className="code-pre-viewer">
{`{
  "product_name": "Avatar Whey Protein",
  "price_range": {
    "min": null,
    "max": 7000
  },
  "preferences": {
    "quantity": 2,
    "max_delivery_days": 2
  }
}`}
              </pre>
            </div>
          </div>
        )}

        {/* STAGE 2: PRIORITIZE (PRISM) */}
        {stageId === 2 && (
          <div className="stage-priorities-centered-wrap">
            <div className="priority-spectrum-card">
              <div className="priority-card-header">
                <span className="card-tag highlight-indigo">PRISM · PRIORITY AI (hh/priorities.py)</span>
                <h3 className="priority-card-title">Dynamic Buyer Importance Spectrum</h3>
              </div>

              <div className="priority-badges-matrix">
                <div className="priority-badge-row high">
                  <span className="p-chip">PRICE</span>
                  <div className="p-bar-wrap">
                    <div className="p-bar fill-high" />
                  </div>
                  <span className="p-val">HIGH (Weight: 1.0)</span>
                </div>

                <div className="priority-badge-row high">
                  <span className="p-chip">DELIVERY SPEED</span>
                  <div className="p-bar-wrap">
                    <div className="p-bar fill-high" />
                  </div>
                  <span className="p-val">HIGH (2 Days Requested)</span>
                </div>

                <div className="priority-badge-row med">
                  <span className="p-chip">AUTHENTICITY</span>
                  <div className="p-bar-wrap">
                    <div className="p-bar fill-med" />
                  </div>
                  <span className="p-val">MEDIUM (Brand Verified)</span>
                </div>
              </div>
            </div>

            <p className="priority-explain-footer">
              PRISM ensures Sanchay evaluates merchant trade-offs based strictly on what THIS buyer prioritizes, rather than default generic formulas.
            </p>
          </div>
        )}

        {/* STAGE 3: CONNECT (NETWORK TOPOLOGY) */}
        {stageId === 3 && (
          <div className="stage-network-full">
            <NetworkTopology activeStageIndex={2} />
          </div>
        )}

        {/* STAGE 4: MERCHANT OFFERS */}
        {stageId === 4 && (
          <div className="stage-grid-two">
            {/* Amazon Offer Card */}
            <div className="canvas-card offer-card amazon-offer">
              <div className="offer-header">
                <span className="merchant-logo amz-logo">Amazon Endpoint (:8001)</span>
                <span className="offer-badge green">BULK DISCOUNT APPLIED</span>
              </div>
              <div className="offer-body">
                <h3 className="offer-product-name">Avatar Whey Protein (2 units)</h3>
                <div className="offer-pricing-grid">
                  <div className="price-item">
                    <span className="price-label">Base Unit Price</span>
                    <span className="price-num">₹3,299.00</span>
                  </div>
                  <div className="price-item">
                    <span className="price-label">Bulk Discount (Qty 2)</span>
                    <span className="price-num highlight-discount">5% OFF</span>
                  </div>
                  <div className="price-item total-item">
                    <span className="price-label">Net Payable Total</span>
                    <span className="price-num highlight-total">₹6,268.10</span>
                  </div>
                </div>
                <div className="offer-meta-row">
                  <span>Delivery: 2-3 days</span>
                  <span>•</span>
                  <span>Stock: Verified Authentic</span>
                </div>
              </div>
            </div>

            {/* Flipkart Offer Card */}
            <div className="canvas-card offer-card flipkart-offer">
              <div className="offer-header">
                <span className="merchant-logo flp-logo">Flipkart Endpoint (:8002)</span>
                <span className="offer-badge grey">STANDARD CATALOGUE</span>
              </div>
              <div className="offer-body">
                <h3 className="offer-product-name">Avatar Whey Protein (2 units)</h3>
                <div className="offer-pricing-grid">
                  <div className="price-item">
                    <span className="price-label">Base Unit Price</span>
                    <span className="price-num">₹3,399.00</span>
                  </div>
                  <div className="price-item">
                    <span className="price-label">Bulk Discount</span>
                    <span className="price-num">None</span>
                  </div>
                  <div className="price-item total-item">
                    <span className="price-label">Net Payable Total</span>
                    <span className="price-num">₹6,798.00</span>
                  </div>
                </div>
                <div className="offer-meta-row">
                  <span>Delivery: 2-3 days</span>
                  <span>•</span>
                  <span>Stock: In Stock</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* STAGE 5: ATLAS DECIDES (DECISION AS HERO) */}
        {stageId === 5 && (
          <div className="stage-atlas-centered-wrap">
            {/* Active AI Connection & Subtitle */}
            <div className="atlas-active-indicator">
              <div className="atlas-pulse-node">
                <span className="atlas-pulse-dot" />
                <Scale size={14} className="atlas-scale-icon" />
                <span className="atlas-badge-title">ATLAS · DECISION AI · M1</span>
                <span className="atlas-code-ref">(hh/decision.py)</span>
              </div>
              <span className="atlas-active-state">ACTIVE ARBITRATION</span>
            </div>

            {/* Candidate Offers Comparison Node */}
            <div className="atlas-candidates-section">
              <div className="atlas-offers-row">
                {/* Amazon Offer Node (ATLAS Pick) */}
                <div className="atlas-offer-card selected">
                  <div className="offer-card-top">
                    <span className="offer-seller-tag amz">AMAZON</span>
                    <span className="offer-status-badge pick">★ ATLAS PICK</span>
                  </div>
                  <div className="offer-price-val">₹6,268.10</div>
                  <div className="offer-specs-line">
                    <span>2–3 days delivery</span>
                    <span className="bullet-sep">•</span>
                    <span className="highlight-saving">5% volume saving</span>
                  </div>
                </div>

                {/* Flow Connector in the middle of offers */}
                <div className="atlas-branch-node">
                  <div className="branch-label">EVALUATION</div>
                  <div className="branch-vs">VS</div>
                </div>

                {/* Flipkart Offer Node (Muted / Higher Price) */}
                <div className="atlas-offer-card muted">
                  <div className="offer-card-top">
                    <span className="offer-seller-tag fk">FLIPKART</span>
                    <span className="offer-status-badge loss">HIGHER PRICE</span>
                  </div>
                  <div className="offer-price-val muted">₹6,798.00</div>
                  <div className="offer-specs-line">
                    <span>2–3 days delivery</span>
                    <span className="bullet-sep">•</span>
                    <span>+₹529.90 diff</span>
                  </div>
                </div>
              </div>

              {/* Connector stem down to Candidate Winner */}
              <div className="atlas-converge-arrow">
                <ArrowDown size={15} className="converge-icon" />
              </div>
            </div>

            {/* Hero Candidate Winner Proposal Card */}
            <div className="atlas-winner-hero-card">
              <div className="winner-top-banner">
                <span className="winner-pre-title">CANDIDATE WINNER PROPOSAL</span>
                <span className="winner-status-tag">CANDIDATE WINNER</span>
              </div>

              <div className="winner-headline-group">
                <span className="winner-merchant-label">AMAZON</span>
                <div className="winner-price-hero">₹6,268.10</div>
              </div>

              {/* Rationale Pillars */}
              <div className="winner-rationale-row">
                <div className="rationale-pill">
                  <Check size={13} className="rationale-check" />
                  <span>High price priority satisfied</span>
                </div>
                <div className="rationale-pill">
                  <Check size={13} className="rationale-check" />
                  <span>5% volume saving</span>
                </div>
                <div className="rationale-pill">
                  <Check size={13} className="rationale-check" />
                  <span>2–3 day delivery</span>
                </div>
              </div>
            </div>

            {/* Architectural Handoff: Awaiting Independent AEGIS Audit */}
            <div className="atlas-handoff-banner">
              <AlertTriangle size={14} className="handoff-alert-icon" />
              <div className="handoff-text-wrap">
                <strong className="handoff-strong">AWAITING INDEPENDENT AEGIS AUDIT</strong>
                <span className="handoff-sub">— Proposal pending mathematical & payload audit in Step 06 prior to payment authorization.</span>
              </div>
            </div>
          </div>
        )}

        {/* STAGE 6: ⭐ AEGIS JUDGES (HERO MOMENT 2) */}
        {stageId === 6 && (
          <HeroAegisSection stageData={currentStage} />
        )}

        {/* STAGE 7: TOURNAMENT BEGINS (CINEMATIC CHALLENGE FLOW) */}
        {stageId === 7 && (
          <div className="stage-tournament-centered-wrap">
            {/* Top Header / Kicker */}
            <div className="tournament-header-bar">
              <div className="tournament-kicker-pill">
                <Swords size={13} className="tournament-kicker-icon" />
                <span>MULTI-CHALLENGER TOURNAMENT · ROUND 2</span>
              </div>
              <div className="tournament-extensible-tag">
                <span>SEQUENTIAL ESCALATION PROTOCOL</span>
              </div>
            </div>

            {/* Main Tournament Arena: Amazon vs Flipkart via Sanchay Transfer */}
            <div className="tournament-arena-card">
              <div className="tournament-nodes-grid">
                {/* Left: Round 1 Winner (Amazon) */}
                <div className="tournament-node amz-winner-node">
                  <div className="node-badge-row">
                    <span className="node-crown-tag amz">ROUND 1 WINNER</span>
                    <span className="node-benchmark-label">BENCHMARK</span>
                  </div>
                  <div className="node-entity-name amz">AMAZON</div>
                  <div className="node-price-hero amz">₹6,268.10</div>
                  <div className="node-specs-sub">
                    <span>2–3 days delivery</span>
                    <span className="bullet-sep">•</span>
                    <span className="highlight-saving">5% bulk saving</span>
                  </div>
                </div>

                {/* Center: Sanchay Benchmark Transfer Hub */}
                <div className="tournament-transfer-hub">
                  <div className="transfer-wire-line amz-to-hub" />
                  
                  <div className="transfer-action-box">
                    <div className="transfer-label-pill">BENCHMARK TRANSFERRED</div>
                    <div className="transfer-challenge-quote">
                      "Can you beat ₹6,268.10?"
                    </div>
                    <div className="transfer-live-status">
                      <span className="flp-pulse-dot" />
                      <span>EVALUATING COUNTER-OFFER...</span>
                    </div>
                  </div>

                  <div className="transfer-wire-line hub-to-flp" />
                </div>

                {/* Right: Challenger (Flipkart) */}
                <div className="tournament-node flp-challenger-node">
                  <div className="node-badge-row">
                    <span className="node-crown-tag flp">CHALLENGER</span>
                    <span className="node-challenger-status">COUNTER REQUIRED</span>
                  </div>
                  <div className="node-entity-name flp">FLIPKART AI</div>
                  <div className="node-price-hero flp-muted">
                    ₹6,798.00
                    <span className="node-prior-label">(Round 1 Price)</span>
                  </div>
                  <div className="node-specs-sub">
                    <span>Target: Beat ₹6,268.10</span>
                    <span className="bullet-sep">•</span>
                    <span className="highlight-pending">Negotiating...</span>
                  </div>
                </div>
              </div>

              {/* Faint extensible indicator for more challengers */}
              <div className="tournament-continuation-hint">
                <span>Amazon Benchmark</span>
                <ArrowRight size={12} className="hint-arrow" />
                <span className="hint-active">Flipkart (:8002)</span>
                <ArrowRight size={12} className="hint-arrow faint" />
                <span className="hint-faint">Next Merchant in Registry →</span>
              </div>
            </div>

            {/* Technical Trace Metadata Row */}
            <div className="tournament-tech-meta-row">
              <div className="tech-meta-item">
                <span className="tech-meta-label">DISPATCH PROTOCOL</span>
                <span className="tech-meta-val">POST :8002/flipkart/negotiate</span>
              </div>
              <div className="tech-meta-item">
                <span className="tech-meta-label">BENCHMARK PAYLOAD</span>
                <span className="tech-meta-val mono">winner_offer + original_requirement</span>
              </div>
              <div className="tech-meta-item">
                <span className="tech-meta-label">ORCHESTRATOR</span>
                <span className="tech-meta-val">Tournament (hh/tournament.py)</span>
              </div>
            </div>
          </div>
        )}

        {/* STAGE 8: ⭐ BARGAINING (HERO MOMENT 3) */}
        {stageId === 8 && (
          <HeroBargainingSection />
        )}

        {/* STAGE 9: ⭐ ORION ARBITRATION (USER INTENT PROTECTED) */}
        {stageId === 9 && (
          <div className="stage-orion-centered-wrap">
            {/* Active AI Eyebrow Banner */}
            <div className="orion-active-indicator">
              <div className="orion-pulse-node">
                <span className="orion-pulse-dot" />
                <Zap size={14} className="orion-zap-icon" />
                <span className="orion-badge-title">ORION · BUYER ARBITRATION</span>
                <span className="orion-code-ref">(hh/bargaining_ai.py)</span>
              </div>
              <span className="orion-active-state">ACTIVE ARBITRATION</span>
            </div>

            {/* Orion Dual-Branch Bridge Header */}
            <div className="orion-bridge-header">
              <div className="bridge-tag">AUTONOMOUS INTENT SAFEGUARD</div>
              <div className="bridge-subline">Orion refuses silent substitution — evaluating and preserving both verified options</div>
            </div>

            {/* The Two Hero Offers Side-by-Side */}
            <div className="orion-deals-grid">
              {/* Left Offer: Exact Requested Winner (Amazon) */}
              <div className="orion-offer-card exact-match-card">
                <div className="deal-status-row">
                  <span className="deal-badge exact">EXACT WINNER</span>
                  <span className="deal-role-tag amz">Amazon</span>
                </div>
                
                <h4 className="deal-product-title">Avatar Whey Protein</h4>
                <div className="deal-price-hero amz">₹6,268.10</div>
                
                <div className="deal-specs-list">
                  <div className="deal-spec-item">
                    <Check size={12} className="spec-check-icon amz" />
                    <span>2 units · 2–3 days delivery</span>
                  </div>
                  <div className="deal-spec-item">
                    <Check size={12} className="spec-check-icon amz" />
                    <span>Official Brand Verified</span>
                  </div>
                </div>

                <div className="deal-footer-chip amz">
                  <span>ORIGINAL USER INTENT</span>
                </div>
              </div>

              {/* Right Offer: Better-Value Alternative (Flipkart) */}
              <div className="orion-offer-card alt-offer-card">
                <div className="deal-status-row">
                  <span className="deal-badge alt">BETTER VALUE ALTERNATIVE</span>
                  <span className="deal-role-tag flp">Flipkart</span>
                </div>

                <h4 className="deal-product-title">MuscleBlaze Biozyme Whey</h4>
                <div className="deal-price-hero flp">₹6,198.00</div>

                <div className="deal-specs-list">
                  <div className="deal-spec-item">
                    <Check size={12} className="spec-check-icon flp" />
                    <span>2 units · 1–2 days delivery</span>
                  </div>
                  <div className="deal-spec-item">
                    <Check size={12} className="spec-check-icon flp" />
                    <span className="highlight-green-saving">Saves ₹70.10 net total</span>
                  </div>
                </div>

                <div className="deal-footer-chip flp">
                  <span>SURFACED SEPARATELY</span>
                </div>
              </div>
            </div>

            {/* Central Decision Verdict: User Intent Protected */}
            <div className="orion-verdict-banner">
              <div className="verdict-lead-row">
                <div className="verdict-icon-wrap">
                  <Shield size={16} className="verdict-shield" />
                </div>
                <div className="verdict-text-block">
                  <span className="verdict-pre-tag">ORION ARBITRATION VERDICT</span>
                  <h3 className="verdict-main-title">USER INTENT PROTECTED · BOTH DEALS PRESERVED</h3>
                  <p className="verdict-desc">
                    Exact requested product preserved as primary. Cheaper competitor alternative surfaced separately with zero silent replacement.
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* STAGE 10: AUTHORIZATION (TRIPLE GATE) */}
        {stageId === 10 && (
          <div className="stage-gates-container">
            <div className="gates-header">
              <span className="gates-kicker">TRIPLE-GATE ARCHITECTURE (hh/authorization.py)</span>
              <h3 className="gates-title">Autonomous Execution Authorization</h3>
            </div>

            <div className="three-gates-grid">
              {/* Gate 1 */}
              <div className="gate-box passed">
                <div className="gate-num">GATE 01</div>
                <h4 className="gate-name">Hard Constraints</h4>
                <div className="gate-rule">Price ₹6,268 &lt;= Max ₹7,000</div>
                <div className="gate-rule">Delivery 2-3 days &lt;= 2 days</div>
                <div className="gate-status-pill pass">
                  <CheckCircle2 size={14} />
                  <span>CONSTRAINTS SATISFIED</span>
                </div>
              </div>

              {/* Gate 2 */}
              <div className="gate-box passed">
                <div className="gate-num">GATE 02</div>
                <h4 className="gate-name">Semantic Match LLM</h4>
                <div className="gate-rule">Requested: "Avatar Whey Protein"</div>
                <div className="gate-rule">Offered: "Avatar Whey Protein"</div>
                <div className="gate-status-pill pass">
                  <CheckCircle2 size={14} />
                  <span>SEMANTIC_MATCH</span>
                </div>
              </div>

              {/* Gate 3 */}
              <div className="gate-box passed">
                <div className="gate-num">GATE 03</div>
                <h4 className="gate-name">Sanchay Credits Gate</h4>
                <div className="gate-rule">Available: ₹7,000.00</div>
                <div className="gate-rule">Required Total: ₹6,268.10</div>
                <div className="gate-status-pill pass">
                  <CheckCircle2 size={14} />
                  <span>CREDITS AUDITED & CLEARED</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* STAGE 11: AUTONOMOUS EXECUTION (TRANSACTION AS HERO) */}
        {stageId === 11 && (
          <div className="stage-execute-centered-wrap">
            {/* Top Eyebrow / Flow Header */}
            <div className="execute-header-bar">
              <div className="execute-kicker-pill">
                <CreditCard size={13} className="execute-kicker-icon" />
                <span>HEADLESS AUTONOMOUS SETTLEMENT</span>
              </div>
              <div className="execute-protocol-tag">
                <span>VERIFIED TRANSACTION EXECUTION</span>
              </div>
            </div>

            {/* Center Execution Card: The Climax Deal & Order Confirmation */}
            <div className="execute-main-card">
              {/* Transaction Amount Hero */}
              <div className="execute-hero-header">
                <span className="execute-pre-tag">VERIFIED SETTLED AMOUNT</span>
                <div className="execute-price-hero">₹6,268.10</div>
                <div className="execute-sub-pill">
                  <CheckCircle2 size={13} className="execute-verified-icon" />
                  <span>AUTONOMOUS EXECUTION COMPLETED</span>
                </div>
              </div>

              {/* Execution Sequence Flow */}
              <div className="execute-sequence-row">
                {/* Node 1: Merchant Dispatch */}
                <div className="seq-node">
                  <span className="seq-label">DISPATCHED TO</span>
                  <span className="seq-val merchant">Amazon (:8001)</span>
                  <span className="seq-sub">Avatar Whey (2 units)</span>
                </div>

                <div className="seq-arrow">→</div>

                {/* Node 2: Confirmed Real Order */}
                <div className="seq-node confirmed-order">
                  <div className="order-confirmed-badge">
                    <CheckCircle2 size={12} />
                    <span>ORDER CONFIRMED</span>
                  </div>
                  <span className="order-id-hero">ORD-AMZ-6268</span>
                  <span className="seq-sub">Real Merchant Receipt</span>
                </div>

                <div className="seq-arrow">→</div>

                {/* Node 3: Sanchay Wallet Settlement */}
                <div className="seq-node wallet-settled">
                  <span className="seq-label">WALLET DEBIT</span>
                  <span className="seq-val debit">− ₹6,268.10</span>
                  <div className="wallet-balance-line">
                    <span>Balance: </span>
                    <strong className="balance-highlight">₹731.90</strong>
                  </div>
                </div>
              </div>

              {/* Wallet Ledger Mini-Pill Table */}
              <div className="execute-wallet-strip">
                <div className="wallet-strip-item">
                  <span className="ws-label">PREVIOUS BALANCE</span>
                  <span className="ws-val">₹7,000.00</span>
                </div>
                <span className="ws-divider">•</span>
                <div className="wallet-strip-item">
                  <span className="ws-label">TRANSACTION</span>
                  <span className="ws-val debit">− ₹6,268.10</span>
                </div>
                <span className="ws-divider">•</span>
                <div className="wallet-strip-item">
                  <span className="ws-label">UPDATED BALANCE</span>
                  <span className="ws-val highlight">₹731.90</span>
                </div>
                <span className="ws-divider">•</span>
                <div className="wallet-strip-item">
                  <span className="ws-label">STATUS</span>
                  <span className="ws-val settled">SETTLED</span>
                </div>
              </div>
            </div>

            {/* Secondary Technical Metadata */}
            <div className="execute-tech-footer">
              <div className="tech-footer-item">
                <span className="tech-footer-label">GATEWAY MODE</span>
                <span className="tech-footer-val">DemoAutoPay · Headless Autonomous</span>
              </div>
              <div className="tech-footer-item">
                <span className="tech-footer-label">ORDER ID</span>
                <span className="tech-footer-val mono">ORD-AMZ-6268</span>
              </div>
              <div className="tech-footer-item">
                <span className="tech-footer-label">SETTLEMENT POLICY</span>
                <span className="tech-footer-val">Deducted only upon verified order success</span>
              </div>
            </div>
          </div>
        )}

        {/* STAGE 12: COMPLETE */}
        {stageId === 12 && (
          <div className="stage-complete-hero">
            <div className="climax-trophy-badge">
              <Sparkles size={32} className="climax-sparkle" />
            </div>

            <h1 className="climax-slogan">
              ONE BUYER. MULTIPLE AIs. INDEPENDENT MERCHANTS. ADVERSARIAL JUDGING. AUTONOMOUS BARGAINING. ONE EXECUTED DEAL.
            </h1>

            <div className="climax-checklist-row">
              <div className="climax-pill"><span>UNDERSTOOD</span> <CheckCircle2 size={16} /></div>
              <div className="climax-pill"><span>PRIORITIZED</span> <CheckCircle2 size={16} /></div>
              <div className="climax-pill"><span>COMPARED</span> <CheckCircle2 size={16} /></div>
              <div className="climax-pill highlight-pill"><span>JUDGED</span> <CheckCircle2 size={16} /></div>
              <div className="climax-pill highlight-pill"><span>NEGOTIATED</span> <CheckCircle2 size={16} /></div>
              <div className="climax-pill"><span>AUTHORIZED</span> <CheckCircle2 size={16} /></div>
              <div className="climax-pill"><span>EXECUTED</span> <CheckCircle2 size={16} /></div>
            </div>

            <p className="climax-sub">
              Sanchay is not a chatbot with web search. It is an end-to-end multi-agent commerce protocol operating across autonomous merchant endpoints.
            </p>

            {/* Final Presentation Conclusion CTA */}
            {onNavigateToStore && (
              <div className="climax-cta-container">
                <span className="climax-cta-label">EXPERIENCE SANCHAY</span>
                <button 
                  className={`climax-store-cta ${isTransitioning ? 'transitioning' : ''}`}
                  onClick={onNavigateToStore}
                  disabled={isTransitioning}
                  title="Experience Consumer Store"
                >
                  <span className="cta-text">TAKE ME TO STORE</span>
                  <ArrowRight size={17} className="cta-arrow" />
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
