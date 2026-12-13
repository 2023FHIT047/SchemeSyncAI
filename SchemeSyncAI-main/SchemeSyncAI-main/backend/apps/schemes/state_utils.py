import re

CANONICAL_STATES = [
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chhattisgarh",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal",
    "Delhi",
    "Jammu and Kashmir",
    "Ladakh",
    "Chandigarh",
    "Puducherry",
    "Andaman and Nicobar Islands",
    "Dadra and Nagar Haveli and Daman and Diu",
    "Lakshadweep",
]

# Mapping lowercase string to canonical state
STATE_ALIAS_MAP = {
    # Tamil Nadu
    "tamil nadu": "Tamil Nadu",
    "tamilnadu": "Tamil Nadu",
    "tamil-nadu": "Tamil Nadu",
    "tn": "Tamil Nadu",
    "chennai": "Tamil Nadu",
    "madurai": "Tamil Nadu",
    "coimbatore": "Tamil Nadu",
    
    # Rajasthan
    "rajasthan": "Rajasthan",
    "rajastan": "Rajasthan",
    "raj": "Rajasthan",
    "rj": "Rajasthan",
    "jaipur": "Rajasthan",
    "jodhpur": "Rajasthan",
    "udaipur": "Rajasthan",
    "kota": "Rajasthan",

    # West Bengal
    "west bengal": "West Bengal",
    "westbengal": "West Bengal",
    "bengal": "West Bengal",
    "wb": "West Bengal",
    "kolkata": "West Bengal",
    "paschim banga": "West Bengal",

    # Maharashtra
    "maharashtra": "Maharashtra",
    "maharastra": "Maharashtra",
    "maharashtr": "Maharashtra",
    "maha": "Maharashtra",
    "mh": "Maharashtra",
    "mumbai": "Maharashtra",
    "pune": "Maharashtra",
    "nagpur": "Maharashtra",
    "nashik": "Maharashtra",
    "aurangabad": "Maharashtra",

    # Karnataka
    "karnataka": "Karnataka",
    "karnatak": "Karnataka",
    "kar": "Karnataka",
    "ka": "Karnataka",
    "bengaluru": "Karnataka",
    "bangalore": "Karnataka",
    "mysore": "Karnataka",

    # Uttar Pradesh
    "uttar pradesh": "Uttar Pradesh",
    "uttarpradesh": "Uttar Pradesh",
    "up": "Uttar Pradesh",
    "lucknow": "Uttar Pradesh",
    "kanpur": "Uttar Pradesh",
    "varanasi": "Uttar Pradesh",
    "agra": "Uttar Pradesh",

    # Gujarat
    "gujarat": "Gujarat",
    "gujrat": "Gujarat",
    "gj": "Gujarat",
    "ahmedabad": "Gujarat",
    "gandhinagar": "Gujarat",
    "surat": "Gujarat",

    # Kerala
    "kerala": "Kerala",
    "kl": "Kerala",
    "thiruvananthapuram": "Kerala",
    "kochi": "Kerala",

    # Punjab
    "punjab": "Punjab",
    "pb": "Punjab",
    "amritsar": "Punjab",
    "ludhiana": "Punjab",

    # Madhya Pradesh
    "madhya pradesh": "Madhya Pradesh",
    "madhyapradesh": "Madhya Pradesh",
    "mp": "Madhya Pradesh",
    "bhopal": "Madhya Pradesh",
    "indore": "Madhya Pradesh",

    # Bihar
    "bihar": "Bihar",
    "br": "Bihar",
    "patna": "Bihar",

    # Telangana
    "telangana": "Telangana",
    "ts": "Telangana",
    "tg": "Telangana",
    "hyderabad": "Telangana",

    # Andhra Pradesh
    "andhra pradesh": "Andhra Pradesh",
    "andhrapradesh": "Andhra Pradesh",
    "andhra": "Andhra Pradesh",
    "ap": "Andhra Pradesh",
    "amaravati": "Andhra Pradesh",
    "visakhapatnam": "Andhra Pradesh",

    # Odisha
    "odisha": "Odisha",
    "orissa": "Odisha",
    "od": "Odisha",
    "bhubaneswar": "Odisha",

    # Haryana
    "haryana": "Haryana",
    "hr": "Haryana",
    "gurugram": "Haryana",
    "gurgaon": "Haryana",

    # Assam
    "assam": "Assam",
    "as": "Assam",
    "guwahati": "Assam",

    # Jharkhand
    "jharkhand": "Jharkhand",
    "jh": "Jharkhand",
    "ranchi": "Jharkhand",

    # Chhattisgarh
    "chhattisgarh": "Chhattisgarh",
    "chattisgarh": "Chhattisgarh",
    "cg": "Chhattisgarh",
    "raipur": "Chhattisgarh",

    # Himachal Pradesh
    "himachal pradesh": "Himachal Pradesh",
    "himachal": "Himachal Pradesh",
    "hp": "Himachal Pradesh",
    "shimla": "Himachal Pradesh",

    # Uttarakhand
    "uttarakhand": "Uttarakhand",
    "uttaranchal": "Uttarakhand",
    "dehradun": "Uttarakhand",

    # Goa
    "goa": "Goa",

    # Delhi
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "nct": "Delhi",
    "dl": "Delhi",

    # Jammu & Kashmir
    "jammu and kashmir": "Jammu and Kashmir",
    "jammu & kashmir": "Jammu and Kashmir",
    "jammu": "Jammu and Kashmir",
    "kashmir": "Jammu and Kashmir",
    "j&k": "Jammu and Kashmir",
    "jk": "Jammu and Kashmir",

    # Ladakh
    "ladakh": "Ladakh",
    "leh": "Ladakh",

    # Chandigarh
    "chandigarh": "Chandigarh",

    # Puducherry
    "puducherry": "Puducherry",
    "pondicherry": "Puducherry",
    "py": "Puducherry",

    # Northeast states
    "tripura": "Tripura",
    "meghalaya": "Meghalaya",
    "manipur": "Manipur",
    "nagaland": "Nagaland",
    "mizoram": "Mizoram",
    "arunachal pradesh": "Arunachal Pradesh",
    "arunachal": "Arunachal Pradesh",
    "sikkim": "Sikkim",
}

