/**
 * backendAdapter.js
 * 
 * Isolated mock data layer simulating the real multi-agent pipeline.
 * All components consume data from this adapter.
 * 
 * Future: replace mock implementations with real HTTP calls to the backend API.
 * Component code requires zero changes when switching adapters.
 * 
 * All prices are in Indian Rupees (INR / ₹).
 */

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// --- Mock Catalogue Data ---

const MOCK_OFFERS = {
  amazon: {
    'avatar whey protein': {
      product_name: 'Avatar Whey Protein',
      site: 'Amazon',
      price: 3299,
      delivery: '2-3 days',
      stock: true,
      type: 'exact_match',
      image: null,
    },
    'noise colorfit pulse': {
      product_name: 'Noise ColorFit Pulse Grand',
      site: 'Amazon',
      price: 1499,
      delivery: '1-2 days',
      stock: true,
      type: 'exact_match',
      image: null,
    },
  },
  flipkart: {
    'avatar whey protein': {
      product_name: 'Avatar Whey Protein',
      site: 'Flipkart',
      price: 3399,
      delivery: '2-3 days',
      stock: true,
      type: 'exact_match',
      image: null,
    },
    'noise colorfit pulse': {
      product_name: 'Noise ColorFit Pulse 2 Max',
      site: 'Flipkart',
      price: 1299,
      delivery: '2-3 days',
      stock: true,
      type: 'exact_match',
      image: null,
    },
  },
};

const MOCK_ALTERNATIVES = {
  'avatar whey protein': {
    product_name: 'MuscleBlaze Biozyme Whey',
    site: 'Flipkart',
    price: 3099,
    delivery: '1-2 days',
    stock: true,
    type: 'alternative_offer',
    why_alternative: [
      'Saves ₹200 compared to the Amazon offer (₹3299 vs ₹3099)',
      'Faster delivery: arrives in 1-2 days versus 2-3 days',
    ],
  },
};

// --- Pipeline Stage Definitions ---

export const PIPELINE_STAGES = [
  { id: 'understanding', label: 'Understanding your request', agent: 'House Help' },
  { id: 'priorities', label: 'Analyzing your priorities', agent: 'Priority AI' },
  { id: 'amazon', label: 'Checking Amazon', agent: 'Amazon' },
  { id: 'flipkart', label: 'Checking Flipkart', agent: 'Flipkart' },
  { id: 'comparing', label: 'Comparing offers', agent: 'Comparing AI' },
  { id: 'bargaining', label: 'Negotiating better deals', agent: 'Bargaining AI' },
  { id: 'alternatives', label: 'Looking for better alternatives', agent: 'Alternative Detection' },
];

export const TRANSACTION_STAGES = [
  { id: 'selected', label: 'Deal selected' },
  { id: 'authorization', label: 'Authorization' },
  { id: 'payment', label: 'Payment processing' },
  { id: 'confirmed', label: 'Order confirmed' },
];

// --- Flow Visualization Data ---

export const FLOW_NODES = [
  {
    id: 'hh',
    name: 'House Help',
    shortName: 'HH',
    description: 'Your personal AI shopping assistant. Understands natural language requests and translates them into structured requirements.',
    category: 'buyer',
  },
  {
    id: 'priority',
    name: 'Priority AI',
    shortName: 'Priority',
    description: 'Extracts and ranks your buying priorities — price sensitivity, delivery urgency, brand preference — to guide the search.',
    category: 'buyer',
  },
  {
    id: 'amazon',
    name: 'Amazon',
    shortName: 'AMZ',
    description: 'Queries the Amazon marketplace for product availability, pricing, and delivery options.',
    category: 'seller',
  },
  {
    id: 'flipkart',
    name: 'Flipkart',
    shortName: 'FK',
    description: 'Queries the Flipkart marketplace for product availability, pricing, and delivery options.',
    category: 'seller',
  },
  {
    id: 'comparing',
    name: 'Comparing AI',
    shortName: 'Compare',
    description: 'Evaluates all seller offers against your priorities using a multi-criteria decision engine to determine the initial winner.',
    category: 'intelligence',
  },
  {
    id: 'bargaining',
    name: 'Bargaining AI',
    shortName: 'Bargain',
    description: 'Negotiates with losing sellers to beat the current best offer — counter-offers, bulk pricing, or alternative products.',
    category: 'intelligence',
  },
  {
    id: 'alternative',
    name: 'Alternative Detection',
    shortName: 'Alt',
    description: 'Identifies genuinely better alternatives discovered during bargaining — different products that may offer better value.',
    category: 'intelligence',
  },
  {
    id: 'choice',
    name: 'User Choice',
    shortName: 'Choice',
    description: 'When alternatives exist, you choose between the exact requested product and the AI-discovered alternative.',
    category: 'user',
  },
  {
    id: 'auth',
    name: 'Authorization',
    shortName: 'Auth',
    description: 'Validates that the selected deal satisfies all constraints — budget, delivery time, product match, and stock availability.',
    category: 'security',
  },
  {
    id: 'payment',
    name: 'DemoAutoPay',
    shortName: 'Pay',
    description: 'Executes the autonomous payment and places the order with the winning seller.',
    category: 'payment',
  },
];

