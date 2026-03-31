"""
Mock product catalog and order data for the shopping agent.
"""

PRODUCTS = [
    # Dresses
    {"id": "D001", "name": "Elegant Black Wrap Dress", "category": "dress", "price": 89.99,
     "events": ["wedding", "gala", "dinner", "formal"], "colors": ["black"],
     "sizes": ["XS", "S", "M", "L", "XL"],
     "care": "Dry clean only. Store hanging to avoid wrinkles.",
     "description": "Timeless wrap dress with a flattering silhouette. Perfect for formal events."},

    {"id": "D002", "name": "Floral Midi Sundress", "category": "dress", "price": 54.99,
     "events": ["garden party", "brunch", "casual", "summer"],
     "colors": ["blue floral", "pink floral"],
     "sizes": ["XS", "S", "M", "L"],
     "care": "Machine wash cold, gentle cycle. Lay flat to dry.",
     "description": "Breezy floral midi dress ideal for outdoor events and casual outings."},

    {"id": "D003", "name": "Sequin Cocktail Dress", "category": "dress", "price": 129.99,
     "events": ["cocktail party", "new year", "gala", "birthday"],
     "colors": ["silver", "gold", "rose gold"],
     "sizes": ["S", "M", "L", "XL"],
     "care": "Hand wash cold or dry clean. Do not tumble dry.",
     "description": "Dazzling sequin dress that makes a statement at any evening event."},

    {"id": "D004", "name": "Linen Shift Dress", "category": "dress", "price": 49.99,
     "events": ["office", "casual", "brunch", "outdoor"],
     "colors": ["white", "beige", "sage green"],
     "sizes": ["XS", "S", "M", "L", "XL", "XXL"],
     "care": "Machine wash cold. Iron on medium heat while slightly damp.",
     "description": "Effortless linen shift dress, versatile for work or weekend wear."},

    {"id": "D005", "name": "Velvet Evening Gown", "category": "dress", "price": 199.99,
     "events": ["gala", "wedding", "formal", "opera", "black tie"],
     "colors": ["midnight blue", "burgundy", "emerald"],
     "sizes": ["XS", "S", "M", "L"],
     "care": "Dry clean only. Store in garment bag.",
     "description": "Luxurious velvet gown for the most prestigious occasions."},

    # Tops
    {"id": "T001", "name": "Classic White Button-Down", "category": "top", "price": 39.99,
     "events": ["office", "casual", "brunch"], "colors": ["white", "light blue"],
     "sizes": ["XS", "S", "M", "L", "XL"],
     "care": "Machine wash warm. Tumble dry low. Iron if needed.",
     "description": "A wardrobe staple that pairs with everything."},

    {"id": "T002", "name": "Silk Blouse", "category": "top", "price": 79.99,
     "events": ["office", "dinner", "formal"], "colors": ["ivory", "blush", "navy"],
     "sizes": ["XS", "S", "M", "L"],
     "care": "Dry clean only or hand wash cold. Do not wring.",
     "description": "Elegant silk blouse with a relaxed drape for a polished look."},

    {"id": "T003", "name": "Graphic Tee", "category": "top", "price": 24.99,
     "events": ["casual", "concert", "weekend"], "colors": ["black", "white", "grey"],
     "sizes": ["S", "M", "L", "XL", "XXL"],
     "care": "Machine wash cold inside out. Tumble dry low.",
     "description": "Comfortable cotton tee with artistic prints."},

    # Pants & Bottoms
    {"id": "P001", "name": "Tailored Trousers", "category": "pants", "price": 74.99,
     "events": ["office", "formal", "dinner"], "colors": ["black", "navy", "grey"],
     "sizes": ["XS", "S", "M", "L", "XL"],
     "care": "Dry clean recommended. Machine wash cold on delicate cycle.",
     "description": "Sharp tailored trousers with a contemporary straight cut."},

    {"id": "P002", "name": "High-Waist Jeans", "category": "pants", "price": 64.99,
     "events": ["casual", "weekend", "brunch"], "colors": ["dark wash", "light wash", "white"],
     "sizes": ["24", "25", "26", "27", "28", "29", "30", "31", "32"],
     "care": "Machine wash cold inside out. Air dry to preserve color.",
     "description": "Flattering high-waist jeans with a slim straight fit."},

    # Accessories
    {"id": "A001", "name": "Pearl Statement Necklace", "category": "accessory", "price": 44.99,
     "events": ["wedding", "formal", "dinner", "gala"],
     "colors": ["white/gold", "cream/silver"],
     "sizes": ["One Size"],
     "care": "Wipe with soft cloth. Store in jewelry pouch away from moisture.",
     "description": "Timeless pearl necklace that elevates any formal outfit."},

    {"id": "A002", "name": "Clutch Evening Bag", "category": "accessory", "price": 59.99,
     "events": ["cocktail party", "gala", "wedding", "dinner"],
     "colors": ["gold", "silver", "black"],
     "sizes": ["One Size"],
     "care": "Wipe clean with damp cloth. Store stuffed in dust bag.",
     "description": "Sleek minaudière clutch for evening events."},

    {"id": "A003", "name": "Leather Tote Bag", "category": "accessory", "price": 94.99,
     "events": ["office", "casual", "travel"],
     "colors": ["tan", "black", "cognac"],
     "sizes": ["One Size"],
     "care": "Condition leather monthly. Avoid prolonged sun exposure.",
     "description": "Spacious leather tote, ideal for work and everyday use."},

    {"id": "A004", "name": "Strappy Heeled Sandals", "category": "shoes", "price": 84.99,
     "events": ["wedding", "dinner", "cocktail party", "gala"],
     "colors": ["nude", "black", "gold"],
     "sizes": ["5", "5.5", "6", "6.5", "7", "7.5", "8", "8.5", "9", "10"],
     "care": "Wipe with damp cloth. Use leather protector spray. Store in box.",
     "description": "Elegant heeled sandals with adjustable ankle strap."},

    {"id": "A005", "name": "White Sneakers", "category": "shoes", "price": 69.99,
     "events": ["casual", "weekend", "travel"],
     "colors": ["white", "white/grey"],
     "sizes": ["5", "5.5", "6", "6.5", "7", "7.5", "8", "8.5", "9", "10"],
     "care": "Clean with mild soap and water. Air dry. Use sneaker protector.",
     "description": "Classic minimalist sneakers for everyday comfort."},
]

