# Sanchay — AI-to-AI Autonomous Commerce Protocol

**Sanchay** is an end-to-end multi-agent commerce prototype built around a future where **both the buyer and the seller are AI agents**. Instead of humans manually searching tabs, comparing static listings, and clicking through checkout forms—or browser agents awkwardly scraping UIs built for humans—Sanchay lets a **buyer AI** negotiate directly with independent **seller AIs** over structured HTTP APIs, verify the best deal, authorize constraints, and execute payment autonomously.

> *"Today, payment infrastructure powers the last step of commerce — the transaction. Our vision is to make that infrastructure capable of powering the conversation that leads to the transaction."*

---

## Core Vision: AI-to-AI Commerce

Today's AI shopping assistants stop at recommendations: they summarize products and hand the user back to manual web pages. Web-driving browser agents automate human clicks on existing websites, but they still operate an interface designed for humans.

**Sanchay proposes a different workflow:**
1. **Buyer AI (House Help / HH)** translates a user's natural-language request and priorities into a strict structured query.
2. **Seller AIs (e.g., Amazon, Flipkart)** expose independent HTTP endpoints backed by their own catalogues, pricing rules, and bargaining strategies.
3. **Structured AI-to-AI Negotiation:** No marketing fluff, no popups, no scraping—just factual, machine-parseable offers, counter-offers, bulk discounts, and alternative proposals.
4. **Adversarial Verification & Authorization:** A separate Judge AI audits the winning proposal, and a hybrid LLM + deterministic gate checks hard constraints (price ceiling, delivery limit, stock, exact-product match, and wallet balance) before money moves.
5. **Autonomous Settlement:** Payment infrastructure handles the buyer-side wallet, authorization, and order settlement—creating a protocol that platforms like **Razorpay** can extend from checkout into the full negotiation layer.

---

## Mutual Benefits: A Win-Win for Both Buyer & Seller AI

### Benefits for Buyers (Buyer AI — Sanchay / HH)
- **Zero manual comparison fatigue:** Automatically queries multiple merchants in parallel and ranks offers strictly against the buyer's stated priorities (price, delivery, stock, authenticity).
- **Real negotiation, not static prices:** Runs multi-round tournaments where losing sellers can counter-offer with better pricing, bulk discounts, or stronger-value alternatives.
- **Adversarial protection:** `JudgeAI` independently audits `DecisionAI`'s pick so the buyer isn't trapped by a single flawed LLM decision.
- **Strict spending guardrails:** Hybrid authorization enforces hard limits (max price, delivery deadline, semantic product match, and available credits) and pauses for explicit user approval when an alternative product is proposed or a limit is exceeded.
- **Saved time end-to-end:** Moves seamlessly from intent to verified receipt in a single conversation.

### Benefits for Sellers (Seller AIs — Merchants)
- **A new high-intent sales channel:** Receives structured, verified buyer intent directly over an API—no wasted ad impressions or bouncing casual browsers.
- **Dynamic, autonomous merchandising:** Seller agents can protect margins and win deals using custom strategies (for example, service-first bulk discounts vs. value-first catalogue alternatives).
- **Higher conversion through counter-offers:** Even if a seller loses Round 1, the tournament gives its AI a chance to win the customer back with a competitive counter-offer or a relevant alternative.
- **Direct AI-to-AI efficiency:** Communicates purely on verified catalogue facts (price, stock, delivery) without building or maintaining brittle UI flows for bots.
- **Independent control:** Each merchant owns its own server, catalogue, and bargaining logic (`AMAZON/`, `FLIPKART/`, or any custom `Shopkeeper` implementation).

### Benefits for Payment Infrastructure (e.g., Razorpay)
- **Moves upstream from checkout:** Instead of only processing payment after a deal happens elsewhere, the infrastructure hosts the endpoint discovery, buyer wallet, and settlement rails that power the conversation itself.
- **Aligned monetization:** Charges a small transaction fee on every successfully completed AI-negotiated order.

---

## Architecture & Workflow

