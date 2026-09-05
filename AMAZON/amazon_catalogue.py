"""
Default mock catalogue data for AmazonShopkeeper.
Used for development, testing, and competitive bargaining scenarios.
Contains 10 diverse products with Amazon-specific service features, pricing, and delivery.
"""

AMAZON_MOCK_CATALOGUE = {
    # 1. Health & Nutrition
    "Avatar Whey Protein": {
        "price": 3299,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Nutrition",
        "brand": "Avatar",
        "protein_type": "100% Whey Protein Blend",
        "flavor": "Belgian Chocolate",
        "weight": "1 kg",
        "service_concessions": [
            "Free Prime 1-day delivery upgrade upon request",
            "10-day replacement guarantee",
            "Certified authentic source"
        ],
        "offers": [
            "Amazon Pay 5% cashback"
        ]
    },

    # 2. Health & Nutrition
    "MuscleBlaze Biozyme Whey": {
        "price": 3199,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Nutrition",
        "brand": "MuscleBlaze",
        "protein_type": "Whey Protein Isolate & Concentrate",
        "flavor": "Rich Milk Chocolate",
        "weight": "1 kg",
        "service_concessions": [
            "Free Prime 1-day express delivery upgrade",
            "Free nutrition consultation coupon"
        ],
        "offers": [
            "Amazon Pay 5% cashback"
        ]
    },

    # 3. Audio & Electronics
    "Sony WH-CH520 Headphones": {
        "price": 3990,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Audio",
        "brand": "Sony",
        "type": "Wireless On-Ear",
        "battery_life": "50 hours",
        "color": "Black",
        "service_concessions": [
            "1-year official Sony India warranty with door-step pickup",
            "Prime same-day delivery option"
        ],
        "offers": [
            "No cost EMI on Amazon Pay ICICI Card"
        ]
    },

    # 4. Audio & Electronics
    "boAt Rockerz 450 Headphones": {
        "price": 1499,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Audio",
        "brand": "boAt",
        "type": "Wireless On-Ear",
        "battery_life": "15 hours",
        "color": "Luscious Black",
        "service_concessions": [
            "1-year boAt brand warranty with express replacement"
        ],
        "offers": [
            "Instant ₹100 discount on Amazon Pay UPI"
        ]
    },

    # 5. Computer Accessories
    "Logitech K380 Keyboard": {
        "price": 2895,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Accessories",
        "brand": "Logitech",
        "connectivity": "Bluetooth Multi-Device",
        "color": "Dark Grey",
        "service_concessions": [
            "2-year Logitech limited hardware warranty",
            "Free batteries pre-installed"
        ],
        "offers": [
            "Amazon Prime priority dispatch"
        ]
    },

    # 6. Computer Accessories
    "Logitech M331 Mouse": {
        "price": 1195,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Accessories",
        "brand": "Logitech",
        "connectivity": "Wireless 2.4GHz Silent Plus",
        "color": "Black",
        "service_concessions": [
            "2-year Logitech official warranty with replacement guarantee"
        ],
        "offers": [
            "Free return policy within 7 days"
        ]
    },

    # 7. Monitors & Displays
    "Samsung 24\" Monitor": {
        "price": 8499,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Displays",
        "brand": "Samsung",
        "screen_size": "24 inch (60.4 cm)",
        "resolution": "FHD IPS 75Hz",
        "ports": "HDMI, D-sub",
        "service_concessions": [
            "3-year Samsung on-site brand warranty",
            "Free HDMI cable & technician unboxing support"
        ],
        "offers": [
            "Up to ₹1000 exchange discount on old monitor"
        ]
    },

    # 8. Bags & Luggage
    "American Tourister Backpack": {
        "price": 1299,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Luggage",
        "brand": "American Tourister",
        "capacity": "32 Litres",
        "material": "Water Resistant Polyester",
        "compartments": "3 Full Compartments + Rain Cover",
        "service_concessions": [
            "1-year international warranty",
            "Free rain cover included"
        ],
        "offers": [
            "Amazon Pay 5% cashback"
        ]
    },

    # 9. Footwear & Apparel
    "Nike Running Shoes": {
        "price": 4295,
        "stock": True,
        "delivery": "1-2 days",
        "category": "Footwear",
        "brand": "Nike",
        "model": "Revolution 6 Next Nature",
        "closure": "Lace-Up",
        "color": "Black / White",
        "service_concessions": [
            "30-day no-questions-asked size replacement",
            "Guaranteed 100% authentic Nike stock"
        ],
        "offers": [
            "Prime 1-day delivery eligible"
        ]
    },

    # 10. Portable Audio
    "JBL Bluetooth Speaker": {
        "price": 2799,
        "stock": True,
        "delivery": "2-3 days",
        "category": "Audio",
        "brand": "JBL",
        "model": "JBL Go 3",
        "waterproof": "IP67 Water & Dustproof",
        "playtime": "5 hours",
        "service_concessions": [
            "1-year Harman official warranty with pick-up service",
            "Free protective silicone lanyard"
        ],
        "offers": [
            "Amazon Prime fast delivery"
        ]
    }
}
