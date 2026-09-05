import './Navbar.css';

export default function Navbar({ creditsBalance, onOpenCredits, onOpenPitch, onOpenDeveloper }) {
  return (
    <nav className="navbar">
      <a href="/" className="navbar-brand">
        <span className="navbar-brand-mark">S</span>
        Sanchay
      </a>

      <ul className="navbar-links">
        <li><button className="navbar-link active">Shop</button></li>
        <li><button className="navbar-link" onClick={onOpenPitch}>Pitch Keynote</button></li>
        <li><button className="navbar-link" onClick={onOpenDeveloper}>Architecture</button></li>
      </ul>

      <div className="navbar-actions">
        {/* Sanchay Credits Balance Display */}
        <div className="navbar-credits-pill" onClick={onOpenCredits} title="Click to view wallet details">
          <div className="navbar-credits-data">
            <span className="navbar-credits-label">Sanchay Credits</span>
            <span className="navbar-credits-amount">
              ₹{Number(creditsBalance ?? 5000).toLocaleString('en-IN', { minimumFractionDigits: 0, maximumFractionDigits: 2 })}
            </span>
          </div>
          <button
            className="navbar-add-credits-btn"
            onClick={(e) => {
              e.stopPropagation();
              if (onOpenCredits) onOpenCredits();
            }}
          >
            + Add Credits
          </button>
        </div>
      </div>
    </nav>
  );
}