```mermaid
flowchart TD
    U["User Natural-Language Request"] --> HH["Buyer AI / HH (Nova)<br/>hh/hh.py — Canonical 3-key JSON"]
    HH --> P["Priority AI (Prism)<br/>hh/priorities.py — Buyer criteria"]
    P --> T["Tournament Orchestrator<br/>hh/tournament.py"]

    T -->|HTTP POST /| AMZ["Amazon Seller AI (:8001)<br/>Service-first · Bulk discounts"]
    T -->|HTTP POST /| FLP["Flipkart Seller AI (:8002)<br/>Value-first · Catalogue alternatives"]

    AMZ --> CMP["Comparing AI<br/>Decision AI (Atlas) + Judge AI (Aegis)"]
    FLP --> CMP

    CMP --> BRG["Bargaining Round<br/>Counter-offers & Bargaining AI (Orion)"]
    BRG --> USER_ALT{"Alternative offered?"}
    USER_ALT -->|Yes| CHOICE["Pause for Explicit User Choice"]
    USER_ALT -->|No| AUTH
    CHOICE --> AUTH["Authorization Gate<br/>hh/authorization.py<br/>Semantic LLM + Deterministic Checks"]

    AUTH -->|AUTHORIZED| PAY["Payment Execution<br/>hh/payment.py<br/>DemoAutoPay / SanchayWallet"]
    AUTH -->|REQUIRES_PERMISSION| STOP["Pause — Ask User Approval"]
    PAY --> REC["Receipt & Order Confirmation"]
```

---

## Key Components

| Layer | Module / File | Role |
|---|---|---|
| **Buyer Intent (Nova)** | `hh/hh.py` | Converts natural-language shopping requests into structured 3-key JSON (`product_name`, `price_range`, `preferences`) and explains winning deals to the user. |
| **Priority AI (Prism)** | `hh/priorities.py` | Extracts buyer criteria emphasized in the prompt without inventing unrequested constraints. |
| **Universal Transport** | `endpoint/endpoint.py` | `Endpoint` abstraction supporting both direct Python `Shopkeeper` instances and real HTTP POST endpoints. |
| **Seller Blueprint** | `SHOPKEEPER/` | Shared base class (`Shopkeeper`), catalogue, context, state, and LLM wrapper for merchant agents. |
| **Amazon Seller AI** | `AMAZON/` (`:8001`) | FastAPI seller service with a service-first strategy (e.g., bulk discount tiers and delivery advantages). |
| **Flipkart Seller AI** | `FLIPKART/` (`:8002`) | FastAPI seller service with a value-first strategy (e.g., discovering competitive catalogue alternatives). |
| **Decision AI (Atlas)** | `hh/decision.py` | Evaluates seller offers against buyer priorities and proposes the initial winner. |
| **Judge AI (Aegis)** | `hh/judge.py` | Independently audits `DecisionAI`'s proposal to verify or correct the winning offer. |
| **Comparing AI** | `hh/comparing_ai.py` | Combines `DecisionAI` and `JudgeAI` into a verified comparison pipeline. |
| **Bargaining AI (Orion)** | `hh/bargaining_ai.py` | Evaluates seller counter-offers and distinguishes exact-product wins from better-value alternatives. |
| **Tournament** | `hh/tournament.py` | Orchestrates initial queries, comparison, challenger bargaining rounds, and winner updates. |
| **Authorization** | `hh/authorization.py` | Hybrid semantic LLM product matcher + deterministic Python checks for price, delivery, stock, approval, and wallet balance. |
| **Wallet & Credits** | `hh/wallet.py` | In-session `SanchayWallet` demo balance (default `₹7,100.00`) with credit/debit ledger. |
| **Payment Gateways** | `DEMO_AUTOPAY/`, `REAL_AUTOPAY/`, `RAZORPAY/` | Common `execute_payment(deal, amount)` interface. Defaults to headless `DemoAutoPay`; `RealRazorpayAutoPay` is prepared for Razorpay recurring mandates. |
| **API Server** | `hh/server.py` (`:8000`) | FastAPI backend exposing `/api/shopping`, `/api/transaction`, `/api/credits`, `/api/credits/add`, and `/api/credits/reset`. |
| **Web Frontend** | `frontend/` (`:3000`) | React 19 + Vite + Framer Motion UI featuring the live shopping assistant, interactive pitch keynote (`#pitch`), and developer architecture walkthrough (`#developer`). |

---

## Repository Structure

