import React from 'react';

export function Slide01_Decide() {
  return (
    <div className="slide-content template-hero-statement">
      <div className="hero-kicker-pill">THE NEW PARADIGM</div>
      
      <h1 className="hero-giant-statement">
        AI IS CHANGING<br />
        <span className="statement-highlight">HOW WE DECIDE.</span>
      </h1>

      <div className="hero-simple-flow">
        <span className="flow-step">YOU</span>
        <span className="flow-arrow">→</span>
        <span className="flow-step">AI</span>
        <span className="flow-arrow">→</span>
        <span className="flow-step">SEARCH</span>
        <span className="flow-arrow">→</span>
        <span className="flow-step">COMPARE</span>
        <span className="flow-arrow">→</span>
        <span className="flow-step active">RECOMMEND</span>
      </div>
    </div>
  );
}

export function Slide02_Recommend() {
  return (
    <div className="slide-content template-recommend">
      <div className="hero-kicker-pill">CURRENT REALITY</div>

      <div className="recommend-layout">
        <div className="user-request-bubble">
          <span className="bubble-label">USER REQUEST</span>
          <p className="bubble-quote">"I need a good whey protein under ₹3,500."</p>
        </div>

        <div className="recommend-arrow-down">
          <span className="arrow-line" />
          <span className="arrow-badge">AI UNDERSTANDS · SEARCHES · COMPARES</span>
          <span className="arrow-line" />
        </div>

        <div className="recommend-cards-row">
          <div className="minimal-rec-card">
            <span className="rec-rank">#1 RECOMMENDED</span>
            <h3 className="rec-name">Avatar Whey Protein</h3>
            <span className="rec-price">₹3,299</span>
            <p className="rec-detail">High protein ratio · Verified authenticity</p>
          </div>

          <div className="minimal-rec-card muted">
            <span className="rec-rank">ALTERNATIVE</span>
            <h3 className="rec-name">MuscleBlaze Biozyme</h3>
            <span className="rec-price">₹3,099</span>
            <p className="rec-detail">Faster delivery · Good value</p>
          </div>
        </div>

        <div className="bottom-subtle-statement">
          <span>AI → RECOMMENDATION</span>
        </div>
      </div>
    </div>
  );
}

export function Slide03_Gap() {
  return (
    <div className="slide-content template-gap">
      <div className="hero-kicker-pill alert-pill">THE MISSING LINK</div>

      <div className="gap-dialogue-row">
        <div className="dialogue-card ai-card">
          <span className="dialogue-speaker">AI ASSISTANT</span>
          <p className="dialogue-quote">"Here is what you should buy."</p>
        </div>

        <div className="dialogue-divider">
          <span className="divider-dash" />
        </div>

        <div className="dialogue-card user-card">
          <span className="dialogue-speaker">YOU (THE HUMAN)</span>
          <p className="dialogue-quote">"Now I still have to go buy it."</p>
        </div>
      </div>

      <div className="friction-journey-track">
        <div className="journey-step done">AI</div>
        <span className="journey-sep">→</span>
        <div className="journey-step friction">WEBSITE</div>
        <span className="journey-sep">→</span>
        <div className="journey-step friction">SEARCH</div>
        <span className="journey-sep">→</span>
        <div className="journey-step friction">SELLER</div>
        <span className="journey-sep">→</span>
        <div className="journey-step friction">DELIVERY</div>
        <span className="journey-sep">→</span>
        <div className="journey-step friction">COUPONS</div>
        <span className="journey-sep">→</span>
        <div className="journey-step friction">CHECKOUT</div>
      </div>

      <div className="gap-boundary-barrier">
        <div className="barrier-line" />
        <h2 className="barrier-statement">THE AI STOPS HERE.</h2>
        <div className="barrier-line" />
      </div>
    </div>
  );
}

export function Slide04_Question() {
  return (
    <div className="slide-content template-question">
      <div className="pause-moment-kicker">A FUNDAMENTAL QUESTION</div>
      
      <h1 className="question-giant-statement">
        WHY SHOULD AI<br />
        STOP AT A<br />
        <span className="statement-highlight">RECOMMENDATION?</span>
      </h1>
    </div>
  );
}

