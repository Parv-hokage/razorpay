import { useState, useEffect, useCallback } from 'react';
import Navbar from './components/Navbar';
import FlowPanel from './components/FlowPanel';
import CreditsModal from './components/CreditsModal';
import Home from './pages/Home';
import DeveloperPitch from './pages/DeveloperPitch/DeveloperPitch';
import PitchKeynote from './pages/PitchKeynote/PitchKeynote';
import { getWalletData } from './services/backendAdapter';

export default function App() {
  const [viewMode, setViewMode] = useState(() => {
    if (typeof window !== 'undefined') {
      const path = window.location.pathname.toLowerCase();
      const hash = window.location.hash.toLowerCase();
      if (path === '/pitch' || hash === '#pitch') {
        return 'pitch';
      }
      if (path === '/developer' || hash === '#developer') {
        return 'developer';
      }
    }
    return 'shopping';
  });

  const [flowOpen, setFlowOpen] = useState(false);
  const [creditsModalOpen, setCreditsModalOpen] = useState(false);
  const [walletData, setWalletData] = useState({ balance: 7100, transactions: [] });

  // Sync hash changes
  useEffect(() => {
    const handleHashChange = () => {
      const hash = window.location.hash.toLowerCase();
      if (hash === '#pitch') {
        setViewMode('pitch');
      } else if (hash === '#developer') {
        setViewMode('developer');
      } else if (hash === '#shop' || hash === '') {
        setViewMode('shopping');
      }
    };
    window.addEventListener('hashchange', handleHashChange);
    return () => window.removeEventListener('hashchange', handleHashChange);
  }, []);

  const refreshWallet = useCallback(async () => {
    try {
      const data = await getWalletData();
      if (data) {
        setWalletData(data);
      }
    } catch (err) {
      console.error('Failed to fetch wallet data:', err);
    }
  }, []);

  useEffect(() => {
    refreshWallet();
  }, [refreshWallet]);

  const handleCreditsUpdated = (newBalance) => {
    if (newBalance !== undefined) {
      setWalletData((prev) => ({ ...prev, balance: newBalance }));
    }
    refreshWallet();
  };

  const handleSwitchToKeynote = () => {
    window.location.hash = 'pitch';
    setViewMode('pitch');
  };

  const handleSwitchToDeveloper = () => {
    window.location.hash = 'developer';
    setViewMode('developer');
  };

  const handleReturnToShopping = () => {
    window.location.hash = 'shop';
    setViewMode('shopping');
  };

  if (viewMode === 'pitch') {
    return (
      <PitchKeynote
        onSwitchToDeveloper={handleSwitchToDeveloper}
        onReturnToShopping={handleReturnToShopping}
      />
    );
  }

  if (viewMode === 'developer') {
    return (
      <DeveloperPitch 
        onReturnToShopping={handleReturnToShopping}
        onSwitchToKeynote={handleSwitchToKeynote}
      />
    );
  }

  return (
    <div className="app-container">
      <Navbar
        onFlowOpen={() => setFlowOpen(true)}
        creditsBalance={walletData.balance}
        onOpenCredits={() => setCreditsModalOpen(true)}
        onOpenPitch={handleSwitchToKeynote}
        onOpenDeveloper={handleSwitchToDeveloper}
      />
      <Home
        onFlowOpen={() => setFlowOpen(true)}
        walletData={walletData}
        onCreditsUpdated={handleCreditsUpdated}
        onOpenAddCredits={() => setCreditsModalOpen(true)}
      />
      <FlowPanel isOpen={flowOpen} onClose={() => setFlowOpen(false)} />
      <CreditsModal
        isOpen={creditsModalOpen}
        onClose={() => setCreditsModalOpen(false)}
        walletData={walletData}
        onCreditsUpdated={handleCreditsUpdated}
      />
    </div>
  );
}
