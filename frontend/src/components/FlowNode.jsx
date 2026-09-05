import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown } from 'lucide-react';
import './FlowNode.css';

export default function FlowNode({ node, delay: animDelay = 0 }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <motion.div
      className={`flow-node ${expanded ? 'flow-node--expanded' : ''}`}
      onClick={() => setExpanded(!expanded)}
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.4, delay: animDelay, ease: [0.16, 1, 0.3, 1] }}
    >
      <div className={`flow-node-icon flow-node-icon--${node.category}`}>
        {node.shortName}
      </div>
      <div className="flow-node-info">
        <div className="flow-node-name">{node.name}</div>
        <AnimatePresence>
          {expanded && (
            <motion.div
              className="flow-node-description"
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.25 }}
            >
              {node.description}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
      <ChevronDown size={16} className="flow-node-chevron" />
    </motion.div>
  );
}

export function FlowConnector({ split }) {
  if (split) {
    return (
      <div className="flow-connector flow-connector-split">
        <div className="flow-connector-line" />
        <span className="flow-connector-split-label">parallel</span>
        <div className="flow-connector-line" />
      </div>
    );
  }

  return (
    <div className="flow-connector">
      <div className="flow-connector-line" />
    </div>
  );
}
