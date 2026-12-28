"""
Leafline field-guide chatbot.

Design goals over the original version:
  - one data-driven table of topics instead of a long if/elif chain,
    so adding a new disease is a matter of adding one entry
  - typo / phrasing tolerance via keyword sets + difflib fuzzy fallback
  - small-talk handling (greetings, thanks, help)
  - a "list" command that echoes the real coverage of the model
  - a friendlier, more specific fallback that suggests close matches
    instead of just handing back a phone number
"""

import difflib
import re


# ---------------------------------------------------------------------------
# Knowledge base
# Each topic: id -> { keywords: [...], response: "..." }
# `keywords` are matched as substrings of the (normalised) question, and are
# also the pool used for fuzzy suggestion when nothing matches directly.
# ---------------------------------------------------------------------------

TOPICS = {
    "apple_scab": {
        "keywords": ["apple scab", "scab"],
        "plant": "Apple",
        "response": (
            "Apple Scab is a fungus that thrives in wet weather; to cure it, prune infected "
            "branches and apply a copper-based fungicide. Use a balanced 10-10-10 fertilizer in "
            "early spring to strengthen the tree's recovery. Clear away fallen leaves, since spores "
            "overwinter in debris and reinfect the tree next year. Avoid overhead watering to keep "
            "the foliage dry."
        ),
    },
    "apple_black_rot": {
        "keywords": ["black rot", "apple rot"],
        "plant": "Apple",
        "response": (
            "Curing Black Rot requires removing 'mummified' fruit and pruning out bark cankers "
            "during the dormant season. Apply a Captan-based fungicide starting at the 'pink bud' "
            "stage to protect new leaves and fruit. Use a low-nitrogen, high-potassium fertilizer "
            "(like 5-10-15) to boost wood strength. Sterilize pruning tools with rubbing alcohol "
            "between cuts to stop the infection spreading."
        ),
    },
    "ashoka_blackspot": {
        "keywords": ["ashoka", "fungal blackspot"],
        "plant": "Ashoka",
        "response": (
            "Ashoka blackspot is cured by increasing sunlight exposure and applying a Carbendazim "
            "fungicide spray every 15 days. Feed the tree with organic Neem Cake fertilizer for "
            "natural antifungal properties. Ensure the soil drains well, since standing water at "
            "the base often triggers fungal outbreaks. Prune the lower canopy for better air "
            "circulation."
        ),
    },
    "peeple_blackspot": {
        "keywords": ["peeple blackspot", "peepal blackspot", "peeple black spot"],
        "plant": "Peeple",
        "response": (
            "To cure Blackspot on Peeple (Peepal), remove spotted leaves and spray with a mixture "
            "of Neem oil and water. Apply a balanced NPK 19-19-19 fertilizer to help new foliage "
            "grow back quickly. Avoid splashing water onto the leaves during irrigation, since that's "
            "how spores move from leaf to leaf. A layer of organic mulch at the base helps prevent "
            "soil-borne fungi from reaching the lower branches."
        ),
    },
    "peeple_earlyleaves": {
        "keywords": ["earlyleaves", "early leaves", "peeple early"],
        "plant": "Peeple",
        "response": (
            "Early/abnormal leafing on Peeple usually points to a nutrient imbalance or "
            "environmental stress rather than disease. Use a balanced fertilizer and keep irrigation "
            "consistent rather than feast-or-famine. Mulch to stabilise soil moisture and temperature, "
            "and avoid sudden changes in sunlight exposure (like heavy pruning nearby)."
        ),
    },
    "umbar_thrips": {
        "keywords": ["umbar", "thrips"],
        "plant": "Umbar",
        "response": (
            "Thrips are treated by spraying Spinosad or a strong insecticidal soap solution weekly. "
            "Since thrips damage leaves, use a high-nitrogen fertilizer like Urea or Blood Meal to "
            "stimulate fresh growth. Blue sticky traps around the tree help catch adults and monitor "
            "population size. Regularly misting the tree can help too, since thrips prefer dry, "
            "dusty conditions."
        ),
    },
    "corn_gray_leaf_spot": {
        "keywords": ["gray leaf spot", "grey leaf spot", "cercospora"],
        "plant": "Corn (maize)",
        "response": (
            "Cure Gray Leaf Spot with a foliar fungicide containing Strobilurin, applied early in "
            "the infection cycle. Corn is a heavy feeder, so side-dress with a nitrogen-rich "
            "fertilizer (Urea) to help the plant outgrow the damage. Rotate crops next season — corn "
            "in the same spot lets the fungus survive in the soil. Proper plant spacing helps wind "
            "dry the leaves after dew or rain."
        ),
    },
    "corn_common_rust": {
        "keywords": ["common rust", "corn rust"],
        "plant": "Corn (maize)",
        "response": (
            "Common Rust is managed with a Mancozeb fungicide once the first orange pustules "
            "appear. Use a Phosphorus-rich fertilizer (like DAP) to encourage strong stalks and "
            "overall resilience. Avoid high-nitrogen feeding during an outbreak, since lush green "
            "growth can worsen the infection. Clear nearby wild oxalis weeds, which act as a "
            "secondary host for the rust fungus."
        ),
    },
    "strawberry_leaf_scorch": {
        "keywords": ["leaf scorch", "strawberry scorch"],
        "plant": "Strawberry",
        "response": (
            "To cure Leaf Scorch, remove all infected leaves and apply a Myclobutanil-based "
            "fungicide. Use a strawberry-specific fertilizer (like 6-12-12) for the extra "
            "Phosphorus needed for repair. Water at soil level with a drip system — wet leaves are "
            "the primary cause of scorch spreading. After harvest, mow leaves down to about an inch "
            "to encourage a fresh, healthy canopy."
        ),
    },
    "tomato_bacterial_spot": {
        "keywords": ["bacterial spot"],
        "plant": "Tomato",
        "response": (
            "Bacterial Spot has no total cure, but it's controlled with a copper-fungicide and "
            "Streptomycin mix. Use a tomato-specific fertilizer with added Calcium to prevent "
            "secondary issues like blossom end rot. Avoid touching or pruning wet plants, since "
            "bacteria spread easily through water droplets. Mulching with straw stops soil bacteria "
            "from splashing up during rain."
        ),
    },
    "tomato_late_blight": {
        "keywords": ["late blight"],
        "plant": "Tomato",
        "response": (
            "Late Blight is aggressive; remove infected plants immediately and spray survivors "
            "with Chlorothalonil. Boost remaining plants with a liquid seaweed fertilizer for "
            "micronutrients and stress resistance. Stake tomatoes and remove the bottom 12 inches "
            "of leaves for maximum airflow. In consistently wet or foggy weather, apply preventive "
            "sprays every 7 days."
        ),
    },
    "healthy": {
        "keywords": ["healthy"],
        "plant": None,
        "response": (
            "A healthy plant! Keep it that way with a balanced slow-release fertilizer every 3 "
            "months. Apply Neem oil once a month as a natural preventive tonic and pest repellent. "
            "Give it the right amount of sunlight and avoid overwatering — the #1 cause of plant "
            "death. Add organic compost to the topsoil twice a year for healthy soil."
        ),
    },
    "fertilizer": {
        "keywords": ["fertilizer", "fertiliser", "npk", "nutrient"],
        "plant": None,
        "response": (
            "Plants need a balance of Nitrogen (N), Phosphorus (P), and Potassium (K). Nitrogen "
            "boosts leafy green growth, Phosphorus supports roots and flowers, and Potassium "
            "improves immunity and water regulation. Organic compost or vermicompost once a month "
            "improves soil structure. Always water after applying fertilizer to help nutrients "
            "reach the roots."
        ),
    },
}

