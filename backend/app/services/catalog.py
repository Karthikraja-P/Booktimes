COLLECTIONS = [
    {"id": "alphabet", "title": "Little learners",
        "ta": "குட்டி கற்றல்", "symbol": "Aa", "color": "peach"},
    {"id": "adventure", "title": "Big adventures",
        "ta": "பெரிய சாகசங்கள்", "symbol": "✦", "color": "mint"},
    {"id": "bedtime", "title": "Bedtime magic",
        "ta": "இரவு கதைகள்", "symbol": "☾", "color": "lavender"},
    {"id": "habits", "title": "Everyday heroes",
        "ta": "அன்றாட நாயகர்கள்", "symbol": "♡", "color": "yellow"},
    {"id": "milestones", "title": "First little moments",
        "ta": "முதல் அனுபவங்கள்", "symbol": "★", "color": "pink"},
    {"id": "family", "title": "Made for family",
        "ta": "குடும்பக் கதைகள்", "symbol": "⌂", "color": "blue"},
    {"id": "kids", "title": "Kids", "ta": "", "symbol": "", "color": "peach"},
    {"id": "customized-stories", "title": "Customized Stories", "ta": "", "symbol": "", "color": "peach"},
    {"id": "medical", "title": "Medical", "ta": "", "symbol": "", "color": "peach"},
    {"id": "engineering", "title": "Engineering", "ta": "", "symbol": "", "color": "peach"},
    {"id": "competitive-exams", "title": "Competitive Exams", "ta": "", "symbol": "", "color": "peach"},
]

# Sample catalogue only. No commercial prices or finished book artwork are implied.
BOOKS = [
    {"id": "abc-adventure", "title": "My ABC Adventure", "ta": "என் அகரவரிசை சாகசம்", "collection": "alphabet", "age": "1–4", "color": "peach", "symbol": "Aa",
        "description": "A little name. A whole alphabet of possibilities. A playful learning journey starring your child.", "languages": ["en", "ta"], "styles": ["semi-realistic", "photorealistic"], "available": True},
    {"id": "moonlight", "title": "Goodnight, Little Star", "ta": "இனிய இரவு, குட்டி நட்சத்திரமே", "collection": "bedtime", "age": "2–6", "color": "lavender", "symbol": "☾",
        "description": "A gentle journey from a busy day to the sweetest dreams.", "languages": ["en", "ta"], "styles": ["semi-realistic"], "available": False},
    {"id": "little-explorer", "title": "The Little Explorer", "ta": "குட்டி ஆராய்ச்சியாளர்", "collection": "adventure", "age": "3–7", "color": "mint", "symbol": "✦",
        "description": "Big discoveries begin with one small, curious explorer.", "languages": ["en", "ta"], "styles": ["semi-realistic"], "available": False},
    {"id": "kindness", "title": "My Everyday Superpowers", "ta": "என் அன்றாட சூப்பர் சக்திகள்", "collection": "habits", "age": "3–7", "color": "yellow", "symbol": "♡",
        "description": "Helping hands, kind words, and the magic of being you.", "languages": ["en", "ta"], "styles": ["semi-realistic"], "available": False},
    {"id": "first-school", "title": "My First School Day", "ta": "என் முதல் பள்ளி நாள்", "collection": "milestones", "age": "3–6", "color": "pink", "symbol": "★",
        "description": "New friends and small brave steps on a very special day.", "languages": ["en", "ta"], "styles": ["semi-realistic"], "available": False},
    {"id": "family-world", "title": "Our Little World", "ta": "நம் குட்டி உலகம்", "collection": "family", "age": "2–7", "color": "blue", "symbol": "⌂",
        "description": "Celebrate the people who make your little world so wonderful.", "languages": ["en", "ta"], "styles": ["semi-realistic"], "available": False},
]


def get_book(book_id, repo=None):
    if repo is not None:
        from .administration import books
        return next((b for b in books(repo) if b["id"] == book_id and b.get("active", True)), None)
    return next((b for b in BOOKS if b["id"] == book_id), None)
