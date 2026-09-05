/**
 * pitchData.js
 * Ground-truth architecture dataset, agent profiles, technical references,
 * and 12-stage cinematic execution flow for Sanchay Developer Pitch page.
 */

export const AGENT_PROFILES = [
  {
    id: 'nova',
    name: 'NOVA',
    title: 'Intent AI',
    badge: 'Query Structuring',
    file: 'hh/hh.py',
    classSymbol: 'HH.create_query()',
    model: 'Groq / openai/gpt-oss-120b',
    description: 'Translates natural language buyer prompts into strict, canonical 3-key JSON queries.',
    accent: '#00F0FF',
    stageIndices: [0],
  },
  {
    id: 'prism',
    name: 'PRISM',
    title: 'Priority AI · M2',
    badge: 'Importance Profiling',
    file: 'hh/priorities.py',
    classSymbol: 'PriorityAI.extract()',
    model: 'Groq / openai/gpt-oss-120b',
    description: 'Dynamically extracts buyer priority weights (price, delivery, rating, authenticity) without hallucinating unexpressed criteria.',
    accent: '#818CF8',
    stageIndices: [1],
  },
  {
    id: 'atlas',
    name: 'ATLAS',
    title: 'Decision AI · M1',
    badge: 'Proposal Engine',
    file: 'hh/decision.py',
    classSymbol: 'DecisionAI.decide()',
    model: 'Groq / openai/gpt-oss-120b',
    description: 'Evaluates candidate seller offers against buyer priorities to propose the initial candidate winner.',
    accent: '#38BDF8',
    stageIndices: [4],
  },
  {
    id: 'aegis',
    name: 'AEGIS',
    title: 'Judge AI · M1',
    badge: 'Adversarial Verifier',
    file: 'hh/judge.py',
    classSymbol: 'JudgeAI.judge()',
    model: 'Groq / openai/gpt-oss-120b',
    description: 'HERO COMPONENT. Independently reviews ATLAS\'s proposal. Does NOT blindly trust decisions. Emits verified approval or enforced corrected winner.',
    accent: '#10B981',
    isHero: true,
    stageIndices: [5],
  },
  {
    id: 'amazon_seller',
    name: 'AMAZON NEGOTIATOR',
    title: 'Seller Agent · :8001',
    badge: 'Service-First Merchant',
    file: 'AMAZON/amazon_bargaining.py',
    classSymbol: 'AmazonBargaining.generate_counter_offer()',
    model: 'Groq / openai/gpt-oss-120b',
    description: 'Autonomous seller engine deployed on port 8001. Enforces 5% bulk discount for quantity 2 and prime delivery advantages.',
    accent: '#F59E0B',
    stageIndices: [2, 3],
  },
  {
    id: 'flipkart_seller',
    name: 'FLIPKART NEGOTIATOR',
    title: 'Seller Agent · :8002',
    badge: 'Value-First Merchant',
    file: 'FLIPKART/flipkart_bargaining.py',
    classSymbol: 'FlipkartBargaining.generate_counter_offer()',
    model: 'Groq / openai/gpt-oss-120b',
    description: 'Autonomous seller engine deployed on port 8002. Discovers high-value catalogue alternatives (MuscleBlaze Biozyme Whey).',
    accent: '#EC4899',
    stageIndices: [2, 3, 6, 7],
  },
  {
    id: 'orion',
    name: 'ORION',
    title: 'Buyer Bargaining AI · M3',
    badge: 'Bargaining Arbitrator',
    file: 'hh/bargaining_ai.py',
    classSymbol: 'BargainingAI.evaluate_counter_offer()',
    model: 'Groq / openai/gpt-oss-120b',
    description: 'HERO COMPONENT. Evaluates seller counter-offers from the buyer perspective. Distinguishes exact-product wins from better-value alternatives.',
    accent: '#A855F7',
    isHero: true,
    stageIndices: [8],
  },
];

