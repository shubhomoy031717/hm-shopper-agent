"""
Tool definitions and handlers for the shopping agent.
"""
import json
from products import PRODUCTS, ORDERS, STORE_INFO


def search_products(event: str = None, max_price: float = None,
                    category: str = None, keyword: str = None) -> str:
    """Search products by event type, budget, category, or keyword."""
    results = PRODUCTS[:]

    if event:
        event_lower = event.lower()
        results = [p for p in results
                   if any(event_lower in e.lower() for e in p["events"])]

    if max_price is not None:
        results = [p for p in results if p["price"] <= max_price]

    if category:
        category_lower = category.lower()
        results = [p for p in results if category_lower in p["category"].lower()]

    if keyword:
        kw = keyword.lower()
        results = [p for p in results
                   if kw in p["name"].lower() or kw in p["description"].lower()]

    if not results:
        return json.dumps({"found": 0, "products": [],
                           "message": "No products found matching your criteria."})

    formatted = []
    for p in results:
        formatted.append({
            "id": p["id"],
            "name": p["name"],
            "category": p["category"],
            "price": f"${p['price']:.2f}",
            "colors": ", ".join(p["colors"]),
            "sizes": ", ".join(p["sizes"]),
            "description": p["description"],
            "suitable_for": ", ".join(p["events"]),
        })

    return json.dumps({"found": len(formatted), "products": formatted})


def get_product_care(product_id: str = None, product_name: str = None) -> str:
    """Get care instructions for a specific product."""
    product = None

    if product_id:
        product = next((p for p in PRODUCTS if p["id"].upper() == product_id.upper()), None)

    if not product and product_name:
        name_lower = product_name.lower()
        product = next((p for p in PRODUCTS
                        if name_lower in p["name"].lower()), None)

    if not product:
        return json.dumps({
            "found": False,
            "message": "Product not found. Please check the product ID or name."
        })

    return json.dumps({
        "found": True,
        "product": product["name"],
        "care_instructions": product["care"],
        "category": product["category"],
    })


def get_order_status(order_id: str) -> str:
    """Look up the status and details of an order."""
    order_id = order_id.upper().strip()
    order = ORDERS.get(order_id)

    if not order:
        return json.dumps({
            "found": False,
            "message": f"Order {order_id} not found. Please verify your order number.",
        })

    result = {
        "found": True,
        "order_id": order_id,
        "status": order["status"].title(),
        "items": order["items"],
        "total": f"${order['total']:.2f}",
        "placed": order["placed"],
    }

    if order["status"] == "delivered":
        result["delivered_on"] = order.get("delivered")
        result["tracking"] = order.get("tracking")

    elif order["status"] == "shipped":
        result["estimated_delivery"] = order.get("estimated_delivery")
        result["tracking"] = order.get("tracking")
        result["carrier"] = order.get("carrier")
        result["last_update"] = order.get("last_update")

    elif order["status"] == "processing":
        result["estimated_ship_date"] = order.get("estimated_ship")
        result["message"] = "Your order is being prepared. You'll receive a shipping confirmation soon."

    return json.dumps(result)


def get_store_info(topic: str = "general") -> str:
    """Get store information: hours, location, policies, shipping, loyalty program."""
    topic_lower = topic.lower()

    if "hour" in topic_lower or "open" in topic_lower or "close" in topic_lower:
        return json.dumps({
            "topic": "Store Hours",
            "hours": STORE_INFO["hours"],
            "note": "Holiday hours may vary. Check our website for updates.",
        })

    if "location" in topic_lower or "address" in topic_lower or "find" in topic_lower:
        return json.dumps({
            "topic": "Store Location & Contact",
            "address": STORE_INFO["location"],
            "phone": STORE_INFO["phone"],
            "email": STORE_INFO["email"],
        })

    if "return" in topic_lower or "exchange" in topic_lower or "refund" in topic_lower:
        return json.dumps({
            "topic": "Return & Exchange Policy",
            "policy": STORE_INFO["return_policy"],
        })

    if "ship" in topic_lower or "delivery" in topic_lower:
        return json.dumps({
            "topic": "Shipping Information",
            "policy": STORE_INFO["shipping"],
        })

    if "loyalty" in topic_lower or "reward" in topic_lower or "point" in topic_lower:
        return json.dumps({
            "topic": "Loyalty Program",
            "details": STORE_INFO["loyalty_program"],
        })

    # General / all info
    return json.dumps({
        "topic": "General Store Information",
        "hours": STORE_INFO["hours"],
        "location": STORE_INFO["location"],
        "phone": STORE_INFO["phone"],
        "email": STORE_INFO["email"],
        "return_policy": STORE_INFO["return_policy"],
        "shipping": STORE_INFO["shipping"],
        "loyalty_program": STORE_INFO["loyalty_program"],
    })


# Tool definitions for the Claude API
TOOLS = [
    {
        "name": "search_products",
        "description": (
            "Search our product catalog to find clothing, accessories, and shoes. "
            "Use this to find items for a specific event (e.g., 'wedding', 'gala', 'office'), "
            "within a budget/price limit, by category (dress, top, pants, accessory, shoes), "
            "or by keyword. Returns matching products with pricing and details."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "event": {
                    "type": "string",
                    "description": "Type of event (e.g., 'wedding', 'cocktail party', 'office', 'casual', 'gala', 'brunch')"
                },
                "max_price": {
                    "type": "number",
                    "description": "Maximum price in USD (e.g., 100 for items under $100)"
                },
                "category": {
                    "type": "string",
                    "description": "Product category: 'dress', 'top', 'pants', 'accessory', 'shoes'"
                },
                "keyword": {
                    "type": "string",
                    "description": "Keyword to search in product name or description (e.g., 'silk', 'sequin', 'leather')"
                }
            }
        }
    },
    {
        "name": "get_product_care",
        "description": (
            "Get washing, cleaning, and care instructions for a specific product. "
            "Use when a customer asks how to wash, clean, or care for an item."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "product_id": {
                    "type": "string",
                    "description": "Product ID (e.g., 'D001', 'T002')"
                },
                "product_name": {
                    "type": "string",
                    "description": "Product name or partial name (e.g., 'Black Wrap Dress', 'Silk Blouse')"
                }
            }
        }
    },
    {
        "name": "get_order_status",
        "description": (
            "Look up the status, tracking information, and details of a customer order. "
            "Use when a customer provides an order number and asks about their order."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "Order ID number (e.g., 'ORD-1001', 'ORD-1002')"
                }
            },
            "required": ["order_id"]
        }
    },
    {
        "name": "get_store_info",
        "description": (
            "Get store information including hours, location, contact details, "
            "return/exchange policy, shipping info, and loyalty program details."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "Topic to get info about: 'hours', 'location', 'returns', 'shipping', 'loyalty', or 'general'"
                }
            }
        }
    }
]

TOOL_HANDLERS = {
    "search_products": search_products,
    "get_product_care": get_product_care,
    "get_order_status": get_order_status,
    "get_store_info": get_store_info,
}
