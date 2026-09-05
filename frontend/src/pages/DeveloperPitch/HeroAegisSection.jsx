import React, { useState, useEffect } from 'react';
import { Shield, CheckCircle2, AlertTriangle, ArrowRight, Scale, FileCode, Check } from 'lucide-react';

export default function HeroAegisSection({ stageData }) {
  const [scanStep, setScanStep] = useState(0);

  useEffect(() => {
    setScanStep(0);
    const t1 = setTimeout(() => setScanStep(1), 1200);
    const t2 = setTimeout(() => setScanStep(2), 2400);
    const t3 = setTimeout(() => setScanStep(3), 3600);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
    };
  }, [stageData]);

  return (
    <div className="hero-aegis-container">
      <div className="aegis-duel-layout">
        {/* Left: ATLAS Proposer */}
        <div className="duel-side atlas-side">
          <div className="duel-card-header">
            <div className="role-tag atlas-tag">PROPOSER</div>
            <span className="agent-symbol">hh/decision.py</span>
          </div>

          <div className="duel-agent-badge">
            <div className="avatar-wrap atlas-avatar">
              <Scale size={24} />
            </div>
            <div>
              <h3 className="duel-agent-name">ATLAS</h3>
              <span className="duel-agent-role">Decision AI · M1</span>
            </div>
          </div>

          <div className="duel-body">
            <div className="unverified-badge">
              <AlertTriangle size={14} />
              <span>UNVERIFIED PROPOSAL</span>
            </div>

            <div className="proposal-deal-box">
              <div className="deal-seller-row">
                <span className="seller-name">Amazon</span>
                <span className="deal-price">₹6,268.10</span>
              </div>
              <div className="deal-meta">
                <span>Avatar Whey (2 units)</span>
                <span className="meta-sep">•</span>
                <span>2-3 days delivery</span>
              </div>
            </div>

            <div className="proposal-rationale">
              <span className="rationale-label">ATLAS Rationale:</span>
              <p className="rationale-text">
                "Amazon qualifies under high price priority by applying a 5% bulk discount for 2 units, achieving lowest verified net total."
              </p>
            </div>
          </div>
        </div>

        {/* Center: Adversarial Verification Bridge */}
        <div className="adversarial-bridge">
          <div className="bridge-arrow-wrap">
            <ArrowRight size={24} className="bridge-arrow" />
            <span className="bridge-label">TRANSFERRED FOR AUDIT</span>
          </div>

          <div className="bridge-checks-list">
            <div className={`audit-step ${scanStep >= 1 ? 'passed' : 'scanning'}`}>
              <div className="audit-icon-wrap">
                {scanStep >= 1 ? <Check size={12} /> : <span className="mini-spin" />}
              </div>
              <span>Anti-Hallucination Audit</span>
            </div>

            <div className={`audit-step ${scanStep >= 2 ? 'passed' : 'scanning'}`}>
              <div className="audit-icon-wrap">
                {scanStep >= 2 ? <Check size={12} /> : <span className="mini-spin" />}
              </div>
              <span>Budget Constraint Validation</span>
            </div>

            <div className={`audit-step ${scanStep >= 3 ? 'passed' : 'scanning'}`}>
              <div className="audit-icon-wrap">
                {scanStep >= 3 ? <Check size={12} /> : <span className="mini-spin" />}
              </div>
              <span>M2 Priority Weight Compliance</span>
            </div>
          </div>
        </div>

        {/* Right: AEGIS Judge */}
        <div className="duel-side aegis-side">
          <div className="duel-card-header">
            <div className="role-tag aegis-tag">INDEPENDENT VERIFIER</div>
            <span className="agent-symbol">hh/judge.py</span>
          </div>

          <div className="duel-agent-badge">
            <div className="avatar-wrap aegis-avatar">
              <Shield size={24} />
            </div>
            <div>
              <h3 className="duel-agent-name">AEGIS</h3>
              <span className="duel-agent-role">Judge AI · M1</span>
            </div>
          </div>

          <div className="duel-body">
            {scanStep < 3 ? (
              <div className="evaluating-box">
                <span className="eval-pulse" />
                <span>INDEPENDENT EVALUATION IN PROGRESS...</span>
              </div>
            ) : (
              <div className="verified-success-box">
                <div className="stamp-row">
                  <CheckCircle2 size={24} className="stamp-icon" />
                  <span className="stamp-text">DECISION APPROVED</span>
                </div>
                <p className="verdict-statement">
                  "Independently verified against raw seller payload. Amazon's ₹6,268 total is authentic, within ₹7,000 budget, and strictly optimal under buyer priorities."
                </p>
                <div className="judge-meta-footer">
                  <span>Enforced by JudgeAI.judge()</span>
                  <span className="meta-sep">•</span>
                  <span>Zero Hallucinations</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