// --- Main Pipeline Execution ---

/**
 * Simulates the full shopping pipeline.
 * Calls onStageChange for each pipeline stage.
 * Returns the full result set.
 * 
 * @param {string} prompt - User's natural language shopping request
 * @param {function} onStageChange - Callback: (stageId, status) where status is 'active' | 'complete'
 * @returns {Promise<object>} Full pipeline result
 */
export async function submitShoppingRequest(prompt, onStageChange) {
  const normalizedPrompt = prompt.toLowerCase().trim();

  // Try real backend API first
  let backendPromise = null;
  try {
    backendPromise = fetch('http://127.0.0.1:8000/api/shopping', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt }),
    }).then(async (res) => {
      if (res.ok) {
        return await res.json();
      }
      return null;
    }).catch(() => null);
  } catch {
    backendPromise = Promise.resolve(null);
  }

  // Animate through pipeline stages for engaging multi-agent UX
  onStageChange('understanding', 'active');
  await delay(600);
  onStageChange('understanding', 'complete');

  onStageChange('priorities', 'active');
  await delay(500);
  onStageChange('priorities', 'complete');

  onStageChange('amazon', 'active');
  await delay(700);
  onStageChange('amazon', 'complete');

  onStageChange('flipkart', 'active');
  await delay(600);
  onStageChange('flipkart', 'complete');

  onStageChange('comparing', 'active');
  await delay(700);
  onStageChange('comparing', 'complete');

  onStageChange('bargaining', 'active');
  await delay(800);
  onStageChange('bargaining', 'complete');

  onStageChange('alternatives', 'active');
  await delay(500);
  onStageChange('alternatives', 'complete');

  // Check if real backend returned data
  const realBackendData = await backendPromise;
  if (realBackendData && realBackendData.finalWinner) {
    return realBackendData;
  }

  // --- Fallback Quantity-Aware Simulation (when backend server offline) ---
  const qtyMatch = normalizedPrompt.match(/(\d+)\s*(?:packets?|bottles?|units?|items?|pcs?|kg)?/i);
  const quantity = qtyMatch ? Math.max(1, parseInt(qtyMatch[1], 10)) : 1;

  let productKey = 'avatar whey protein';
  if (normalizedPrompt.includes('noise') || normalizedPrompt.includes('colorfit')) {
    productKey = 'noise colorfit pulse';
  }

  const isBrandFlexible =
    normalizedPrompt.includes("don't care") ||
    normalizedPrompt.includes("brand flexible") ||
    normalizedPrompt.includes("any brand") ||
    normalizedPrompt.includes("doesn't matter");

  // Amazon pricing with bulk discount rules
  let amazonUnit = 3299;
  let amazonTotal = amazonUnit * quantity;
  let amazonBulkDiscount = 0;
  let amazonDiscountAmount = 0;
  if (productKey === 'avatar whey protein') {
    if (quantity === 2) {
      amazonBulkDiscount = 5;
      amazonDiscountAmount = Math.round(amazonTotal * 0.05 * 100) / 100;
      amazonTotal = Math.round((amazonTotal - amazonDiscountAmount) * 100) / 100;
      amazonUnit = Math.round((amazonTotal / 2) * 100) / 100;
    }
  } else {
    amazonUnit = 1499;
    amazonTotal = 1499 * quantity;
  }

  // Flipkart pricing (exact catalogue, no bulk discount)
  let flipkartUnit = productKey === 'avatar whey protein' ? 3399 : 1299;
  let flipkartTotal = flipkartUnit * quantity;

  // MuscleBlaze Alternative (exact catalogue, no bulk discount)
  let altUnit = 3099;
  let altTotal = altUnit * quantity;

  const amazonOffer = {
    site: 'Amazon',
    product_name: productKey === 'avatar whey protein' ? 'Avatar Whey Protein' : 'Noise ColorFit Pulse Grand',
    price: Math.round(amazonTotal),
    total_price: amazonTotal,
    unit_price: amazonUnit,
    quantity,
    bulk_discount_percent: amazonBulkDiscount,
    discount_amount: amazonDiscountAmount,
    delivery: '2-3 days',
    stock: true,
  };

  const flipkartOffer = {
    site: 'Flipkart',
    product_name: productKey === 'avatar whey protein' ? 'Avatar Whey Protein' : 'Noise ColorFit Pulse 2 Max',
    price: flipkartTotal,
    total_price: flipkartTotal,
    unit_price: flipkartUnit,
    quantity,
    bulk_discount_percent: 0,
    discount_amount: 0,
    delivery: '2-3 days',
    stock: true,
  };

  const initialOffers = [
    {
      ...amazonOffer,
      isInitialWinner: true,
      why_lost: null,
    },
    {
      ...flipkartOffer,
      isInitialWinner: false,
      why_lost: `Not selected because it was ₹${(flipkartTotal - amazonTotal).toLocaleString('en-IN')} more expensive than Amazon (₹${flipkartTotal.toLocaleString('en-IN')} vs ₹${amazonTotal.toLocaleString('en-IN')}) with similar delivery (${flipkartOffer.delivery}).`,
    },
  ];

  let finalWinner = { ...amazonOffer };
  let alternative = null;
  let previousRoundWinners = [];

  if (isBrandFlexible && productKey === 'avatar whey protein') {
    finalWinner = {
      site: 'Flipkart',
      product_name: 'MuscleBlaze Biozyme Whey',
      price: altTotal,
      total_price: altTotal,
      unit_price: altUnit,
      quantity,
      delivery: '1-2 days',
      stock: true,
      why_won: [
        `Lowest total price for ${quantity} units (₹${altTotal.toLocaleString('en-IN')} vs Amazon ₹${amazonTotal.toLocaleString('en-IN')})`,
        `Faster delivery: 1-2 days directly from Flipkart`,
        `Satisfies buyer's brand-flexible priority criteria`,
      ],
    };
    previousRoundWinners = [
      {
        round: 1,
        title: 'Round 1: Initial Selection',
        deal: { ...amazonOffer },
        reason: `Selected by Comparing AI in Round 1 for lowest initial price (₹${amazonTotal.toLocaleString('en-IN')}) before bargaining superseded it.`,
      },
    ];
  } else if (productKey === 'avatar whey protein') {
    const totalSavings = Math.round((amazonTotal - altTotal) * 100) / 100;
    alternative = {
      type: 'alternative_offer',
      site: 'Flipkart',
      product_name: 'MuscleBlaze Biozyme Whey',
      price: altTotal,
      total_price: altTotal,
      unit_price: altUnit,
      quantity,
      delivery: '1-2 days',
      stock: true,
      why_alternative: [
        `Saves ₹${totalSavings.toLocaleString('en-IN')} total on ${quantity} units compared to Amazon's offer (₹${altTotal.toLocaleString('en-IN')} vs ₹${amazonTotal.toLocaleString('en-IN')}).`,
        `Faster delivery: arrives in 1-2 days versus 2-3 days.`,
      ],
    };

    finalWinner.why_won = [
      `Lowest verified price for the exact requested product (${finalWinner.site} @ ₹${finalWinner.price.toLocaleString('en-IN')})`,
      `Delivery timeline of ${finalWinner.delivery} directly from ${finalWinner.site}`,
      `In stock with verified authentic source on ${finalWinner.site}`,
    ];
    if (amazonBulkDiscount > 0) {
      finalWinner.why_won.unshift(`Includes ${amazonBulkDiscount}% bulk discount for ${quantity} units (saved ₹${amazonDiscountAmount})`);
    }
  }

  let hhExplanation = '';
  if (alternative) {
    hhExplanation =
      `I found the exact product you requested: ${finalWinner.product_name} on ${finalWinner.site} for ₹${finalWinner.price} with delivery in ${finalWinner.delivery}. ` +
      `However, I also discovered a better alternative — ${alternative.product_name} on ${alternative.site} for ₹${alternative.price} with faster delivery in ${alternative.delivery}. ` +
      `That saves you ₹${Math.round(finalWinner.price - alternative.price)}. Which would you prefer?`;
  } else {
    hhExplanation =
      `Great news! I found ${finalWinner.product_name} on ${finalWinner.site} for ₹${finalWinner.price} with delivery in ${finalWinner.delivery}. ` +
      `This is the best available deal across all sellers.`;
  }

  return {
    userPrompt: prompt,
    requirements: {
      product_name: finalWinner.product_name,
      price_range: { min: null, max: null },
      preferences: { quantity },
    },
    priorities: { emphasis: 'value', brand_flexible: isBrandFlexible },
    sellerOffers: { amazon: amazonOffer, flipkart: flipkartOffer },
    initialOffers,
    initialWinner: { ...amazonOffer },
    finalWinner,
    alternative,
    previousRoundWinners,
    hhExplanation,
  };
}