# Mock orders database
ORDERS = {
    "ORD-1001": {
        "status": "delivered",
        "items": [{"name": "Elegant Black Wrap Dress", "qty": 1, "price": 89.99}],
        "total": 89.99,
        "placed": "2025-03-18",
        "delivered": "2025-03-22",
        "tracking": "1Z999AA10123456784",
    },
    "ORD-1002": {
        "status": "shipped",
        "items": [
            {"name": "Pearl Statement Necklace", "qty": 1, "price": 44.99},
            {"name": "Clutch Evening Bag", "qty": 1, "price": 59.99},
        ],
        "total": 104.98,
        "placed": "2025-03-27",
        "estimated_delivery": "2025-04-01",
        "tracking": "1Z999AA10123456785",
        "carrier": "UPS",
        "last_update": "In transit - departed sorting facility",
    },
    "ORD-1003": {
        "status": "processing",
        "items": [{"name": "Sequin Cocktail Dress", "qty": 1, "price": 129.99}],
        "total": 129.99,
        "placed": "2025-03-29",
        "estimated_ship": "2025-04-01",
    },
}

STORE_INFO = {
    "hours": {
        "Monday": "10:00 AM - 8:00 PM",
        "Tuesday": "10:00 AM - 8:00 PM",
        "Wednesday": "10:00 AM - 8:00 PM",
        "Thursday": "10:00 AM - 9:00 PM",
        "Friday": "10:00 AM - 9:00 PM",
        "Saturday": "9:00 AM - 9:00 PM",
        "Sunday": "11:00 AM - 6:00 PM",
    },
    "location": "123 Fashion Avenue, Style District, NY 10001",
    "phone": "(212) 555-0187",
    "email": "shop@stylehaus.com",
    "return_policy": "30-day returns on unworn items with tags attached. Final sale items are non-returnable.",
    "shipping": "Free standard shipping on orders over $75. Express shipping available for $12.99.",
    "loyalty_program": "Earn 1 point per $1 spent. 100 points = $5 reward. Members get early access to sales.",
}
