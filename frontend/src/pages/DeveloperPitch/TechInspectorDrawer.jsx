import React from 'react';
import { X, Code2, Terminal, FileCode, CheckCircle2 } from 'lucide-react';

export default function TechInspectorDrawer({ isOpen, onClose, selectedItem }) {
  if (!isOpen || !selectedItem) return null;

  return (
    <div className="tech-drawer-overlay" onClick={onClose}>
      <div className="tech-drawer-panel" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-header">
          <div className="drawer-title-group">
            <div className="title-icon">
              <Code2 size={20} />
            </div>
            <div>
              <span className="drawer-kicker">ARCHITECTURAL INSPECTOR</span>
              <h3 className="drawer-title">{selectedItem.name || selectedItem.title}</h3>
            </div>
          </div>
          <button className="drawer-close-btn" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        <div className="drawer-content">
          {/* File & Class Reference */}
          <div className="spec-card">
            <h5 className="spec-header">Source Implementation</h5>
            <div className="spec-row">
              <span className="spec-key">File Path</span>
              <code className="spec-val highlight-file">{selectedItem.file}</code>
            </div>
            {selectedItem.classSymbol && (
              <div className="spec-row">
                <span className="spec-key">Class / Method</span>
                <code className="spec-val">{selectedItem.classSymbol}</code>
              </div>
            )}
            {selectedItem.model && (
              <div className="spec-row">
                <span className="spec-key">LLM Model / Engine</span>
                <span className="spec-val">{selectedItem.model}</span>
              </div>
            )}
            {selectedItem.port && (
              <div className="spec-row">
                <span className="spec-key">Local HTTP Port</span>
                <span className="spec-val highlight-port">:{selectedItem.port}</span>
              </div>
            )}
          </div>

          {/* Role & Pitch Note */}
          <div className="spec-card">
            <h5 className="spec-header">Architectural Purpose</h5>
            <p className="spec-description">{selectedItem.description || selectedItem.pitchNarrative}</p>
          </div>

          {/* Technical Protocol / Details */}
          {selectedItem.technicalDetails && (
            <div className="spec-card">
              <h5 className="spec-header">Runtime Technical Contract</h5>
              <div className="payload-box">
                <span className="payload-label">Protocol Call</span>
                <code className="payload-code">{selectedItem.technicalDetails.symbol}</code>
              </div>

              {selectedItem.technicalDetails.input && (
                <div className="payload-box">
                  <span className="payload-label">Input Payload</span>
                  <pre className="payload-pre">
                    {typeof selectedItem.technicalDetails.input === 'object'
                      ? JSON.stringify(selectedItem.technicalDetails.input, null, 2)
                      : String(selectedItem.technicalDetails.input)}
                  </pre>
                </div>
              )}

              {selectedItem.technicalDetails.output && (
                <div className="payload-box">
                  <span className="payload-label">Output Contract</span>
                  <pre className="payload-pre">
                    {typeof selectedItem.technicalDetails.output === 'object'
                      ? JSON.stringify(selectedItem.technicalDetails.output, null, 2)
                      : String(selectedItem.technicalDetails.output)}
                  </pre>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="drawer-footer">
          <span className="source-truth-tag">
            <CheckCircle2 size={14} /> Ground Truth Verified from Active Repository
          </span>
        </div>
      </div>
    </div>
  );
}