// In-memory fallback wallet for offline simulation
let fallbackWalletBalance = 7100.0;
let fallbackTransactions = [
  {
    id: 'tx_init',
    type: 'credit',
    amount: 7100.0,
    description: 'Demo Starting Balance',
    balance_after: 7100.0,
    timestamp: new Date().toISOString().replace('T', ' ').slice(0, 19)
  }
];

/**
 * Fetches the current Sanchay demo credit wallet status.
 */
export async function getWalletData() {
  try {
    const res = await fetch('http://127.0.0.1:8000/api/credits');
    if (res.ok) {
      const data = await res.json();
      fallbackWalletBalance = data.balance;
      return data;
    }
  } catch {
    // Fallback to in-memory state
  }

  return {
    balance: fallbackWalletBalance,
    currency: 'INR',
    transactions: [...fallbackTransactions]
  };
}

/**
 * Adds demo credits to the Sanchay wallet.
 */
export async function addWalletCredits(amount, description = 'Credits Added') {
  const numAmount = Math.max(0, Number(amount));
  try {
    const res = await fetch('http://127.0.0.1:8000/api/credits/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ amount: numAmount, description }),
    });
    if (res.ok) {
      const data = await res.json();
      fallbackWalletBalance = data.new_balance;
      return data;
    }
  } catch {
    // Fallback
  }

  fallbackWalletBalance = Math.round((fallbackWalletBalance + numAmount) * 100) / 100;
  const tx = {
    id: `tx_${Date.now()}`,
    type: 'credit',
    amount: numAmount,
    description,
    balance_after: fallbackWalletBalance,
    timestamp: new Date().toISOString().replace('T', ' ').slice(0, 19)
  };
  fallbackTransactions.unshift(tx);

  return {
    success: true,
    added_amount: numAmount,
    new_balance: fallbackWalletBalance,
    transaction: tx
  };
}

