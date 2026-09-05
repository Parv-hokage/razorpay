import { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowLeft } from 'lucide-react';
import HeroSection from '../components/HeroSection';
import ShoppingInput from '../components/ShoppingInput';
import PromptChips from '../components/PromptChips';
import ChatMessage from '../components/ChatMessage';
import ProgressSteps from '../components/ProgressSteps';
import ShoppingResults from '../components/ShoppingResults';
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

export default function Home({ onFlowOpen, walletData, onCreditsUpdated, onOpenAddCredits }) {
  // Phase: 'landing' | 'processing' | 'choice' | 'transaction' | 'complete'
  const [phase, setPhase] = useState('landing');
  const [inputValue, setInputValue] = useState('');
  const [userPrompt, setUserPrompt] = useState('');
  const [stageStatuses, setStageStatuses] = useState({});
  const [pipelineResult, setPipelineResult] = useState(null);
  const [txStageStatuses, setTxStageStatuses] = useState({});
  const [receipt, setReceipt] = useState(null);
  const [selectedDealState, setSelectedDealState] = useState(null);
  const [insufficientCreditsData, setInsufficientCreditsData] = useState(null);
  const [authErrorData, setAuthErrorData] = useState(null);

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

  // Handle deal selection (Current Winner, Alternative, or any originally proposed option)
  const handleChooseDeal = async (dealOrKey) => {
    let selectedDeal;
    let isAlternative = false;

    if (typeof dealOrKey === 'string') {
      if (dealOrKey === 'alternative') {
        selectedDeal = pipelineResult?.alternative;
        isAlternative = true;
      } else {
        selectedDeal = pipelineResult?.finalWinner;
      }
    } else {
      selectedDeal = dealOrKey;
      if (
        dealOrKey?.type === 'alternative_offer' ||
        (pipelineResult?.alternative &&
          dealOrKey?.site === pipelineResult.alternative.site &&
          dealOrKey?.product_name === pipelineResult.alternative.product_name)
      ) {
        isAlternative = true;
      }
    }

    selectedDeal = {
      ...selectedDeal,
      user_approved: true,
      user_chosen_alternative: isAlternative,
      type: isAlternative ? 'alternative_offer' : (selectedDeal?.type || 'standard_offer')
    };

    const requirementsPayload = isAlternative
      ? { ...(pipelineResult?.requirements || {}), user_approved_alternative: true }
      : (pipelineResult?.requirements || {});

    setSelectedDealState(selectedDeal);
    setPhase('transaction');
    setTxStageStatuses({});
    setInsufficientCreditsData(null);
    setAuthErrorData(null);

    try {
      const txReceipt = await executeTransaction(
        selectedDeal,
        (stageId, status) => {
          setTxStageStatuses((prev) => ({ ...prev, [stageId]: status }));
        },
        requirementsPayload,
        walletData?.balance
      );
      setReceipt(txReceipt);
      setPhase('complete');
      if (onCreditsUpdated && txReceipt?.credits_balance !== undefined) {
        onCreditsUpdated(txReceipt.credits_balance);
      }
    } catch (err) {
      console.error('Transaction error:', err);
      setAuthErrorData(err.data || { reasons: [err.message] });
      if (err.code === 'INSUFFICIENT_CREDITS') {
        setInsufficientCreditsData(err.data);
      }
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
    setSelectedDealState(null);
    setInsufficientCreditsData(null);
    setAuthErrorData(null);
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

            {/* Stage 2: Shopping Results (Phase 1 UX: Current Winner, Previous Rounds, Originally Proposed Options) */}
            {phase === 'choice' && pipelineResult && (
              <div className="stage-display" style={{ width: '100%' }}>
                <ShoppingResults
                  finalWinner={pipelineResult.finalWinner}
                  alternative={pipelineResult.alternative}
                  previousRoundWinners={pipelineResult.previousRoundWinners}
                  initialOffers={pipelineResult.initialOffers}
                  onSelectDeal={handleChooseDeal}
                />
              </div>
            )}

            {/* Stage 3: Autonomous Transaction Execution */}
            {phase === 'transaction' && (
              <div className="stage-display">
                <TransactionFlow
                  stages={TRANSACTION_STAGES}
                  stageStatuses={txStageStatuses}
                  insufficientCreditsData={insufficientCreditsData}
                  authErrorData={authErrorData}
                  onIncreaseCredits={onOpenAddCredits}
                  onBackToDeals={() => {
                    setPhase('choice');
                    setInsufficientCreditsData(null);
                    setAuthErrorData(null);
                  }}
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