export const NETWORK_NODES = [
  {
    id: 'sanchay',
    name: 'SANCHAY CORE',
    role: 'Autonomous Buyer Agent',
    port: 8000,
    file: 'hh/server.py',
    url: 'http://127.0.0.1:8000',
    status: 'LIVE',
    type: 'core',
  },
  {
    id: 'amazon',
    name: 'AMAZON SERVICE',
    role: 'Independent Merchant API',
    port: 8001,
    file: 'AMAZON/server.py',
    url: 'http://127.0.0.1:8001',
    status: 'LIVE',
    type: 'merchant',
  },
  {
    id: 'flipkart',
    name: 'FLIPKART SERVICE',
    role: 'Independent Merchant API',
    port: 8002,
    file: 'FLIPKART/server.py',
    url: 'http://127.0.0.1:8002',
    status: 'LIVE',
    type: 'merchant',
  },
];

export const STAGES = [
  {
    id: 1,
    number: '01',
    name: 'UNDERSTAND',
    agentId: 'nova',
    agentName: 'NOVA',
    agentRole: 'Intent AI',
    subtitle: 'Natural Language to Canonical 3-Key JSON',
    pitchNarrative: 'The user speaks naturally: "I need 2 packets of Avatar Whey Protein under ₹7,000 within 2 days." NOVA parses constraints into structured requirements without inventing unmentioned requirements.',
    technicalDetails: {
      file: 'hh/hh.py',
      symbol: 'HH.create_query(user_prompt)',
      protocol: 'Groq LLM (openai/gpt-oss-120b)',
      input: '"I need 2 packets of Avatar Whey Protein under 7000 within 2 days"',
      output: {
        product_name: 'Avatar Whey Protein',
        price_range: { min: null, max: 7000 },
        preferences: { quantity: 2, max_delivery_days: 2 }
      }
    }
  },
  {
    id: 2,
    number: '02',
    name: 'PRIORITIZE',
    agentId: 'prism',
    agentName: 'PRISM',
    agentRole: 'Priority AI · M2',
    subtitle: 'Extracting Buyer Importance Weights',
    pitchNarrative: 'PRISM analyzes the buyer\'s words to determine what matters. Does the buyer care about speed? Price? Authenticity? PRISM extracts a dynamic priority profile used throughout arbitration.',
    technicalDetails: {
      file: 'hh/priorities.py',
      symbol: 'PriorityAI.extract(original_request, requirements)',
      protocol: 'Dynamic Importance Analysis',
      input: 'Request & Structured Requirements',
      output: {
        price: 'high',
        delivery: 'high',
        authenticity: 'medium'
      }
    }
  },
  {
    id: 3,
    number: '03',
    name: 'CONNECT',
    agentId: 'sanchay',
    agentName: 'SANCHAY NETWORK',
    agentRole: 'Universal Endpoint Bridge',
    subtitle: 'Real HTTP Dispatch to Independent Merchants',
    pitchNarrative: 'Amazon and Flipkart are not UI mocks. They are independently deployed HTTP services running on ports 8001 and 8002. Sanchay broadcasts query payloads concurrently over real network protocols.',
    technicalDetails: {
      file: 'endpoint/endpoint.py',
      symbol: 'Endpoint.post(payload)',
      protocol: 'HTTP POST (requests.post)',
      connections: [
        { target: 'Amazon', port: 8001, route: 'POST http://127.0.0.1:8001/' },
        { target: 'Flipkart', port: 8002, route: 'POST http://127.0.0.1:8002/' }
      ]
    }
  },
  {
    id: 4,
    number: '04',
    name: 'OFFERS',
    agentId: 'amazon_seller',
    agentName: 'MERCHANT ENGINES',
    agentRole: 'Amazon (:8001) & Flipkart (:8002)',
    subtitle: 'Independent Catalogue Lookup & Bulk Pricing',
    pitchNarrative: 'Both merchants compute quotes. Amazon detects quantity = 2 and triggers its business rule: 5% bulk discount (₹3,299 → ₹3,134.05/unit = ₹6,268.10). Flipkart quotes ₹3,399/unit (₹6,798 total).',
    technicalDetails: {
      file: 'AMAZON/amazon.py & FLIPKART/flipkart.py',
      symbol: 'Shopkeeper.receive(payload) → Catalogue',
      amazonOffer: {
        site: 'Amazon',
        product: 'Avatar Whey Protein',
        unit_price: 3134.05,
        total_price: 6268.10,
        bulk_discount: '5%',
        delivery: '2-3 days'
      },
      flipkartOffer: {
        site: 'Flipkart',
        product: 'Avatar Whey Protein',
        unit_price: 3399.00,
        total_price: 6798.00,
        bulk_discount: 'None',
        delivery: '2-3 days'
      }
    }
  },
  {
    id: 5,
    number: '05',
    name: 'DECIDE',
    agentId: 'atlas',
    agentName: 'ATLAS',
    agentRole: 'Decision AI · M1',
    subtitle: 'Candidate Offer Evaluation & Proposal',
    pitchNarrative: 'ATLAS weighs the competing seller offers against PRISM\'s high-price and delivery priorities. It chooses Amazon at ₹6,268 as the candidate winner. But this proposal is NOT yet trusted.',
    technicalDetails: {
      file: 'hh/decision.py',
      symbol: 'DecisionAI.decide(ShoppingContext)',
      protocol: 'M1 Proposal Phase',
      proposedWinner: {
        site: 'Amazon',
        product_name: 'Avatar Whey Protein',
        price: 6268,
        delivery: '2-3 days',
        stock: true
      },
      reasoning: 'Amazon offers the lowest total verified price (₹6,268 vs Flipkart ₹6,798) with verified 5% bulk discount for 2 units and identical 2-3 day delivery timeframe.'
    }
  },
  {
    id: 6,
    number: '06',
    name: 'JUDGE',
    agentId: 'aegis',
    agentName: 'AEGIS',
    agentRole: 'Judge AI · M1 · ADVERSARIAL VERIFIER',
    subtitle: 'Independent Anti-Hallucination Verification',
    isHero: true,
    pitchNarrative: 'HERO MOMENT: AEGIS does not blindly trust ATLAS. AEGIS independently reviews all candidate offers, hard budget limits, and priorities. Only after rigorous verification does AEGIS issue: APPROVED.',
    technicalDetails: {
      file: 'hh/judge.py',
      symbol: 'JudgeAI.judge(context, proposed_winner, reasoning)',
      protocol: 'Adversarial Double-Check Principle',
      verdict: 'approved',
      reasoning: 'Independently confirmed: Amazon price of ₹6,268 strictly satisfies max budget limit (₹7,000), aligns with high price priority, matches verified seller payload, and contains no hallucinations.',
      decisionPair: {
        proposer: 'ATLAS (Decision AI)',
        verifier: 'AEGIS (Judge AI)',
        result: 'VERIFIED & APPROVED'
      }
    }
  },
  {
    id: 7,
    number: '07',
    name: 'TOURNAMENT',
    agentId: 'orion',
    agentName: 'TOURNAMENT ORCHESTRATOR',
    agentRole: 'Multi-Challenger Sequencing',
    subtitle: 'Dispatching Winning Offer to Challenger',
    pitchNarrative: 'Round 1 is over, but Sanchay doesn\'t stop at comparing. Sanchay launches an active tournament: it takes Amazon\'s winning ₹6,268 offer and sends it to Flipkart to see if Flipkart can beat it.',
    technicalDetails: {
      file: 'hh/tournament.py',
      symbol: 'Tournament.run() → Sequential Challenger Round',
      challengerPayload: {
        original_requirement: { product_name: 'Avatar Whey Protein', quantity: 2 },
        winner_offer: { site: 'Amazon', product_name: 'Avatar Whey Protein', price: 6268 }
      }
    }
  },
  {
    id: 8,
    number: '08',
    name: 'BARGAINING',
    agentId: 'flipkart_seller',
    agentName: 'FLIPKART NEGOTIATOR',
    agentRole: 'Value-First Seller Engine',
    subtitle: 'Autonomous Discovery of Cheaper Alternative',
    isHero: true,
    pitchNarrative: 'HERO MOMENT: Flipkart\'s AI knows it cannot beat Amazon\'s price on Avatar Whey. Instead of giving up, its Value-First engine scans its catalogue and surfaces an alternative: MuscleBlaze Biozyme Whey at ₹3,099/unit (₹6,198 total) with faster 1-2 day delivery!',
    technicalDetails: {
      file: 'FLIPKART/flipkart_bargaining.py',
      symbol: 'FlipkartBargaining.generate_counter_offer()',
      strategy: 'Value-First Autonomous Negotiation',
      catalogueDiscovery: {
        brand: 'MuscleBlaze Biozyme Whey',
        category: 'Whey Protein',
        unit_price: 3099,
        total_price: 6198,
        delivery: '1-2 days',
        advantages: ['₹70.10 cheaper than Amazon winner', 'Faster delivery (1-2 days vs 2-3 days)']
      }
    }
  },
  {
    id: 9,
    number: '09',
    name: 'ARBITRATION',
    agentId: 'orion',
    agentName: 'ORION',
    agentRole: 'Buyer Bargaining AI · M3',
    subtitle: 'Exact Win vs High-Value Alternative Separation',
    isHero: true,
    pitchNarrative: 'ORION evaluates the deal from the buyer\'s perspective. Sanchay understands that a different brand is a valuable alternative, NOT a silent replacement. It presents BOTH deals side-by-side to empower the buyer.',
    technicalDetails: {
      file: 'hh/bargaining_ai.py',
      symbol: 'BargainingAI.evaluate_counter_offer()',
      outcomeType: 'alternative_offer',
      finalStructure: {
        exactWinner: { site: 'Amazon', product: 'Avatar Whey Protein', total: 6268 },
        betterValueAlternative: { site: 'Flipkart', product: 'MuscleBlaze Biozyme Whey', total: 6198 }
      }
    }
  },
  {
    id: 10,
    number: '10',
    name: 'AUTHORIZE',
    agentId: 'sanchay',
    agentName: 'AUTHORIZATION ENGINE',
    agentRole: 'Triple-Gate Verification',
    subtitle: 'Constraints, Semantics & Sanchay Credits Gate',
    pitchNarrative: 'Before real money moves, Sanchay\'s Triple Gate engages: Gate 1 verifies hard constraints. Gate 2 performs semantic product verification. Gate 3 audits Sanchay Credits balance (₹5,000 starting wallet).',
    technicalDetails: {
      file: 'hh/authorization.py & hh/wallet.py',
      symbol: 'Authorization.check(user_requirements, final_deal)',
      gates: [
        { name: 'Gate 1: Hard Constraints', rule: 'Price <= ₹7,000 | Delivery <= 2 days | Stock == True', status: 'PASS' },
        { name: 'Gate 2: Semantic Equivalence', rule: 'LLM Brand & Product Identity Match', status: 'PASS' },
        { name: 'Gate 3: Sanchay Credit Wallet', rule: 'Wallet Balance >= Total Payable Amount', status: 'AUDITED & CLEARED' }
      ]
    }
  },
  {
    id: 11,
    number: '11',
    name: 'EXECUTE',
    agentId: 'sanchay',
    agentName: 'DEMOAUTOPAY & SETTLEMENT',
    agentRole: 'Autonomous Payment & Order Placement',
    subtitle: 'Headless Payment, Merchant Order & Wallet Debit',
    pitchNarrative: 'Autonomous execution in action: DemoAutoPay processes the payment headlessly. Sanchay dispatches an order payload to Amazon on port 8001. Amazon returns order ORD-AMZ-6268. Sanchay Wallet debits the amount.',
    technicalDetails: {
      file: 'hh/payment.py & DEMO_AUTOPAY/demo_autopay.py',
      symbol: 'Payment.pay(deal, seller_endpoint)',
      executionTrace: {
        paymentGateway: 'DemoAutoPay (Simulated Autonomous Gateway)',
        merchantOrderCall: 'POST http://127.0.0.1:8001/ { action: "place_order" }',
        orderConfirmation: 'ORD-AMZ-6268 (Amazon Verified)',
        walletSettlement: '₹6,268.10 debited from Sanchay Credits'
      }
    }
  },
  {
    id: 12,
    number: '12',
    name: 'COMPLETE',
    agentId: 'sanchay',
    agentName: 'SANCHAY PLATFORM',
    agentRole: 'Autonomous Multi-Agent Pitch Summary',
    subtitle: 'Understood · Prioritized · Judged · Negotiated · Executed',
    pitchNarrative: 'ONE BUYER. MULTIPLE AIs. INDEPENDENT MERCHANTS. ADVERSARIAL JUDGING. AUTONOMOUS BARGAINING. ONE EXECUTED DEAL. This is Sanchay.',
    technicalDetails: {
      summaryStatus: 'TRANSACTION COMPLETE',
      totalAIsActive: 7,
      endpointsEngaged: 2,
      roundsExecuted: 2,
      savingAchieved: '₹530.00 bulk discount + ₹70.10 alternative option'
    }
  }
];