```text
.
├── main.py                  # Interactive CLI entry point (auto-starts :8001 and :8002)
├── config.py                # Global AI_PROVIDER and AI_MODEL configuration
├── .env.example             # Environment variable template
├── hh/                      # Buyer-side agent system (Nova, Prism, Atlas, Aegis, Orion, Wallet, API)
│   ├── llm/                 # LLM client wrapper (Groq / Gemini via OpenAI-compatible API)
│   └── server.py            # FastAPI server for the buyer pipeline (:8000)
├── endpoint/                # HTTP & in-process communication bridge
├── SHOPKEEPER/              # Base Shopkeeper blueprint and catalogue utilities
├── AMAZON/                  # Amazon mock seller AI service (:8001)
├── FLIPKART/                # Flipkart mock seller AI service (:8002)
├── DEMO_AUTOPAY/            # Simulated headless payment gateway for demos
├── REAL_AUTOPAY/            # Production Razorpay AutoPay mandate scaffold
├── RAZORPAY/                # Razorpay payment integration & test scripts
├── frontend/                # React + Vite frontend (Shopping UI, #pitch, #developer)
└── test_*.py                # Unit and infrastructure test suites
```

---

## Getting Started

### 1. Prerequisites
- **Python 3.10+** (with `fastapi`, `uvicorn`, `requests`, `openai`, `python-dotenv`, and `pytest` if running tests)
- **Node.js 18+** and `npm` (for the frontend)
- An API key for the configured LLM provider (**Groq** by default, or **Google Gemini**)

### 2. Environment Configuration
Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

```env
GROQ_API_KEY=your_key_here
GEMINI_API_KEY=your_gemini_api_key_here
RAZORPAY_KEY_ID=your_razorpay_key_id_here
RAZORPAY_KEY_SECRET=your_razorpay_key_secret_here
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

To switch providers or models, update [`config.py`](config.py):
```python
AI_PROVIDER = "groq"            # "groq" or "gemini"
AI_MODEL = "openai/gpt-oss-20b" # Model identifier for the chosen provider
```

> **Note:** When using Gemini, `hh/llm/llm.py` enforces a process-wide inter-request rate limit interval (`4.5s` by default). Groq runs without artificial spacing.

### 3. Option A — Run the Interactive Terminal Assistant
`main.py` automatically launches the local Amazon (`:8001`) and Flipkart (`:8002`) seller servers in background threads and runs the full pipeline:

```bash
python main.py
```

Or pass a request directly from the command line:

```bash
python main.py "Buy Avatar Whey Protein under 4000"
```

### 4. Option B — Run the Full Web App (Backend + Frontend)
Start the Sanchay FastAPI backend (it automatically ensures `:8001` and `:8002` are running):

```bash
python hh/server.py
```

In a separate terminal, install and start the React frontend on `http://localhost:3000`:

```bash
cd frontend
npm install
npm run dev
```

Available views in the frontend:
- `http://localhost:3000/#shop` — Live interactive shopping assistant, wallet, and transaction flow
- `http://localhost:3000/#pitch` — 13-slide keynote pitch deck on AI-to-AI commerce & Razorpay infrastructure vision
- `http://localhost:3000/#developer` — Interactive developer architecture walkthrough and agent inspector

---

## Payment Modes & Safety

- **`DemoAutoPay` (default):** Executes payments headlessly with no browser popups, no real money, and no fake Razorpay IDs. Receipts are explicitly marked `payment_mode: "demo_autopay"`. Deducts from the in-session `SanchayWallet` (starting balance: `₹7,100.00`).
- **`RealRazorpayAutoPay`:** Conforms to the same `execute_payment(deal, amount)` interface for token-based recurring mandates. By default `is_capability_enabled = False`, so it transparently reports unavailability until Razorpay recurring/mandate capabilities are enabled on the merchant account.

---

## Running Tests

The repository includes unit, integration, and infrastructure tests across core modules:

```bash
python -m unittest \
  test_autopay_infrastructure.py \
  test_bargaining_ai_unit.py \
  test_comparing_ai_unit.py \
  test_decision_unit.py \
  test_judge_unit.py \
  test_priorities_unit.py \
  test_rate_limiter_unit.py \
  test_simplified_sellers.py \
  test_tournament_unit.py
```

Additional end-to-end payment tests live in `DEMO_AUTOPAY/test_demo_autopay_e2e.py` and `RAZORPAY/test_e2e_payment.py`.
