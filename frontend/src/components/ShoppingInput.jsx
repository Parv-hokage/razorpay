import { useState, useEffect } from 'react';
import { ArrowRight } from 'lucide-react';
import './ShoppingInput.css';

export default function ShoppingInput({
  onSubmit,
  disabled = false,
  value: controlledValue,
  onChange: controlledOnChange,
}) {
  const [internalValue, setInternalValue] = useState('');
  const isControlled = controlledValue !== undefined;
  const value = isControlled ? controlledValue : internalValue;

  const handleChange = (e) => {
    if (isControlled && controlledOnChange) {
      controlledOnChange(e.target.value);
    } else {
      setInternalValue(e.target.value);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (trimmed && !disabled) {
      onSubmit(trimmed);
    }
  };

  return (
    <div className="shopping-input-wrapper">
      <form onSubmit={handleSubmit} className="shopping-input-container">
        <input
          type="text"
          className="shopping-input"
          placeholder="I need Avatar Whey Protein under ₹3500"
          value={value}
          onChange={handleChange}
          disabled={disabled}
          autoFocus
          id="shopping-search-input"
        />
        <button
          type="submit"
          className="shopping-input-submit"
          disabled={!value.trim() || disabled}
          aria-label="Search"
          id="shopping-search-submit-btn"
        >
          <ArrowRight size={20} />
        </button>
      </form>
    </div>
  );
}