# Two-letter codes that could conflict with common English words
AMBIGUOUS_SHORT_CODES = {"up", "as", "in", "or", "is", "at", "to", "do", "no", "go", "so", "he", "we", "me", "my"}


def normalize_state(state_input):
    """
    Normalizes a state name or code to its canonical title.
    Returns canonical state name or None.
    """
    if not state_input:
        return None
    s = str(state_input).strip().lower()
    # Strip state / ut suffixes
    s = re.sub(r'[\s_-]*(state|ut|u\.t\.|pradesh)$', r' pradesh', s) if 'pradesh' in s else re.sub(r'[\s_-]*(state|ut|u\.t\.)$', '', s)
    s = s.strip()

    if s in STATE_ALIAS_MAP:
        return STATE_ALIAS_MAP[s]

    for canonical in CANONICAL_STATES:
        if canonical.lower() == s:
            return canonical

    return None


def extract_state_from_query(query_text):
    """
    Scans a query string for Indian state names, aliases, or city indicators.
    Returns canonical state string, or None if no state is specified.
    """
    if not query_text:
        return None

    raw_lower = query_text.lower()

    # 1. Multi-word phrases first (e.g. "tamil nadu", "west bengal", "uttar pradesh", "jammu and kashmir")
    for phrase in sorted(STATE_ALIAS_MAP.keys(), key=lambda x: len(x), reverse=True):
        if " " in phrase or len(phrase) > 3:
            pattern = r'\b' + re.escape(phrase) + r'\b'
            if re.search(pattern, raw_lower):
                return STATE_ALIAS_MAP[phrase]

    # 2. Short codes with contextual indicators (e.g. "in TN", "in UP", "for RJ", "TN state")
    for code, canonical in STATE_ALIAS_MAP.items():
        if len(code) <= 3:
            if code in AMBIGUOUS_SHORT_CODES:
                # Require contextual cues like "in up", "up state", "for up"
                context_pattern = r'\b(in|for|of|state|from)\s+' + re.escape(code) + r'\b|\b' + re.escape(code) + r'\s+(state|govt|government|schemes?)\b'
                if re.search(context_pattern, raw_lower):
                    return canonical
                # Check uppercase in raw query
                if re.search(r'\b' + re.escape(code.upper()) + r'\b', query_text):
                    return canonical
            else:
                pattern = r'\b' + re.escape(code) + r'\b'
                if re.search(pattern, raw_lower):
                    return canonical

    return None
