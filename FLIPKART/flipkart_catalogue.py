"""
Default mock catalogue data for FlipkartShopkeeper.
Used for development, testing, and competitive bargaining scenarios.
Contains 10 diverse products with Flipkart-specific value pricing, deals, and rapid delivery.
"""

FLIPKART_MOCK_CATALOGUE = {
    # 1. Health & Nutrition (Competes on price against Amazon 3299)
    "Avatar Whey Protein": {
        "price": 3399,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Nutrition",
        "brand": "Avatar",
        "protein_type": "100% Whey Protein Blend",
        "flavor": "Chocolate",
        "weight": "1 kg",
        "value_offers": [
            "Extra ₹150 off on UPI payments",
            "Free protein shaker bottle worth ₹299"
        ],
        "offers": [
            "5% Unlimited Cashback on Flipkart Axis Bank Credit Card"
        ]
    },

    # 2. Health & Nutrition (High-value alternative often priced lower)
    "MuscleBlaze Biozyme Whey": {
        "price": 3099,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Nutrition",
        "brand": "MuscleBlaze",
        "protein_type": "Whey Protein Isolate & Concentrate",
        "flavor": "Rich Milk Chocolate",
        "weight": "1 kg",
        "value_offers": [
            "Special Price: ₹3099 (Lowest price in 30 days)",
            "Express next-day delivery guaranteed"
        ],
        "offers": [
            "Combo deal: Buy with Creatine for ₹499"
        ]
    },

    # 3. Audio & Electronics (Aggressive discount vs Amazon 3990)
    "Sony WH-CH520 Headphones": {
        "price": 3799,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Audio",
        "brand": "Sony",
        "type": "Wireless On-Ear",
        "battery_life": "50 hours",
        "color": "Blue",
        "value_offers": [
            "Hot Deal: Flat ₹200 lower than competitor list price",
            "Free 3-month Gaana Plus subscription"
        ],
        "offers": [
            "Bank Offer: ₹250 instant discount on HDFC cards"
        ]
    },

    # 4. Audio & Electronics (Value pick vs Amazon 1499)
    "boAt Rockerz 450 Headphones": {
        "price": 1299,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Audio",
        "brand": "boAt",
        "type": "Wireless On-Ear",
        "battery_life": "15 hours",
        "color": "Aqua Blue",
        "value_offers": [
            "Flash Sale Price: ₹1299",
            "Next-day delivery available in major metros"
        ],
        "offers": [
            "SuperCoins redeemable up to ₹100"
        ]
    },

    # 5. Computer Accessories (Aggressive value vs Amazon 2895)
    "Logitech K380 Keyboard": {
        "price": 2699,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Accessories",
        "brand": "Logitech",
        "connectivity": "Bluetooth Multi-Device",
        "color": "Rose Pink",
        "value_offers": [
            "Value Deal: ₹2699 (₹196 lower than Amazon)",
            "Free keyboard dust protector included"
        ],
        "offers": [
            "Flipkart Pay Later flat ₹150 off"
        ]
    },

    # 6. Computer Accessories (Sub-₹1000 value pick vs Amazon 1195)
    "Logitech M331 Mouse": {
        "price": 999,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Accessories",
        "brand": "Logitech",
        "connectivity": "Wireless 2.4GHz Silent Plus",
        "color": "Grey / Black",
        "value_offers": [
            "Sub-1000 Steal Deal: ₹999",
            "Free high-grip mousepad included in box"
        ],
        "offers": [
            "Extra 10% off with SuperCoins"
        ]
    },

    # 7. Monitors & Displays (Discounted price vs Amazon 8499)
    "Samsung 24\" Monitor": {
        "price": 7999,
        "stock": True,
        "delivery": "3-4 days",
        "category": "Displays",
        "brand": "Samsung",
        "screen_size": "24 inch (60.4 cm)",
        "resolution": "FHD IPS 75Hz",
        "ports": "HDMI, VGA",
        "value_offers": [
            "Mega Electronics Sale: ₹7999 (Flat ₹500 savings)",
            "No Cost EMI starting ₹1333/month"
        ],
        "offers": [
            "Bank discount: 10% instant off on SBI Cards"
        ]
    },

    # 8. Bags & Luggage (Value pricing vs Amazon 1299)
    "American Tourister Backpack": {
        "price": 1099,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Luggage",
        "brand": "American Tourister",
        "capacity": "32 Litres",
        "material": "Durable Polyester",
        "compartments": "3 Compartments + Organizer",
        "value_offers": [
            "Crazy Deal: ₹1099 with express 1-2 days shipping"
        ],
        "offers": [
            "Buy 2 get additional 10% off"
        ]
    },

    # 9. Footwear & Apparel (Value deal vs Amazon 4295)
    "Nike Running Shoes": {
        "price": 3899,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Footwear",
        "brand": "Nike",
        "model": "Revolution 6 Next Nature",
        "closure": "Lace-Up",
        "color": "Grey / Crimson",
        "value_offers": [
            "Special Price: ₹3899 (Nearly ₹400 lower than Amazon)",
            "Brand Authenticity Certificate included"
        ],
        "offers": [
            "Extra ₹200 off on first Flipkart fashion order"
        ]
    },

    # 10. Portable Audio (Value deal vs Amazon 2799)
    "JBL Bluetooth Speaker": {
        "price": 2499,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Audio",
        "brand": "JBL",
        "model": "JBL Go 3",
        "waterproof": "IP67 Water & Dustproof",
        "playtime": "5 hours",
        "value_offers": [
            "Lowest Online Price: ₹2499 with express next-day delivery",
            "Free 6-month Spotify Premium trial code"
        ],
        "offers": [
            "5% cashback on Flipkart Axis Card"
        ]
    }
}
