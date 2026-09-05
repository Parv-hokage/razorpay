import React, { useState } from 'react';
import { 
  Terminal, Sparkles, ArrowLeft, CheckCircle2, PlayCircle, Loader2
} from 'lucide-react';
import { STAGES, AGENT_PROFILES, NETWORK_NODES } from './pitchData';
import AgentConstellation from './AgentConstellation';
import StageViewer from './StageViewer';
import TechInspectorDrawer from './TechInspectorDrawer';
import './DeveloperPitch.css';

export default function DeveloperPitch({ onReturnToShopping, onSwitchToKeynote }) {
  const [currentStageIndex, setCurrentStageIndex] = useState(0);
  const [selectedTechItem, setSelectedTechItem] = useState(null);
  const [isTechDrawerOpen, setIsTechDrawerOpen] = useState(false);
  const [isLiveRunning, setIsLiveRunning] = useState(false);
  const [liveQueryText, setLiveQueryText] = useState('I need 2 packets of Avatar Whey Protein under 7000 within 2 days');

  const currentStage = {
    ...STAGES[currentStageIndex],
    agentProfiles: AGENT_PROFILES,
    networkNodes: NETWORK_NODES,
  };

  const handleSelectStage = (idx) => {
    setCurrentStageIndex(idx);
  };

  const handleInspectTech = (item) => {
    setSelectedTechItem(item);
    setIsTechDrawerOpen(true);
  };

  // Optional trigger: live run against real backend on :8000
  const handleRunLiveBackend = async () => {
    setIsLiveRunning(true);
    try {
      // Send real query to Sanchay backend :8000
      const res = await fetch('http://127.0.0.1:8000/api/shopping', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: liveQueryText }),
      });
      const data = await res.json();
      console.log('Live Backend Response:', data);
      setCurrentStageIndex(0);
    } catch (err) {
      console.error('Failed to trigger live backend:', err);
    } finally {
      setIsLiveRunning(false);
    }
  };

  const [isTransitioningToStore, setIsTransitioningToStore] = useState(false);

  const handleNavigateToStore = () => {
    if (isTransitioningToStore) return;
    setIsTransitioningToStore(true);
    setTimeout(() => {
      onReturnToShopping();
    }, 650);
  };

  return (
    <div className={`dev-pitch-root ${isTransitioningToStore ? 'transitioning-to-store' : ''}`}>
      {/* Clean Cinematic Top Header */}
      <header className="pitch-navbar">
        <div className="nav-left">
          <button className="nav-back-btn" onClick={onReturnToShopping} title="Return to consumer store">
            <ArrowLeft size={16} />
            <span>Store</span>
          </button>
          {onSwitchToKeynote && (
            <button className="nav-back-btn" onClick={onSwitchToKeynote} title="Switch to Section 1 Keynote">
              <Sparkles size={15} />
              <span>Section 1 Keynote</span>
            </button>
          )}
          <div className="brand-group">
            <div className="brand-logo-mark">S</div>
            <div>
              <span className="brand-title">SANCHAY</span>
              <span className="brand-subtitle">ARCHITECTURE & PITCH TRACE</span>
            </div>
          </div>
        </div>

        {/* Center: Clean breathing space */}
        <div className="nav-center-spacer" />

        {/* Right side options */}
        <div className="nav-right">
          <button 
            className="live-exec-btn" 
            onClick={handleRunLiveBackend}
            disabled={isLiveRunning}
            title="Execute real query against ports 8000, 8001, 8002"
          >
            {isLiveRunning ? <Loader2 size={15} className="spinner" /> : <PlayCircle size={15} />}
            <span>Run Live Backend (:8000)</span>
          </button>

          <button 
            className="code-drawer-trigger"
            onClick={() => handleInspectTech(currentStage)}
          >
            <Terminal size={15} />
            <span>Code Specs</span>
          </button>
        </div>
      </header>

      {/* Main Pitch Experience Viewport */}
      <main className="pitch-main-viewport">
        {/* Permanent Left Architecture Sidebar */}
        <aside className="left-architecture-sidebar">
          {/* AI Intelligence Constellation Orbs */}
          <AgentConstellation 
            activeStageIndex={currentStageIndex}
            onSelectAgent={handleInspectTech}
            selectedAgentId={selectedTechItem?.id}
          />

          <div className="sidebar-divider-line" />

          {/* Permanent 12-Step Architecture Timeline */}
          <nav className="sidebar-timeline-section" aria-label="Architecture trace timeline">
            <div className="sidebar-section-header">
              <span className="section-kicker">ARCHITECTURE TRACE</span>
              <span className="step-counter-badge">{currentStageIndex + 1} / {STAGES.length}</span>
            </div>

            <div className="v-timeline-track">
              {STAGES.map((stg, idx) => {
                const isPast = idx < currentStageIndex;
                const isCurrent = idx === currentStageIndex;
                const isFuture = idx > currentStageIndex;

                return (
                  <button
                    key={stg.id}
                    className={`v-timeline-item ${isCurrent ? 'current' : ''} ${isPast ? 'past' : ''} ${isFuture ? 'future' : ''} ${stg.isHero ? 'hero-item' : ''}`}
                    onClick={() => handleSelectStage(idx)}
                    title={`Go to Stage ${stg.number}: ${stg.name} (${stg.agentName})`}
                  >
                    <div className="v-node-column">
                      <div className="v-timeline-node">
                        {isPast ? (
                          <CheckCircle2 size={11} className="v-check-icon" />
                        ) : (
                          <span className="v-step-num">{stg.number}</span>
                        )}
                      </div>
                      {idx < STAGES.length - 1 && (
                        <div className={`v-timeline-spine ${isPast ? 'spine-passed' : ''}`} />
                      )}
                    </div>

                    <div className="v-item-content">
                      <span className="v-item-name">{stg.name}</span>
                      <span className="v-item-agent">{stg.agentName}</span>
                    </div>

                    {isCurrent && <div className="v-active-notch" />}
                  </button>
                );
              })}
            </div>
          </nav>
        </aside>

        {/* Center: The Actual Architecture Trace Hero */}
        <section className="stage-viewport-area">
          <StageViewer 
            currentStage={currentStage} 
            onInspectTech={handleInspectTech}
            onNavigateToStore={handleNavigateToStore}
            isTransitioning={isTransitioningToStore}
          />
        </section>
      </main>

      {/* Fluid Architecture → Store Transition Portal */}
      {isTransitioningToStore && (
        <div className="store-transition-portal" aria-hidden="true">
          <div className="portal-ambient-gold-radial" />
          <div className="portal-core-brand">
            <div className="portal-logo-badge">S</div>
            <span className="portal-tagline">EXPERIENCE SANCHAY</span>
          </div>
        </div>
      )}

      {/* Technical Inspection Drawer */}
      <TechInspectorDrawer
        isOpen={isTechDrawerOpen}
        onClose={() => setIsTechDrawerOpen(false)}
        selectedItem={selectedTechItem}
      />
    </div>
  );
}
