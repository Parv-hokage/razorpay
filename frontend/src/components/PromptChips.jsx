import './PromptChips.css';

const CHIPS = [
  'Under ₹2000',
  'Fast delivery',
  'Best value',
  "I don't care about the brand",
];

export default function PromptChips({ onChipClick }) {
  return (
    <div className="prompt-chips">
      {CHIPS.map((chip) => (
        <button
          key={chip}
          className="prompt-chip"
          onClick={() => onChipClick(chip)}
        >
          {chip}
        </button>
      ))}
    </div>
  );
}
