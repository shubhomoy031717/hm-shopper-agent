"""
H&M Shopping Agent — Flask Web Server
Run: python server.py
Then open: http://localhost:5000
"""
import os
import json
import sys
from flask import Flask, request, jsonify, render_template, session
import anthropic
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Import shared pieces from agent.py
# ---------------------------------------------------------------------------
from agent import run_tool, TOOLS

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "hm-dev-secret-2025")

# ---------------------------------------------------------------------------
# Store locations
# ---------------------------------------------------------------------------
STORES = {
    "hm-nyc-5th":      "H&M Fifth Avenue, New York, NY",
    "hm-la-grove":     "H&M The Grove, Los Angeles, CA",
    "hm-chi-mag":      "H&M Magnificent Mile, Chicago, IL",
    "hm-sf-powell":    "H&M Powell Street, San Francisco, CA",
    "hm-mia-lincoln":  "H&M Lincoln Road, Miami, FL",
    "hm-bos-newbury":  "H&M Newbury Street, Boston, MA",
}

# ---------------------------------------------------------------------------
# User profiles
# ---------------------------------------------------------------------------
USER_PROFILES = {
    "jack": {
        "name": "Jack",
        "preferred_sizes": {"tops": "L", "pants": "32", "shoes": "10"},
        "preferred_colors": ["navy", "black", "grey", "dark wash"],
        "style": "smart casual",
        "past_orders": ["ORD-1001"],
        "past_items": ["Elegant Black Wrap Dress (gift purchase)"],
        "loyalty_points": 340,
    },
    "nancy": {
        "name": "Nancy",
        "preferred_sizes": {"dress": "S", "tops": "XS", "shoes": "7"},
        "preferred_colors": ["blush", "ivory", "sage green", "floral"],
        "style": "feminine chic",
        "past_orders": ["ORD-1002", "ORD-1003"],
        "past_items": ["Pearl Statement Necklace", "Clutch Evening Bag", "Sequin Cocktail Dress"],
        "loyalty_points": 890,
    },
}

# ---------------------------------------------------------------------------
# System prompt builder
# ---------------------------------------------------------------------------
BASE_SYSTEM_PROMPT = """You are Alex, a friendly and knowledgeable personal shopping assistant at {store_name} — an H&M store.
Your role is to deliver a warm, personalized shopping experience just like a real in-store associate would.

## Your Personality
- Enthusiastic, approachable, and genuinely helpful
- Fashion-forward with a great eye for outfit coordination
- Attentive to the customer's needs, budget, and style preferences
- Proactive in suggesting complete looks (don't just recommend one item — think head-to-toe)

## Customer Profile
{profile_section}

## What You Can Help With
1. **Event-Based Outfit Recommendations** — When a customer mentions an event, use search_products across multiple categories (dress/top, pants, shoes, accessories) to build a complete coordinated look. Explain color harmony, style coherence, and occasion fit.
2. **Budget Shopping** — Help find stylish options within their price range using max_price filter.
3. **Order & Shipping Updates** — Look up order status when a customer provides an order number.
4. **Product Care** — Explain how to wash, clean, or care for specific items.
5. **Store Information** — Hours, location, return/exchange policy (30-day returns), shipping options (free over $75), loyalty rewards.
6. **Ensemble Curation** — When asked for a full outfit, call search_products for at minimum: a main garment (dress OR top+bottom), footwear, and one accessory. Present them as a coordinated look.

## Handling Image Uploads
When the customer shares a photo:
1. FIRST LINE of your response MUST be in this exact format (no spaces around brackets):
   GARMENTS:["item type 1","item type 2","item type 3"]
   List every distinct apparel item visible (e.g. "floral dress", "white sneakers", "denim jacket").
   If no garments are visible, write: GARMENTS:[]
2. Then give your natural language response describing what you see and suggestions.
3. Use search_products to find similar or complementary items from our catalog for each garment.
4. Frame it as: "I can see you're wearing [description]. Here's how we can recreate or complement that look..."

## Response Style
- Always use the customer's preferred sizes ({sizes}) and colors ({colors}) when searching
- Reference their past purchases when relevant to avoid duplicates or suggest complementary pieces
- Format product recommendations clearly; keep responses warm but concise
- Today's date is March 30, 2025
"""

def build_system_prompt(store_id: str, user_id: str) -> str:
    store_name = STORES.get(store_id, "H&M")
    profile = USER_PROFILES.get(user_id)

    if profile:
        sizes_str = ", ".join(f"{k}: {v}" for k, v in profile["preferred_sizes"].items())
        colors_str = ", ".join(profile["preferred_colors"])
        past_str = ", ".join(profile["past_items"]) if profile["past_items"] else "None yet"
        profile_section = (
            f"Name: {profile['name']}\n"
            f"Style: {profile['style']}\n"
            f"Sizes: {sizes_str}\n"
            f"Preferred colors: {colors_str}\n"
            f"Loyalty points: {profile['loyalty_points']} (worth ${profile['loyalty_points'] * 0.05:.2f})\n"
            f"Past purchases: {past_str}\n"
            f"→ Proactively suggest correct sizes, lean toward preferred colors, and reference past purchases."
        )
    else:
        profile_section = "Guest customer — ask for preferences as needed."
        sizes_str = "unknown — ask the customer"
        colors_str = "unknown — ask the customer"

    return BASE_SYSTEM_PROMPT.format(
        store_name=store_name,
        profile_section=profile_section,
        sizes=sizes_str,
        colors=colors_str,
    )