export function Slide05_TalkToSeller() {
  return (
    <div className="slide-content template-webdriver">
      <div className="hero-kicker-pill highlight-cyan">AI OPERATING THE EXISTING WEB</div>

      <h1 className="webdriver-title">WHAT DOES A WEB-DRIVING AGENT ACTUALLY DO?</h1>

      {/* Clean Minimalist Keynote Flow */}
      <div className="webdriver-flow-wrap">
        {/* Tier 1: User's AI */}
        <div className="webdriver-tier">
          <div className="webdriver-node-pill user-node">
            <span className="node-kicker">INTENT</span>
            <span className="node-main">YOUR AI</span>
          </div>
        </div>

        <div className="webdriver-flow-connector">
          <span className="connector-arrow">↓</span>
        </div>

        {/* Tier 2: Web-Driving Agent */}
        <div className="webdriver-tier">
          <div className="webdriver-node-pill agent-node">
            <span className="node-kicker">AUTOMATION</span>
            <span className="node-main">WEB-DRIVING AGENT</span>
          </div>
        </div>

        <div className="webdriver-flow-connector">
          <span className="connector-arrow">↓</span>
        </div>

        {/* Tier 3: AI operating a conventional website */}
        <div className="webdriver-browser-card">
          <div className="browser-card-topbar">
            <div className="browser-window-dots">
              <span className="dot dot-red" />
              <span className="dot dot-amber" />
              <span className="dot dot-green" />
            </div>
            <div className="browser-address-pill">
              <span className="address-lock">🔒</span>
              <span className="address-url">existing-ecommerce-website.com</span>
            </div>
            <span className="browser-context-label">CONVENTIONAL WEBSITE</span>
          </div>

          <div className="browser-action-sequence">
            <div className="browser-action-node">
              <span className="action-step-num">01</span>
              <span className="action-step-name">OPEN WEBSITE</span>
            </div>
            <span className="action-sequence-arrow">→</span>

            <div className="browser-action-node">
              <span className="action-step-num">02</span>
              <span className="action-step-name">SEARCH</span>
            </div>
            <span className="action-sequence-arrow">→</span>

            <div className="browser-action-node">
              <span className="action-step-num">03</span>
              <span className="action-step-name">READ PRODUCT PAGE</span>
            </div>
            <span className="action-sequence-arrow">→</span>

            <div className="browser-action-node">
              <span className="action-step-num">04</span>
              <span className="action-step-name">ADD TO CART</span>
            </div>
            <span className="action-sequence-arrow">→</span>

            <div className="browser-action-node action-node-accent">
              <span className="action-step-num">05</span>
              <span className="action-step-name">CHECKOUT</span>
            </div>
          </div>
        </div>
      </div>

      {/* Strong statement underneath */}
      <div className="webdriver-statement-block">
        <h2 className="webdriver-primary-statement">IT OPERATES THE WEBSITE.</h2>
        <p className="webdriver-secondary-statement">It doesn’t change the way commerce happens.</p>
      </div>

      {/* Subtle transition cue leading to direct protocol */}
      <div className="webdriver-transition-cue">
        <span className="transition-cue-text">SO WHAT IF AI COULD TALK TO THE SELLER DIRECTLY?</span>
      </div>
    </div>
  );
}

export const Slide05_WebDriverAgent = Slide05_TalkToSeller;

