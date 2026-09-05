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

  // Determine which product the user wants
  let productKey = 'avatar whey protein'; // default demo
  if (normalizedPrompt.includes('noise') || normalizedPrompt.includes('colorfit')) {
    productKey = 'noise colorfit pulse';
  }

  const results = {
    userPrompt: prompt,
    requirements: {
      product_name: productKey === 'avatar whey protein' ? 'Avatar Whey Protein' : 'Noise ColorFit Pulse Grand',
      price_range: { min: null, max: null },
      preferences: {},
    },
    priorities: null,
    sellerOffers: {},
    initialWinner: null,
    finalWinner: null,
    alternative: null,
    hhExplanation: '',
  };

  // Extract price from prompt
  const priceMatch = normalizedPrompt.match(/(?:under|below|max|upto|up to|<)\s*(?:₹|rs\.?|inr)?\s*(\d+)/i);
  if (priceMatch) {
    results.requirements.price_range.max = parseInt(priceMatch[1], 10);
  }

  // Stage 1: Understanding
  onStageChange('understanding', 'active');
  await delay(800);
  onStageChange('understanding', 'complete');

  // Stage 2: Priorities
  onStageChange('priorities', 'active');
  await delay(600);
  results.priorities = { emphasis: 'value', brand_flexible: false };
  onStageChange('priorities', 'complete');

  // Stage 3: Amazon
  onStageChange('amazon', 'active');
  await delay(900);
  results.sellerOffers.amazon = MOCK_OFFERS.amazon[productKey] || null;
  onStageChange('amazon', 'complete');

  // Stage 4: Flipkart
  onStageChange('flipkart', 'active');
  await delay(700);
  results.sellerOffers.flipkart = MOCK_OFFERS.flipkart[productKey] || null;
  onStageChange('flipkart', 'complete');

  // Stage 5: Comparing
  onStageChange('comparing', 'active');
  await delay(1000);
  // Pick the cheaper exact-match offer
  const amazonOffer = results.sellerOffers.amazon;
  const flipkartOffer = results.sellerOffers.flipkart;
  if (amazonOffer && flipkartOffer) {
    results.initialWinner = amazonOffer.price <= flipkartOffer.price
      ? { ...amazonOffer }
      : { ...flipkartOffer };
  } else {
    results.initialWinner = amazonOffer ? { ...amazonOffer } : { ...flipkartOffer };
  }
  results.finalWinner = { ...results.initialWinner };
  onStageChange('comparing', 'complete');

  // Stage 6: Bargaining
  onStageChange('bargaining', 'active');
  await delay(1200);
  onStageChange('bargaining', 'complete');

  // Stage 7: Alternative Detection
  onStageChange('alternatives', 'active');
  await delay(800);
  const alt = MOCK_ALTERNATIVES[productKey] || null;
  if (alt) {
    results.alternative = { ...alt };
  }
  onStageChange('alternatives', 'complete');

  // HH Explanation
  if (results.alternative) {
    const fw = results.finalWinner;
    const al = results.alternative;
    results.hhExplanation =
      `I found the exact product you requested: ${fw.product_name} on ${fw.site} for ₹${fw.price} with delivery in ${fw.delivery}. ` +
      `However, I also discovered a better alternative — ${al.product_name} on ${al.site} for ₹${al.price} with faster delivery in ${al.delivery}. ` +
      `That saves you ₹${fw.price - al.price}. Which would you prefer?`;
  } else {
    const fw = results.finalWinner;
    results.hhExplanation =
      `Great news! I found ${fw.product_name} on ${fw.site} for ₹${fw.price} with delivery in ${fw.delivery}. ` +
      `This is the best available deal across all sellers.`;
  }

  return results;
}

/**
 * Simulates the transaction flow after user selects an offer.
 * 
 * @param {object} selectedDeal - The chosen deal object
 * @param {function} onStageChange - Callback: (stageId, status)
 * @returns {Promise<object>} Transaction receipt
 */
export async function executeTransaction(selectedDeal, onStageChange) {
  // Deal Selected
  onStageChange('selected', 'active');
  await delay(400);
  onStageChange('selected', 'complete');

  // Authorization
  onStageChange('authorization', 'active');
  await delay(1000);
  onStageChange('authorization', 'complete');

  // Payment
  onStageChange('payment', 'active');
  await delay(1200);
  onStageChange('payment', 'complete');

  // Order Confirmed
  onStageChange('confirmed', 'active');
  await delay(500);
  onStageChange('confirmed', 'complete');

  const sitePrefix = selectedDeal.site === 'Amazon' ? 'AMZ' : 'FLI';
  return {
    status: 'SUCCESS',
    order_id: `ORD-${sitePrefix}-${selectedDeal.price}`,
    site: selectedDeal.site,
    product_name: selectedDeal.product_name,
    price: selectedDeal.price,
    delivery: selectedDeal.delivery,
    payment_mode: 'demo_autopay',
  };
}
