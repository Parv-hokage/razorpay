import { Search, ShoppingBag, User } from 'lucide-react';
import './Navbar.css';

export default function Navbar({ onFlowOpen }) {
  return (
    <nav className="navbar">
      <a href="/" className="navbar-brand">
        <span className="navbar-brand-mark">S</span>
        Sanchay
      </a>

      <ul className="navbar-links">
        <li><button className="navbar-link">Shop</button></li>
        <li><button className="navbar-link">Categories</button></li>
        <li><button className="navbar-link">How it works</button></li>
      </ul>

      <div className="navbar-actions">
        <button className="navbar-action-btn" aria-label="Search">
          <Search size={18} />
        </button>
        <button className="navbar-action-btn" aria-label="Sign in">
          <User size={18} />
          <span>Sign in</span>
        </button>
        <button className="navbar-action-btn" aria-label="Cart">
          <ShoppingBag size={18} />
        </button>
        <button className="navbar-flow-btn" onClick={onFlowOpen}>
          AI Flow
        </button>
      </div>
    </nav>
  );
}