/**
 * Executes the transaction flow after user selects an offer.
 * Strictly verifies Sanchay Credits during the Authorization step before payment.
 * 
 * @param {object} selectedDeal - The chosen deal object
 * @param {function} onStageChange - Callback: (stageId, status)
 * @param {object} requirements - Original buyer requirements
 * @returns {Promise<object>} Transaction receipt
 */
export async function executeTransaction(selectedDeal, onStageChange, requirements = {}, currentWalletBalance = null) {
  // 1. Deal Selected
  onStageChange('selected', 'active');
  await delay(250);
  onStageChange('selected', 'complete');

  // 2. Authorization Step
  onStageChange('authorization', 'active');

  const payableTotal = Number(selectedDeal.total_price || selectedDeal.final_total || selectedDeal.price || 0);
  const effectiveBalance = (currentWalletBalance !== null && currentWalletBalance !== undefined)
    ? Number(currentWalletBalance)
    : fallbackWalletBalance;

  // Send transaction request to real backend
  let realResult = null;
  let authError = null;

  try {
    const res = await fetch('http://127.0.0.1:8000/api/transaction', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        deal: selectedDeal,
        requirements: requirements || { product_name: selectedDeal.product_name },
        wallet_balance: effectiveBalance,
      }),
    });

    const data = await res.json();

    if (!res.ok) {
      if (data.status === 'INSUFFICIENT_CREDITS') {
        authError = {
          code: 'INSUFFICIENT_CREDITS',
          orderTotal: data.order_total || payableTotal,
          availableCredits: data.available_credits ?? effectiveBalance,
          creditsNeeded: data.credits_needed ?? Math.max(0, Math.round((payableTotal - effectiveBalance) * 100) / 100),
          reasons: data.reasons || ['Not enough Sanchay Credits.']
        };
      } else {
        authError = {
          code: 'REQUIRES_PERMISSION',
          reasons: data.reasons || ['Transaction requires user permission.']
        };
      }
    } else {
      realResult = data;
    }
  } catch {
    // Backend offline fallback simulation
    if (effectiveBalance < payableTotal) {
      authError = {
        code: 'INSUFFICIENT_CREDITS',
        orderTotal: payableTotal,
        availableCredits: effectiveBalance,
        creditsNeeded: Math.round((payableTotal - effectiveBalance) * 100) / 100,
        reasons: [
          `Not enough Sanchay Credits. Order total is ₹${payableTotal.toLocaleString('en-IN')}, but available balance is ₹${effectiveBalance.toLocaleString('en-IN')}.`
        ]
      };
    }
  }

  // If authorization failed (e.g. insufficient credits)
  if (authError) {
    await delay(400);
    onStageChange('authorization', 'error');
    // Crucial: payment & confirmed stages MUST NOT execute
    const err = new Error(authError.reasons[0] || 'Authorization failed');
    err.code = authError.code;
    err.data = authError;
    throw err;
  }

  // Authorization succeeded
  await delay(500);
  onStageChange('authorization', 'complete');

  // 3. Payment Step
  onStageChange('payment', 'active');
  await delay(600);
  onStageChange('payment', 'complete');

  // 4. Order Confirmed
  onStageChange('confirmed', 'active');
  await delay(350);
  onStageChange('confirmed', 'complete');

  if (realResult && realResult.receipt) {
    if (realResult.credits_balance !== undefined) {
      fallbackWalletBalance = realResult.credits_balance;
    }
    return {
      ...realResult.receipt,
      credits_balance: realResult.credits_balance,
      wallet: realResult.wallet
    };
  }

  // Offline fallback success simulation (deduct credits)
  fallbackWalletBalance = Math.round((effectiveBalance - payableTotal) * 100) / 100;
  fallbackTransactions.unshift({
    id: `tx_${Date.now()}`,
    type: 'debit',
    amount: payableTotal,
    description: `${selectedDeal.product_name} (${selectedDeal.site})`,
    balance_after: fallbackWalletBalance,
    timestamp: new Date().toISOString().replace('T', ' ').slice(0, 19)
  });

  const sitePrefix = selectedDeal.site === 'Amazon' ? 'AMZ' : 'FLI';
  return {
    status: 'SUCCESS',
    order_id: `ORD-${sitePrefix}-${Math.round(payableTotal)}`,
    site: selectedDeal.site,
    product_name: selectedDeal.product_name,
    price: payableTotal,
    total_price: payableTotal,
    unit_price: selectedDeal.unit_price,
    quantity: selectedDeal.quantity || 1,
    delivery: selectedDeal.delivery,
    payment_mode: 'demo_autopay',
    credits_balance: fallbackWalletBalance
  };
}
