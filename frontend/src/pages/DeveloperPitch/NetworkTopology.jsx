import React, { useState, useEffect } from 'react';
import { Server, ArrowDown, ArrowUp, Activity, CheckCircle2, Globe, Cpu } from 'lucide-react';

export default function NetworkTopology({ activeStageIndex }) {
  const [statuses, setStatuses] = useState({
    sanchay: 'LIVE',
    amazon: 'LIVE',
    flipkart: 'LIVE',
  });

  // Check health on load
  useEffect(() => {
    async function checkHealth() {
      try {
        const s = await fetch('http://127.0.0.1:8000/health').then((r) => r.json()).catch(() => null);
        const a = await fetch('http://127.0.0.1:8001/health').then((r) => r.json()).catch(() => null);
        const f = await fetch('http://127.0.0.1:8002/health').then((r) => r.json()).catch(() => null);

        setStatuses({
          sanchay: s?.status === 'ok' ? 'LIVE' : 'SIMULATED',
          amazon: a?.status === 'ok' ? 'LIVE' : 'SIMULATED',
          flipkart: f?.status === 'ok' ? 'LIVE' : 'SIMULATED',
        });
      } catch {
        // keep defaults
      }
    }
    checkHealth();
  }, []);

  // Determine network activity based on stage
  // Stage 3: CONNECT, Stage 4: OFFERS, Stage 7: TOURNAMENT, Stage 8: BARGAINING, Stage 11: EXECUTE
  const isConnecting = activeStageIndex === 2;
  const isOffers = activeStageIndex === 3;
  const isBargaining = activeStageIndex === 6 || activeStageIndex === 7;
  const isExecuting = activeStageIndex === 10;

  return (
    <div className="network-topology-card">
      <div className="network-diagram-wrap">
        {/* Top: Sanchay Core Node */}
        <div className="sanchay-core-node">
          <div className="node-glow-ring" />
          <div className="node-box sanchay-box">
            <div className="node-badge-row">
              <span className="protocol-badge">BUYER AGENT CORE</span>
              <span className={`status-pill ${statuses.sanchay === 'LIVE' ? 'live' : 'sim'}`}>
                ● {statuses.sanchay}
              </span>
            </div>
            <div className="node-main">
              <div className="node-icon-wrap sanchay-icon">
                <Cpu size={22} />
              </div>
              <div className="node-texts">
                <span className="node-name">SANCHAY</span>
                <span className="node-port">PORT :8000</span>
              </div>
            </div>
            <div className="node-file-tag">hh/server.py · FastAPI</div>
          </div>
        </div>

        {/* Animated Connecting SVG Data Beams */}
        <div className="svg-beam-container">
          <svg className="beams-svg" viewBox="0 0 700 130" preserveAspectRatio="none">
            <defs>
              <linearGradient id="beamGradientAmz" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="#00F0FF" stopOpacity="0.8" />
                <stop offset="100%" stopColor="#F59E0B" stopOpacity="0.8" />
              </linearGradient>
              <linearGradient id="beamGradientFlp" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="#00F0FF" stopOpacity="0.8" />
                <stop offset="100%" stopColor="#EC4899" stopOpacity="0.8" />
              </linearGradient>
            </defs>

            {/* Path to Amazon (Left) */}
            <path
              d="M 350 10 L 160 120"
              className={`beam-track ${isConnecting || isOffers || isExecuting ? 'active' : ''}`}
            />
            <path
              d="M 350 10 L 160 120"
              className={`beam-pulse-line ${isConnecting || isExecuting ? 'flowing-down' : ''} ${isOffers ? 'flowing-up' : ''}`}
              stroke="url(#beamGradientAmz)"
            />

            {/* Path to Flipkart (Right) */}
            <path
              d="M 350 10 L 540 120"
              className={`beam-track ${isConnecting || isOffers || isBargaining ? 'active' : ''}`}
            />
            <path
              d="M 350 10 L 540 120"
              className={`beam-pulse-line ${isConnecting || isBargaining ? 'flowing-down' : ''} ${isOffers ? 'flowing-up' : ''}`}
              stroke="url(#beamGradientFlp)"
            />
          </svg>

          {/* Dynamic Payload Badges Travelling Over the Wire */}
          {(isConnecting || isOffers || isBargaining || isExecuting) && (
            <div className="wire-packets-layer">
              <div className="packet packet-amazon">
                <span className="packet-arrow">
                  {isOffers ? <ArrowUp size={12} /> : <ArrowDown size={12} />}
                </span>
                <span>
                  {isConnecting && 'POST / { query }'}
                  {isOffers && '200 OK { Verified Offer ₹6,268 }'}
                  {isExecuting && 'POST / { action: "place_order" }'}
                </span>
              </div>
              <div className="packet packet-flipkart">
                <span className="packet-arrow">
                  {isOffers ? <ArrowUp size={12} /> : <ArrowDown size={12} />}
                </span>
                <span>
                  {isConnecting && 'POST / { query }'}
                  {isOffers && '200 OK { Offer ₹6,798 }'}
                  {isBargaining && 'POST / { winner_offer, requirement }'}
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Bottom: The Two Independent Merchant Nodes */}
        <div className="merchant-nodes-row">
          {/* Amazon Node */}
          <div className={`node-box merchant-box amazon-box ${isConnecting || isOffers || isExecuting ? 'active-node' : ''}`}>
            <div className="node-badge-row">
              <span className="merchant-service-tag">AMAZON ENDPOINT</span>
              <span className={`status-pill ${statuses.amazon === 'LIVE' ? 'live' : 'sim'}`}>
                ● {statuses.amazon}
              </span>
            </div>
            <div className="node-main">
              <div className="node-icon-wrap amz-icon">
                <Server size={20} />
              </div>
              <div className="node-texts">
                <span className="node-name">AMAZON AI SERVICE</span>
                <span className="node-port">PORT :8001</span>
              </div>
            </div>
            <div className="node-detail-pills">
              <span className="detail-chip">AMAZON/server.py</span>
              <span className="detail-chip highlight">Service-First Engine</span>
            </div>
          </div>

          {/* Flipkart Node */}
          <div className={`node-box merchant-box flipkart-box ${isConnecting || isOffers || isBargaining ? 'active-node' : ''}`}>
            <div className="node-badge-row">
              <span className="merchant-service-tag">FLIPKART ENDPOINT</span>
              <span className={`status-pill ${statuses.flipkart === 'LIVE' ? 'live' : 'sim'}`}>
                ● {statuses.flipkart}
              </span>
            </div>
            <div className="node-main">
              <div className="node-icon-wrap flp-icon">
                <Server size={20} />
              </div>
              <div className="node-texts">
                <span className="node-name">FLIPKART AI SERVICE</span>
                <span className="node-port">PORT :8002</span>
              </div>
            </div>
            <div className="node-detail-pills">
              <span className="detail-chip">FLIPKART/server.py</span>
              <span className="detail-chip highlight-pink">Value-First Engine</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