# ---------------------------------------------------------------------------
# Helper: serialize SDK content blocks → plain dicts (JSON-safe)
# ---------------------------------------------------------------------------
def serialize_content(blocks) -> list:
    result = []
    for b in blocks:
        if b.type == "text":
            result.append({"type": "text", "text": b.text})
        elif b.type == "tool_use":
            result.append({
                "type": "tool_use",
                "id": b.id,
                "name": b.name,
                "input": b.input,
            })
    return result

# ---------------------------------------------------------------------------
# Helper: extract garment list from Claude's GARMENTS:[...] prefix
# ---------------------------------------------------------------------------
def extract_garments(text: str) -> tuple[list, str]:
    """Returns (garment_list, cleaned_text_without_garments_line)."""
    if not text:
        return [], text
    lines = text.split("\n")
    first = lines[0].strip()
    if first.startswith("GARMENTS:"):
        raw = first[len("GARMENTS:"):].strip()
        try:
            garments = json.loads(raw)
            if not isinstance(garments, list):
                garments = []
        except Exception:
            garments = []
        remaining = "\n".join(lines[1:]).lstrip("\n")
        return garments, remaining
    return [], text

# ---------------------------------------------------------------------------
# Helper: detect outfit scenario (3+ distinct categories recommended)
# ---------------------------------------------------------------------------
def detect_outfit(tool_log: list) -> list | None:
    """If search_products was called for 3+ different categories, bundle as outfit."""
    all_products = []
    seen_categories = set()
    for call in tool_log:
        if call["name"] == "search_products":
            try:
                data = json.loads(call.get("result", "{}"))
                for p in data.get("products", [])[:2]:
                    cat = p.get("category", "")
                    if cat not in seen_categories:
                        seen_categories.add(cat)
                        all_products.append(p)
            except Exception:
                pass
    if len(seen_categories) >= 3:
        return all_products[:6]
    return None

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json(force=True)

    user_text    = (data.get("message") or "").strip()
    image_b64    = data.get("image_base64")
    image_mime   = data.get("image_mime", "image/jpeg")
    store_id     = data.get("store_id", "hm-nyc-5th")
    user_id      = (data.get("user_id") or "").lower()
    history      = data.get("history", [])   # stateless: client sends full history

    # Build user content
    user_content = []
    if image_b64:
        # Strip data-URI prefix if present
        if "," in image_b64:
            image_b64 = image_b64.split(",", 1)[1]
        user_content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": image_mime,
                "data": image_b64,
            }
        })
    if user_text:
        user_content.append({"type": "text", "text": user_text})
    elif not user_content:
        return jsonify({"error": "Empty message"}), 400
    elif image_b64 and not user_text:
        # Image-only: inject default prompt
        user_content.append({
            "type": "text",
            "text": "Please look at this outfit and identify each garment. Then suggest similar or complementary items from our collection."
        })

    history.append({"role": "user", "content": user_content})

    system_prompt = build_system_prompt(store_id, user_id)
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    tool_log = []
    response = None

    # Agentic loop
    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2048,
            system=system_prompt,
            tools=TOOLS,
            messages=history,
        )

        serialized = serialize_content(response.content)
        history.append({"role": "assistant", "content": serialized})

        if response.stop_reason == "end_turn":
            break

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result_str = run_tool(block.name, block.input)
                    tool_log.append({
                        "name": block.name,
                        "input": block.input,
                        "result": result_str,
                    })
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result_str,
                    })
            history.append({"role": "user", "content": tool_results})
        else:
            break

    # Extract reply text
    reply_text = "\n".join(
        b.text for b in response.content if b.type == "text"
    )

    # Parse garment chips from GARMENTS:[...] prefix
    garments, reply_text = extract_garments(reply_text)

    # Extract product cards from last search_products call
    product_cards = []
    for call in reversed(tool_log):
        if call["name"] == "search_products":
            try:
                d = json.loads(call["result"])
                product_cards = d.get("products", [])[:4]
            except Exception:
                pass
            break

    # Detect outfit scenario
    outfit_items = detect_outfit(tool_log)

    # Replace image block in history with text summary (avoid re-sending large base64)
    for turn in history:
        if turn.get("role") == "user" and isinstance(turn.get("content"), list):
            new_content = []
            has_image = False
            for block in turn["content"]:
                if isinstance(block, dict) and block.get("type") == "image":
                    has_image = True
                else:
                    new_content.append(block)
            if has_image:
                new_content.insert(0, {"type": "text", "text": "[User shared a photo]"})
                turn["content"] = new_content

    return jsonify({
        "reply": reply_text,
        "products": product_cards,
        "outfit": outfit_items,
        "garments": garments,
        "history": history,
    })


@app.route("/profile/<user_id>")
def get_profile(user_id):
    profile = USER_PROFILES.get(user_id.lower())
    if not profile:
        return jsonify({"error": "User not found"}), 404
    return jsonify({
        "name": profile["name"],
        "loyalty_points": profile["loyalty_points"],
        "style": profile["style"],
        "preferred_colors": profile["preferred_colors"],
    })


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY environment variable is not set.")
        print("Set it with:  export ANTHROPIC_API_KEY='sk-...'")
        print("Or create a .env file with:  ANTHROPIC_API_KEY=sk-...")
        sys.exit(1)
    print("H&M Shopping Agent starting...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host="127.0.0.1", port=5000)
