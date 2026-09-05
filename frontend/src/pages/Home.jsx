import { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowLeft } from 'lucide-react';
import HeroSection from '../components/HeroSection';
import ShoppingInput from '../components/ShoppingInput';
import PromptChips from '../components/PromptChips';
import ChatMessage from '../components/ChatMessage';
import ProgressSteps from '../components/ProgressSteps';
import ChoicePanel from '../components/ChoicePanel';
import SellerCard from '../components/SellerCard';
import TransactionFlow from '../components/TransactionFlow';
import OrderReceipt from '../components/OrderReceipt';
import {
  PIPELINE_STAGES,
  TRANSACTION_STAGES,
  submitShoppingRequest,
  executeTransaction,
} from '../services/backendAdapter';
import './Home.css';

export default function Home({ onFlowOpen }) {
  // Phase: 'landing' | 'processing' | 'choice' | 'transaction' | 'complete'
  const [phase, setPhase] = useState('landing');
  const [inputValue, setInputValue] = useState('');
  const [userPrompt, setUserPrompt] = useState('');
  const [stageStatuses, setStageStatuses] = useState({});
  const [pipelineResult, setPipelineResult] = useState(null);
  const [txStageStatuses, setTxStageStatuses] = useState({});
  const [receipt, setReceipt] = useState(null);

  // Handle prompt submission
  const handleStartShopping = useCallback(async (promptText) => {
    setUserPrompt(promptText);
    setPhase('processing');
    setStageStatuses({});

    try {
      const result = await submitShoppingRequest(promptText, (stageId, status) => {
        setStageStatuses((prev) => ({ ...prev, [stageId]: status }));
      });
      setPipelineResult(result);
      setPhase('choice');
    } catch (err) {
      console.error('Pipeline error:', err);
    }
  }, []);

  // Handle chip click
  const handleChipClick = (chipText) => {
    if (chipText.toLowerCase().includes('under') || chipText.toLowerCase().includes('fast') || chipText.toLowerCase().includes('brand')) {
      const newPrompt = `I need Avatar Whey Protein ${chipText.toLowerCase()}`;
      setInputValue(newPrompt);
    } else {
      setInputValue((prev) => (prev ? `${prev} - ${chipText}` : `I need Avatar Whey Protein (${chipText})`));
    }
  };

  // Handle deal selection (Exact vs Alternative)
  const handleChooseDeal = async (choiceKey) => {
    const selectedDeal = choiceKey === 'alternative'
      ? pipelineResult.alternative
      : pipelineResult.finalWinner;

    setPhase('transaction');
    setTxStageStatuses({});

    try {
      const txReceipt = await executeTransaction(selectedDeal, (stageId, status) => {
        setTxStageStatuses((prev) => ({ ...prev, [stageId]: status }));
      });
      setReceipt(txReceipt);
      setPhase('complete');
    } catch (err) {
      console.error('Transaction error:', err);
    }
  };

  // Reset back to landing
  const handleReset = () => {
    setPhase('landing');
    setInputValue('');
    setUserPrompt('');
    setStageStatuses({});
    setPipelineResult(null);
    setTxStageStatuses({});
    setReceipt(null);
  };

  return (
    <div className="home-page">
      <div className="home-bg-glow" />

      <AnimatePresence mode="wait">
        {phase === 'landing' ? (
          <motion.div
            key="landing"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.4 }}
            style={{ width: '100%' }}
          >
            <HeroSection>
              <ShoppingInput
                value={inputValue}
                onChange={setInputValue}
                onSubmit={handleStartShopping}
              />
              <PromptChips onChipClick={handleChipClick} />
            </HeroSection>
          </motion.div>
        ) : (
          <motion.main
            key="session"
            className="shopping-session"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
          >
            {/* Session Top Bar */}
            <div className="shopping-session-header">
              <button
                className="shopping-session-back"
                onClick={handleReset}
                id="back-to-search-btn"
              >
                <ArrowLeft size={16} />
                <span>New search</span>
              </button>
              <div className="shopping-session-status">
                {phase === 'processing' && 'Autonomous AI searching...'}
                {phase === 'choice' && 'Deal options ready'}
                {phase === 'transaction' && 'Autonomous settlement...'}
                {phase === 'complete' && 'Transaction complete'}
              </div>
            </div>

            {/* User Request Bubble */}
            <div className="chat-history">
              <ChatMessage type="user" text={userPrompt} />

              {/* HH Response once pipeline is evaluated */}
              {pipelineResult && (
                <ChatMessage type="ai" text={pipelineResult.hhExplanation} />
              )}
            </div>

            {/* Stage 1: Processing Animation */}
            {phase === 'processing' && (
              <div className="stage-display">
                <ProgressSteps
                  stages={PIPELINE_STAGES}
                  stageStatuses={stageStatuses}
                />
              </div>
            )}

            {/* Stage 2: Deal Selection / Choice */}
            {phase === 'choice' && pipelineResult && (
              <div className="stage-display">
                {pipelineResult.alternative ? (
                  <ChoicePanel
                    exactDeal={pipelineResult.finalWinner}
                    alternativeDeal={pipelineResult.alternative}
                    onChoose={handleChooseDeal}
                  />
                ) : (
                  <SellerCard
                    deal={pipelineResult.finalWinner}
                    isAlternative={false}
                    onChoose={() => handleChooseDeal('exact')}
                  />
                )}
              </div>
            )}

            {/* Stage 3: Autonomous Transaction Execution */}
            {phase === 'transaction' && (
              <div className="stage-display">
                <TransactionFlow
                  stages={TRANSACTION_STAGES}
                  stageStatuses={txStageStatuses}
                />
              </div>
            )}

            {/* Stage 4: Order Confirmed Receipt */}
            {phase === 'complete' && receipt && (
              <div className="stage-display">
                <OrderReceipt
                  receipt={receipt}
                  onShopAgain={handleReset}
                />
              </div>
            )}
          </motion.main>
        )}
      </AnimatePresence>
    </div>
  );
}