export function Slide06_VirtualMarket() {
  return (
    <div className="slide-content template-virtual-market">
      <div className="hero-kicker-pill">NEW COMMERCE ARCHITECTURE</div>

      <h1 className="market-title">THE VIRTUAL MARKETPLACE</h1>
      <p className="market-desc">
        Not an app where you browse. An autonomous network where buyer agents query authentic seller nodes in real time.
      </p>

      <div className="market-constellation-graphic">
        <div className="market-center-node">
          <span className="center-tag">BUYER INTENT</span>
          <span className="center-title">YOUR AI</span>
        </div>

        <div className="market-rays">
          <div className="ray ray-left" />
          <div className="ray ray-center" />
          <div className="ray ray-right" />
        </div>

        <div className="market-seller-nodes">
          <div className="seller-node">
            <span className="seller-badge">AMAZON :8001</span>
            <span className="seller-title">Amazon Seller Node</span>
            <span className="seller-meta">Service-First Engine</span>
          </div>

          <div className="seller-node">
            <span className="seller-badge">FLIPKART :8002</span>
            <span className="seller-title">Flipkart Seller Node</span>
            <span className="seller-meta">Value-First Engine</span>
          </div>

          <div className="seller-node prospective">
            <span className="seller-badge">MERCHANT NODE</span>
            <span className="seller-title">Brand Direct Node</span>
            <span className="seller-meta">Autonomous Inventory</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export function Slide07_Conversation() {
  return (
    <div className="slide-content template-conversation">
      <div className="hero-kicker-pill">AI-TO-AI DIALOGUE</div>

      <h2 className="convo-title">Shopping Becomes a Conversation</h2>

      <div className="conversation-thread">
        <div className="convo-bubble buyer-bubble">
          <div className="bubble-meta">
            <span className="sender-tag buyer">BUYER AI</span>
            <span className="time-tag">INTENT</span>
          </div>
          <p className="bubble-text">"I need 2 packets of Avatar Whey Protein under ₹3,500."</p>
        </div>

        <div className="convo-bubble seller-bubble">
          <div className="bubble-meta">
            <span className="sender-tag seller">SELLER AI</span>
            <span className="time-tag">QUOTE</span>
          </div>
          <p className="bubble-text">"I can offer the authentic product at ₹3,299 per unit."</p>
        </div>

        <div className="convo-bubble buyer-bubble">
          <div className="bubble-meta">
            <span className="sender-tag buyer">BUYER AI</span>
            <span className="time-tag">CHALLENGE</span>
          </div>
          <p className="bubble-text">"Can you do better for quantity 2 within 2 days?"</p>
        </div>

        <div className="convo-bubble seller-bubble highlight-deal">
          <div className="bubble-meta">
            <span className="sender-tag seller">SELLER AI</span>
            <span className="time-tag">CONCESSION</span>
          </div>
          <p className="bubble-text">"I can apply a 5% bulk volume discount: ₹6,268.10 total."</p>
        </div>
      </div>

      <div className="convo-kicker-bottom">
        <span>AI-TO-AI CONVERSATION · NOT SCRAPING</span>
      </div>
    </div>
  );
}

export function Slide08_SalesChannel() {
  return (
    <div className="slide-content template-sales-channel">
      <div className="hero-kicker-pill highlight-gold">MERCHANT ADVANTAGE</div>

      <h1 className="pillars-heading">A NEW AI-POWERED<br />SALES CHANNEL</h1>

      <div className="three-pillars-grid">
        <div className="pillar-card">
          <div className="pillar-num">01</div>
          <h3 className="pillar-title">DIRECT</h3>
          <p className="pillar-text">
            Reach high-intent customers at the exact moment of purchase decision, natively through AI.
          </p>
        </div>

        <div className="pillar-card">
          <div className="pillar-num">02</div>
          <h3 className="pillar-title">DYNAMIC</h3>
          <p className="pillar-text">
            Offer real-time volume discounts, delivery incentives, and inventory clearance without static website limitations.
          </p>
        </div>

        <div className="pillar-card">
          <div className="pillar-num">03</div>
          <h3 className="pillar-title">STRATEGIC</h3>
          <p className="pillar-text">
            The business controls its own seller AI, preserving margins, catalog rules, and brand policies.
          </p>
        </div>
      </div>
    </div>
  );
}

export function Slide09_NegotiationHero() {
  return (
    <div className="slide-content template-negotiation-hero">
      <div className="hero-kicker-pill highlight-cyan">THE LEAP</div>

      <h1 className="hero-giant-statement">
        AI DOESN'T JUST BROWSE.<br />
        <span className="statement-highlight-gold">AI NEGOTIATES.</span>
      </h1>

      <div className="negotiation-visual-duo">
        <div className="neg-card static-view">
          <span className="neg-card-type">TRADITIONAL E-COMMERCE</span>
          <div className="neg-price-static">₹3,299</div>
          <span className="neg-label">Static Take-It-Or-Leave-It Price Tag</span>
        </div>

        <div className="neg-arrow-trans">
          <span>VS</span>
        </div>

        <div className="neg-card active-view">
          <span className="neg-card-type">SANCHAY AUTONOMOUS NEGOTIATION</span>
          <div className="neg-price-active">
            <span className="price-struck">₹6,598</span>
            <span className="price-fresh">₹6,268.10</span>
          </div>
          <span className="neg-badge-win">5% BULK CONCESSION WON BY AI</span>
        </div>
      </div>
    </div>
  );
}

export function Slide10_WinWin() {
  return (
    <div className="slide-content template-win-win">
      <div className="hero-kicker-pill">ECONOMIC ALIGNMENT</div>

      <div className="split-win-container">
        {/* Left Side: Buyer */}
        <div className="win-column buyer-win">
          <h3 className="win-header">FOR THE BUYER</h3>
          <ul className="win-list">
            <li><span className="bullet">✦</span> Better negotiated deals & bulk savings</li>
            <li><span className="bullet">✦</span> Personalized criteria (speed vs price)</li>
            <li><span className="bullet">✦</span> Zero hours wasted tab-hopping</li>
            <li><span className="bullet">✦</span> <strong>AI negotiates on your behalf</strong></li>
          </ul>
        </div>

        {/* Center Convergence */}
        <div className="win-center-junction">
          <div className="junction-core">
            <span className="core-brand-badge">S</span>
            <span className="core-brand-name">SANCHAY</span>
          </div>
        </div>

        {/* Right Side: Business */}
        <div className="win-column business-win">
          <h3 className="win-header">FOR THE BUSINESS</h3>
          <ul className="win-list">
            <li><span className="bullet">✦</span> Higher conversion of high-intent buyers</li>
            <li><span className="bullet">✦</span> Direct programmatic AI sales channel</li>
            <li><span className="bullet">✦</span> Dynamic volume pricing flexibility</li>
            <li><span className="bullet">✦</span> <strong>AI sells 24/7 with zero human friction</strong></li>
          </ul>
        </div>
      </div>

      <div className="win-footer-statement">
        <h2>BOTH SIDES GET VALUE.</h2>
      </div>
    </div>
  );
}

export function Slide11_InfrastructureVision() {
  return (
    <div className="slide-content template-infrastructure-vision">
      <div className="hero-kicker-pill highlight-gold">OUR VISION · INFRASTRUCTURE SCALING</div>

      <h1 className="vision-heading">
        FROM PAYMENT INFRASTRUCTURE<br />
        <span className="statement-highlight">TO COMMERCE INFRASTRUCTURE</span>
      </h1>

      <div className="vision-layout-grid">
        {/* Left: Elegant Vertical Protocol to Settlement Flow */}
        <div className="vision-flow-card">
          <div className="flow-vertical vision-flow">
            <span className="node">SELLER AI</span>
            <span className="flow-v-arr gold">↕</span>
            <span className="node bold-node highlight-protocol">SANCHAY PROTOCOL</span>
            <span className="flow-v-arr gold">↕</span>
            <span className="node">BUYER AI</span>
            <span className="flow-v-arr solid-arr">↓</span>
            <span className="node bold-node highlight-deal">NEGOTIATED DEAL</span>
            <span className="flow-v-arr solid-arr">↓</span>
            <span className="node">PAYMENT + SETTLEMENT</span>
            <span className="flow-v-arr solid-arr">↓</span>
            <span className="node bold-node highlight-razorpay">RAZORPAY</span>
          </div>
        </div>

        {/* Right: Three Minimal Value Points */}
        <div className="vision-three-points">
          <div className="vision-point-item">
            <div className="v-point-num">01</div>
            <div className="v-point-text">
              <h4 className="v-point-title">ENDPOINT INFRASTRUCTURE</h4>
              <p className="v-point-desc">Connect seller AI agents to the network.</p>
            </div>
          </div>

          <div className="vision-point-item">
            <div className="v-point-num">02</div>
            <div className="v-point-text">
              <h4 className="v-point-title">PAYMENT &amp; SETTLEMENT</h4>
              <p className="v-point-desc">Handle autonomous wallet, payment, and instant settlement.</p>
            </div>
          </div>

          <div className="vision-point-item">
            <div className="v-point-num">03</div>
            <div className="v-point-text">
              <h4 className="v-point-title">MONETIZATION</h4>
              <p className="v-point-desc">Small fee per completed transaction.</p>
            </div>
          </div>
        </div>
      </div>

      <div className="vision-footer-note">
        <span>POTENTIAL INFRASTRUCTURE MODEL · PROTOCOL SITS ABOVE PAYMENT SETTLEMENT</span>
      </div>
    </div>
  );
}

export function Slide12_BrowserVsSanchay() {
  return (
    <div className="slide-content template-contrast">
      <div className="hero-kicker-pill highlight-cyan">ARCHITECTURAL DISTINCTION</div>

      <h2 className="contrast-title">Two Radically Different Approaches</h2>

      <div className="contrast-grid">
        {/* Approach A: Browser Agent */}
        <div className="contrast-side legacy-side">
          <span className="side-tag">TODAY'S BROWSER AGENT</span>
          <h4 className="side-headline">Automating Yesterday's Websites</h4>
          
          <div className="flow-vertical">
            <span className="node">AI AGENT</span>
            <span className="flow-v-arr">↓</span>
            <span className="node">WEBSITE DOM</span>
            <span className="flow-v-arr">↓</span>
            <span className="node">CLICK BUTTONS</span>
            <span className="flow-v-arr">↓</span>
            <span className="node">SCRAPE HTML</span>
            <span className="flow-v-arr">↓</span>
            <span className="node">FILL FORMS</span>
          </div>

          <span className="side-footer-sub">Brittle · Slow · Legacy UI Bound</span>
        </div>

        {/* Approach B: Sanchay Protocol */}
        <div className="contrast-side sanchay-side">
          <span className="side-tag highlight-gold">THE SANCHAY PARADIGM</span>
          <h4 className="side-headline">Native Machine-to-Machine Commerce</h4>

          <div className="flow-vertical highlight">
            <span className="node bold-node">BUYER AI</span>
            <span className="flow-v-arr gold">↕</span>
            <span className="node bold-node">SELLER AI</span>
            <span className="flow-v-arr gold">↕</span>
            <span className="node bold-node">AUTONOMOUS NEGOTIATE</span>
            <span className="flow-v-arr gold">↕</span>
            <span className="node bold-node">VERIFIED DEAL & EXECUTION</span>
          </div>

          <span className="side-footer-sub gold-sub">Direct API · Dynamic Pricing · Instant Settlement</span>
        </div>
      </div>

      <div className="contrast-punchline">
        <h3>FROM OPERATING WEBSITES TO PARTICIPATING IN COMMERCE</h3>
      </div>
    </div>
  );
}

// Backward-compatible alias
export const Slide11_BrowserVsSanchay = Slide12_BrowserVsSanchay;

export function Slide13_Transformation({ onLaunchArchitecture }) {
  return (
    <div className="slide-content template-final-transformation">
      <div className="transformation-lead">
        <span className="lead-from">FROM</span>
        <span className="lead-text">AI RECOMMENDATION</span>
      </div>

      <div className="lead-transform-arrow">↓</div>

      <div className="transformation-hero">
        <span className="lead-to">TO</span>
        <h1 className="hero-transform-statement">AI NEGOTIATION</h1>
      </div>

      <div className="pipeline-chips-row">
        <span className="pipe-chip">UNDERSTAND</span>
        <span className="pipe-sep">→</span>
        <span className="pipe-chip">CONNECT</span>
        <span className="pipe-sep">→</span>
        <span className="pipe-chip gold-chip">NEGOTIATE</span>
        <span className="pipe-sep">→</span>
        <span className="pipe-chip">EXECUTE</span>
      </div>

      <div className="sanchay-brand-reveal">
        <div className="brand-crest">S</div>
        <span className="brand-name-large">SANCHAY</span>
      </div>

      <p className="presenter-closing-quote">
        "We don't want AI to simply tell us what we should buy. We want AI to actually participate in the purchase. And that's what we built with Sanchay."
      </p>

      {/* Transition to Section 2 Architecture */}
      <div className="launch-section2-wrap">
        <button className="launch-section2-btn" onClick={onLaunchArchitecture}>
          <span>SEE HOW IT WORKS UNDER THE HOOD</span>
          <span className="btn-arrow">→</span>
        </button>
      </div>
    </div>
  );
}

// Backward-compatible alias
export const Slide12_Transformation = Slide13_Transformation;