# every keyword across all topics, used for the fuzzy "did you mean" fallback
_ALL_KEYWORDS = [kw for topic in TOPICS.values() for kw in topic["keywords"]]

GREETING_WORDS = {"hi", "hello", "hey", "yo", "namaste", "hola"}
THANKS_WORDS = {"thanks", "thank you", "thx", "shukriya", "dhanyavad"}
HELP_WORDS = {"help", "what can you do", "list", "commands", "list diseases", "coverage"}

SUPPORTED_LABELS = [
    "Apple — Apple scab", "Apple — Black rot", "Apple — healthy",
    "Ashoka — fungal blackspot",
    "Corn (maize) — Gray leaf spot", "Corn (maize) — Common rust", "Corn (maize) — healthy",
    "Peeple — blackspot", "Peeple — early leaves",
    "Strawberry — Leaf scorch", "Strawberry — healthy",
    "Tomato — Bacterial spot", "Tomato — Late blight", "Tomato — healthy",
    "Umbar — thrips",
]


def _normalise(text):
    text = text.lower().replace("_", " ").replace("-", " ")
    text = re.sub(r"[^a-z0-9\s]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _direct_match(question):
    for topic in TOPICS.values():
        for kw in topic["keywords"]:
            if kw in question:
                return topic["response"]
    return None


def _fuzzy_match(question):
    """Token-level fuzzy match against known keywords, for typos / odd phrasing."""
    tokens = question.split()
    candidates = []
    # try whole question and 2-3 word windows against keyword phrases
    windows = set(tokens)
    for size in (2, 3):
        for i in range(len(tokens) - size + 1):
            windows.add(" ".join(tokens[i:i + size]))

    for window in windows:
        matches = difflib.get_close_matches(window, _ALL_KEYWORDS, n=1, cutoff=0.78)
        if matches:
            candidates.append(matches[0])

    if not candidates:
        return None

    best_kw = candidates[0]
    for topic in TOPICS.values():
        if best_kw in topic["keywords"]:
            return topic["response"]
    return None


def get_chat_response(question):
    if not question or not question.strip():
        return "Ask me about a plant, a disease, or say \"list\" to see what I cover."

    q = _normalise(question)

    # small talk first
    if q in GREETING_WORDS or any(q.startswith(g) for g in GREETING_WORDS):
        return (
            "Hello! I'm the Leafline field guide. Ask me about a disease (e.g. \"tomato late "
            "blight\"), a plant's care, or fertilizer basics — or say \"list\" to see everything "
            "I cover."
        )
    if any(t in q for t in THANKS_WORDS):
        return "Happy to help — good luck with the plant! Ask anytime."
    if any(h in q for h in HELP_WORDS):
        listing = "\n• " + "\n• ".join(SUPPORTED_LABELS)
        return "I can walk you through cause, cure, and care for:" + listing

    # direct keyword match
    answer = _direct_match(q)
    if answer:
        return answer

    # fuzzy fallback for typos / paraphrasing
    answer = _fuzzy_match(q)
    if answer:
        return answer

    # last resort: suggest the closest topic names instead of a flat dead end
    suggestions = difflib.get_close_matches(q, _ALL_KEYWORDS, n=3, cutoff=0.35)
    if suggestions:
        pretty = ", ".join(sorted(set(suggestions)))
        return (
            f"I don't have an exact match for that. Did you mean: {pretty}? "
            "You can also say \"list\" to see everything I cover, or call our expert line at "
            "1800-180-1551 for anything outside the index."
        )

    return (
        "I'm not sure about that one — it may be outside my trained index. Say \"list\" to see "
        "what I cover, or call our expert line at 1800-180-1551 for a specific answer."
    )
