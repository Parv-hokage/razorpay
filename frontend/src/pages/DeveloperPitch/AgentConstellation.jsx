import React, { useState } from 'react';
import { Sparkles, Shield, Compass, Scale, ShoppingBag, Store, Zap } from 'lucide-react';
import { AGENT_PROFILES } from './pitchData';

const ICONS = {
  nova: Sparkles,
  prism: Compass,
  atlas: Scale,
  aegis: Shield,
  amazon_seller: Store,
  flipkart_seller: ShoppingBag,
  orion: Zap,
};

const TOOLTIP_ROLES = {
  nova: 'Intent AI',
  prism: 'Priority AI · M2',
  atlas: 'Decision AI · M1',
  aegis: 'Judge AI · M1',
  amazon_seller: 'Seller-side bargaining',
  flipkart_seller: 'Seller-side bargaining',
  orion: 'Buyer Bargaining AI · M3',
};

export function isAgentActive(agentId, stageIndex) {
  switch (stageIndex) {
    case 0: return agentId === 'nova';
    case 1: return agentId === 'prism';
    case 2: return agentId === 'amazon_seller' || agentId === 'flipkart_seller';
    case 3: return agentId === 'amazon_seller' || agentId === 'flipkart_seller';
    case 4: return agentId === 'atlas';
    case 5: return agentId === 'aegis' || agentId === 'atlas';
    case 6: return agentId === 'flipkart_seller' || agentId === 'orion';
    case 7: return agentId === 'flipkart_seller';
    case 8: return agentId === 'orion';
    case 9: return agentId === 'aegis' || agentId === 'orion';
    case 10: return agentId === 'amazon_seller';
    case 11: return true; // all agents active on complete
    default: return false;
  }
}

export default function AgentConstellation({ activeStageIndex, onSelectAgent, selectedAgentId }) {
  const [hoveredInfo, setHoveredInfo] = useState(null);

  const handleMouseEnter = (e, agent) => {
    const wrapper = e.currentTarget;
    const sidebar = wrapper.closest('.left-architecture-sidebar');
    const tooltipWidth = 140;
    const safetyMargin = 10;
    const gap = 8;
    let placement = 'right';
    let inlinePos = {};

    if (wrapper && sidebar) {
      const wrapRect = wrapper.getBoundingClientRect();
      const sideRect = sidebar.getBoundingClientRect();

      // Available space to the right inside sidebar: from (orb right + gap) to (sidebar right - safetyMargin)
      const spaceRight = (sideRect.right - safetyMargin) - (wrapRect.right + gap);

      // Available space to the left inside sidebar: from (sidebar left + safetyMargin) to (orb left - gap)
      const spaceLeft = (wrapRect.left - gap) - (sideRect.left + safetyMargin);

      if (spaceRight >= tooltipWidth) {
        // Priority 1: Position to the RIGHT if enough sidebar space
        placement = 'right';
        inlinePos = {
          left: 'calc(100% + 8px)',
          right: 'auto',
          top: '50%',
          transform: 'translateY(-50%)',
          maxWidth: `${tooltipWidth}px`,
        };
      } else if (spaceLeft >= tooltipWidth) {
        // Priority 2: Position to the LEFT if enough sidebar space
        placement = 'left';
        inlinePos = {
          right: 'calc(100% + 8px)',
          left: 'auto',
          top: '50%',
          transform: 'translateY(-50%)',
          maxWidth: `${tooltipWidth}px`,
        };
      } else {
        // Priority 3: Position BELOW or ABOVE if neither horizontal side fits
        const spaceBelow = sideRect.bottom - wrapRect.bottom - safetyMargin;
        placement = spaceBelow >= 65 ? 'below' : 'above';

        // Center below/above the orb, strictly clamped within sidebar boundaries
        const wrapLeftInSidebar = wrapRect.left - sideRect.left;
        const orbCenterInSidebar = wrapLeftInSidebar + (wrapRect.width / 2);
        const idealLeftInSidebar = orbCenterInSidebar - (tooltipWidth / 2);

        // Clamp so: safetyMargin <= left <= (sidebarWidth - safetyMargin - tooltipWidth)
        const minLeft = safetyMargin;
        const maxLeft = Math.max(minLeft, sideRect.width - safetyMargin - tooltipWidth);
        const clampedLeftInSidebar = Math.max(minLeft, Math.min(maxLeft, idealLeftInSidebar));

        // Offset relative to the orb wrapper
        const inlineLeft = clampedLeftInSidebar - wrapLeftInSidebar;

        inlinePos = {
          left: `${inlineLeft}px`,
          right: 'auto',
          top: placement === 'below' ? 'calc(100% + 8px)' : 'auto',
          bottom: placement === 'above' ? 'calc(100% + 8px)' : 'auto',
          transform: 'none',
          maxWidth: `${tooltipWidth}px`,
        };
      }
    } else {
      placement = 'right';
    }

    setHoveredInfo({ agent, placement, inlinePos });
  };

  const handleMouseLeave = () => {
    setHoveredInfo(null);
  };

  return (
    <div className="sidebar-ai-constellation">
      <div className="ai-orbs-container">
        {AGENT_PROFILES.map((agent) => {
          const Icon = ICONS[agent.id] || Sparkles;
          const isActive = isAgentActive(agent.id, activeStageIndex);
          const isSelected = agent.id === selectedAgentId;
          const isHovered = hoveredInfo?.agent.id === agent.id;

          return (
            <div 
              key={agent.id}
              className="agent-orb-wrapper"
              onMouseEnter={(e) => handleMouseEnter(e, agent)}
              onMouseLeave={handleMouseLeave}
            >
              <button
                className={`agent-orb-node ${isActive ? 'active' : 'muted'} ${isSelected ? 'selected' : ''}`}
                onClick={() => onSelectAgent(agent)}
                style={{
                  '--agent-accent': agent.accent,
                }}
                aria-label={`Inspect ${agent.name}`}
              >
                <Icon size={16} className="orb-icon" />
                {isActive && <span className="orb-pulse-ring" />}
                {isActive && <span className="orb-active-pip" />}
              </button>

              {isHovered && (
                <div 
                  className={`orb-floating-tooltip placement-${hoveredInfo.placement}`}
                  style={{
                    '--agent-accent': agent.accent,
                    ...(hoveredInfo.inlinePos || {})
                  }}
                >
                  <span className="tooltip-name">{agent.name}</span>
                  <span className="tooltip-role">{TOOLTIP_ROLES[agent.id] || agent.title}</span>
                  <span className="tooltip-sub">{agent.file}</span>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

