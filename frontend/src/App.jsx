import { useState } from 'react';
import Navbar from './components/Navbar';
import FlowPanel from './components/FlowPanel';
import Home from './pages/Home';

export default function App() {
  const [flowOpen, setFlowOpen] = useState(false);

  return (
    <div className="app-container">
      <Navbar onFlowOpen={() => setFlowOpen(true)} />
      <Home onFlowOpen={() => setFlowOpen(true)} />
      <FlowPanel isOpen={flowOpen} onClose={() => setFlowOpen(false)} />
    </div>
  );
}
