import React, { useState, useEffect, useRef, useCallback } from 'react';
import { 
  ChevronLeft, ChevronRight, Play, Pause, RotateCcw, 
  HelpCircle, ArrowRight, ShoppingBag, Cpu, Maximize2, Minimize2
} from 'lucide-react';
import { SLIDES } from './slidesData';
import {
  Slide01_Decide,
  Slide02_Recommend,
  Slide03_Gap,
  Slide04_Question,
  Slide05_TalkToSeller,
  Slide06_VirtualMarket,
  Slide07_Conversation,
  Slide08_SalesChannel,
  Slide09_NegotiationHero,
  Slide10_WinWin,
  Slide11_InfrastructureVision,
  Slide12_BrowserVsSanchay,
  Slide13_Transformation
} from './SlideComponents';
import './PitchKeynote.css';

const AUTO_PLAY_INTERVAL = 6500; // ~6.5s per slide in auto presentation mode

export default function PitchKeynote({ onSwitchToDeveloper, onReturnToShopping }) {
  const [currentSlideIndex, setCurrentSlideIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [showPresenterCue, setShowPresenterCue] = useState(false);
  const [isControlsVisible, setIsControlsVisible] = useState(true);

  const controlsTimeoutRef = useRef(null);
  const timerRef = useRef(null);

  const currentSlide = SLIDES[currentSlideIndex];

  // Auto-hide controls on mouse idle
  const handleMouseMove = () => {
    setIsControlsVisible(true);
    clearTimeout(controlsTimeoutRef.current);
    controlsTimeoutRef.current = setTimeout(() => {
      setIsControlsVisible(false);
    }, 3500);
  };

  const handleNext = useCallback(() => {
    setCurrentSlideIndex((prev) => (prev < SLIDES.length - 1 ? prev + 1 : prev));
  }, []);

  const handlePrev = useCallback(() => {
    setCurrentSlideIndex((prev) => (prev > 0 ? prev - 1 : prev));
  }, []);

  const handleRestart = useCallback(() => {
    setCurrentSlideIndex(0);
  }, []);

  // Keyboard navigation
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'ArrowRight' || e.key === 'PageDown') {
        handleNext();
      } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
        handlePrev();
      } else if (e.key === ' ' || e.code === 'Space') {
        e.preventDefault();
        setIsPlaying((p) => !p);
      } else if (e.key === 'r' || e.key === 'R') {
        handleRestart();
      } else if (e.key === 'c' || e.key === 'C') {
        setShowPresenterCue((c) => !c);
      } else if (e.key === 'd' || e.key === 'D') {
        if (onSwitchToDeveloper) onSwitchToDeveloper();
      } else if (e.key === 'Escape') {
        if (onReturnToShopping) onReturnToShopping();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleNext, handlePrev, handleRestart, onSwitchToDeveloper, onReturnToShopping]);

  // Auto-play timer
  useEffect(() => {
    if (!isPlaying) {
      clearTimeout(timerRef.current);
      return;
    }

    timerRef.current = setTimeout(() => {
      setCurrentSlideIndex((prev) => {
        if (prev < SLIDES.length - 1) {
          return prev + 1;
        } else {
          setIsPlaying(false);
          return prev;
        }
      });
    }, AUTO_PLAY_INTERVAL);

    return () => clearTimeout(timerRef.current);
  }, [currentSlideIndex, isPlaying]);

  const renderSlideContent = () => {
    switch (currentSlide.id) {
      case 1: return <Slide01_Decide />;
      case 2: return <Slide02_Recommend />;
      case 3: return <Slide03_Gap />;
      case 4: return <Slide04_Question />;
      case 5: return <Slide05_TalkToSeller />;
      case 6: return <Slide06_VirtualMarket />;
      case 7: return <Slide07_Conversation />;
      case 8: return <Slide08_SalesChannel />;
      case 9: return <Slide09_NegotiationHero />;
      case 10: return <Slide10_WinWin />;
      case 11: return <Slide11_InfrastructureVision />;
      case 12: return <Slide12_BrowserVsSanchay />;
      case 13: return <Slide13_Transformation onLaunchArchitecture={onSwitchToDeveloper} />;
      default: return <Slide01_Decide />;
    }
  };

  return (
    <div className="keynote-viewport" onMouseMove={handleMouseMove}>
      {/* Top Floating Mini Header */}
      <div className={`keynote-floating-top ${isControlsVisible ? 'visible' : 'hidden'}`}>
        <div className="top-left-actions">
          <button className="keynote-nav-link" onClick={onReturnToShopping} title="Back to Consumer Store (Esc)">
            <ShoppingBag size={14} />
            <span>Consumer Store</span>
          </button>
          <div className="keynote-brand">
            <span className="brand-dot">S</span>
            <span className="brand-title">SANCHAY KEYNOTE</span>
          </div>
        </div>

        <div className="top-right-actions">
          <button 
            className="keynote-cue-toggle" 
            onClick={() => setShowPresenterCue((c) => !c)}
            title="Toggle Presenter Cue (C)"
          >
            <HelpCircle size={14} />
            <span>Presenter Cue</span>
          </button>

          <button 
            className="keynote-switch-arch-btn" 
            onClick={onSwitchToDeveloper}
            title="Jump to Section 2 Architecture Trace (D)"
          >
            <Cpu size={14} />
            <span>Architecture Trace</span>
          </button>
        </div>
      </div>

      {/* Presenter Cue Floating Card */}
      {showPresenterCue && (
        <div className="presenter-cue-card">
          <span className="cue-kicker">PRESENTER CUE · SLIDE {String(currentSlide.id).padStart(2, '0')}</span>
          <p className="cue-text">"{currentSlide.presenterCue}"</p>
          <span className="cue-hint">Press 'C' to toggle</span>
        </div>
      )}

      {/* Main Slide Canvas */}
      <main className="keynote-canvas-container">
        <div className="slide-wrapper" key={currentSlide.id}>
          {renderSlideContent()}
        </div>
      </main>

      {/* Bottom Floating Minimal Controls */}
      <div className={`keynote-floating-bottom ${isControlsVisible ? 'visible' : 'hidden'}`}>
        <div className="bottom-left-meta">
          <span className="slide-counter">
            <span className="counter-current">{String(currentSlide.id).padStart(2, '0')}</span>
            <span className="counter-sep">/</span>
            <span className="counter-total">{SLIDES.length}</span>
          </span>
          <span className="slide-category-pill">{currentSlide.category}</span>
        </div>

        <div className="bottom-center-timeline">
          {SLIDES.map((s, idx) => (
            <button
              key={s.id}
              className={`timeline-dot ${idx === currentSlideIndex ? 'active' : ''} ${idx < currentSlideIndex ? 'completed' : ''}`}
              onClick={() => setCurrentSlideIndex(idx)}
              title={`Jump to: ${s.title}`}
            />
          ))}
        </div>

        <div className="bottom-right-controls">
          <button className="keynote-ctrl-btn" onClick={handlePrev} disabled={currentSlideIndex === 0} title="Previous (Left Arrow)">
            <ChevronLeft size={18} />
          </button>

          <button 
            className={`keynote-ctrl-btn play-btn ${isPlaying ? 'active' : ''}`} 
            onClick={() => setIsPlaying((p) => !p)}
            title={isPlaying ? 'Pause Auto-Advance (Space)' : 'Play Auto-Advance (Space)'}
          >
            {isPlaying ? <Pause size={16} /> : <Play size={16} />}
          </button>

          <button className="keynote-ctrl-btn" onClick={handleNext} disabled={currentSlideIndex === SLIDES.length - 1} title="Next (Right Arrow)">
            <ChevronRight size={18} />
          </button>

          <button className="keynote-ctrl-btn" onClick={handleRestart} title="Restart (R)">
            <RotateCcw size={15} />
          </button>
        </div>
      </div>
    </div>
  );
}
