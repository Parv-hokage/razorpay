import { motion, AnimatePresence } from 'framer-motion';
import { X } from 'lucide-react';
import FlowNode, { FlowConnector } from './FlowNode';
import { FLOW_NODES } from '../services/backendAdapter';
import './FlowPanel.css';

export default function FlowPanel({ isOpen, onClose }) {
  // Group nodes by section
  const buyerNodes = FLOW_NODES.filter((n) => n.category === 'buyer');
  const sellerNodes = FLOW_NODES.filter((n) => n.category === 'seller');
  const intelNodes = FLOW_NODES.filter((n) => n.category === 'intelligence');
  const userNodes = FLOW_NODES.filter((n) => n.category === 'user');
  const execNodes = FLOW_NODES.filter((n) => n.category === 'security' || n.category === 'payment');

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="flow-panel-overlay">
          <motion.div
            className="flow-panel-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
          />
          <motion.div
            className="flow-panel"
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', damping: 28, stiffness: 280 }}
          >
            <div className="flow-panel-header">
              <div>
                <h2 className="flow-panel-title">AI Flow Pipeline</h2>
                <p className="flow-panel-subtitle">Autonomous multi-agent architecture</p>
              </div>
              <button
                className="flow-panel-close"
                onClick={onClose}
                aria-label="Close AI Flow panel"
                id="close-flow-panel-btn"
              >
                <X size={18} />
              </button>
            </div>

            <div className="flow-panel-body">
              {/* Buyer Section */}
              <div className="flow-panel-section-label">Buyer Layer</div>
              {buyerNodes.map((node, i) => (
                <div key={node.id}>
                  <FlowNode node={node} delay={i * 0.05} />
                  <FlowConnector />
                </div>
              ))}

              {/* Parallel Sellers */}
              <div className="flow-panel-section-label">Sellers (Parallel)</div>
              <FlowConnector split />
              {sellerNodes.map((node, i) => (
                <div key={node.id} style={{ marginBottom: 'var(--space-2)' }}>
                  <FlowNode node={node} delay={0.1 + i * 0.05} />
                </div>
              ))}
              <FlowConnector />

              {/* Intelligence Layer */}
              <div className="flow-panel-section-label">Decision & Negotiation</div>
              {intelNodes.map((node, i) => (
                <div key={node.id}>
                  <FlowNode node={node} delay={0.2 + i * 0.05} />
                  <FlowConnector />
                </div>
              ))}

              {/* User Decision */}
              <div className="flow-panel-section-label">Human-in-the-Loop</div>
              {userNodes.map((node, i) => (
                <div key={node.id}>
                  <FlowNode node={node} delay={0.35 + i * 0.05} />
                  <FlowConnector />
                </div>
              ))}

              {/* Execution Layer */}
              <div className="flow-panel-section-label">Execution & Settlement</div>
              {execNodes.map((node, i) => (
                <div key={node.id}>
                  <FlowNode node={node} delay={0.4 + i * 0.05} />
                  {i < execNodes.length - 1 && <FlowConnector />}
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
