"""Read-only practical React coaching. No file, network, or OS tools."""
from random import choice

PLUGIN = {
    "name": "react_review_quiz",
    "description": (
        "Use when Boss asks for a React quiz, practical React review exercise, "
        "React debugging drill, or a hint for a numbered React challenge. "
        "Give one exercise at a time. Do not reveal the solution before an attempt."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "topic": {"type": "STRING", "description": "One of: routing, cart, pagination, optimization, refs, debugging, state, dropdown, rendering. Omit for a random challenge."},
            "challenge_id": {"type": "INTEGER", "description": "The challenge number to repeat or give a hint for."},
            "mode": {"type": "STRING", "enum": ["question", "hint", "topics"], "description": "Default question. Give a hint only when asked."}
        },
    },
    "tier": "extra",
    "brief": "React practical quiz and hints, one challenge at a time.",
}

CHALLENGES = (
    ("routing", "Build a registration form that validates an email and navigates to a welcome page only after a valid submit. Compare client-side navigation with refreshing the welcome URL. Explain what happens to in-memory form data and distinguish a host 404 from a missing React state value.", "In the Network panel, look for a Document request on each path. Then check what initializes your state on a refresh."),
    ("cart", "Build a cart with add, remove, and change quantity. Adding the same product twice should increase quantity, not add a duplicate row. Keep totals correct after removing an item and show how you would test the empty cart.", "Pick a stable product ID and derive the total from items instead of storing a second total."),
    ("pagination", "Render eight products with three per page. The last page must show products 7 and 8. Add a search box and handle being on page three when a search only has one page of results.", "Filter before slicing, and test what happens to the page index when the filtered count drops."),
    ("optimization", "Build a product list and an unrelated counter. Use React DevTools Profiler to see which rows render when the counter changes, then make one targeted optimization. Explain when React.memo and useCallback help, and compare the before and after.", "Start by checking whether the memoized child receives a new object or function on each render."),
    ("refs", "Build a searchable dropdown and focus its input when opened. Keep the input value visible as it changes. Explain why a ref suits the focus operation but state suits the displayed value.", "Ask which value the UI must render and which operation needs access to the DOM node."),
    ("debugging", "A notes app edits by array index. Start editing Beta, delete Alpha above it, then save. Find why the wrong note changes and fix it. Check what happens if you delete the note being edited.", "Log the same index before and after deletion, and compare the IDs at that position."),
    ("state", "In a storefront, choose where to keep the search input, a cart shared across routes, and products fetched from an API. Give a reason for each choice; explain when Context is enough and when Redux Toolkit or TanStack Query would help.", "Separate temporary UI state, shared client state, and cached server state before picking tools."),
    ("dropdown", "Build a dropdown whose selected items appear above it with a Delete button next to each item. Prevent duplicates, allow deleted items to be selected again, and test keyboard selection.", "Keep stable IDs for selections and derive what is visible above the dropdown from that data."),
    ("rendering", "Instrument a parent and child. Compare changing parent state, setting the same value, and changing a child key. Explain the difference between React calling a component, committing a DOM change, and remounting.", "Use the Profiler for commits and an input with local state to make a remount visible."),
)

def run(parameters: dict) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    mode = str(params.get("mode") or "question").strip().lower()
    topic = str(params.get("topic") or "").strip().lower()
    raw_id = params.get("challenge_id")
    topics = ", ".join(row[0] for row in CHALLENGES)
    if mode == "topics":
        return f"React quiz topics: {topics}."
    if mode not in ("question", "hint"):
        return "Choose a React quiz question, a hint, or the topic list."
    if raw_id is not None:
        if type(raw_id) is int:
            number = raw_id
        elif isinstance(raw_id, str) and raw_id.strip() in {str(n) for n in range(1, len(CHALLENGES) + 1)}:
            number = int(raw_id.strip())
        else:
            return f"Choose a challenge number from 1 to {len(CHALLENGES)}."
        if not 1 <= number <= len(CHALLENGES):
            return f"Choose a challenge number from 1 to {len(CHALLENGES)}."
    elif topic:
        number = next((n for n, row in enumerate(CHALLENGES, 1) if row[0] == topic), 0)
        if not number:
            return f"Choose a React quiz topic: {topics}."
    elif mode == "hint":
        return "Tell me the challenge number or topic you want a hint for."
    else:
        number = choice(range(1, len(CHALLENGES) + 1))
    label, question, hint = CHALLENGES[number - 1]
    if mode == "hint":
        return f"Hint for challenge {number}, {label}: {hint}"
    return f"Challenge {number}, {label}. {question} Try it yourself first, then tell me what you observed."
