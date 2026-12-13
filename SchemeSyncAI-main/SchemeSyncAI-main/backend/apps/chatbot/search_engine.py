import re
from difflib import SequenceMatcher
from django.db.models import Q
from apps.schemes.models import GovernmentScheme
from apps.schemes.state_utils import normalize_state, extract_state_from_query

TYPO_MAP = {
    'eduction': 'education',
    'educaton': 'education',
    'edukation': 'education',
    'scolarship': 'scholarship',
    'scholarhip': 'scholarship',
    'sholarship': 'scholarship',
    'scholarshps': 'scholarships',
    'fellowhip': 'fellowship',
    'colg': 'college',
    'college': 'college',
    'engg': 'engineering',
    'enginearing': 'engineering',
    'engeneering': 'engineering',
    'maharastra': 'maharashtra',
    'maharasta': 'maharashtra',
    'tamilnadu': 'tamil nadu',
    'rajastan': 'rajasthan',
    'westbengal': 'west bengal',
    'framers': 'farmers',
    'farme': 'farmer',
    'farmar': 'farmer',
    'womne': 'women',
    'wemen': 'women',
    'femal': 'female',
    'schme': 'scheme',
    'schem': 'scheme',
    'skeme': 'scheme',
    'yojna': 'yojana',
    'yojnas': 'yojana',
    'yojanas': 'yojana',
    'bima': 'insurance',
    'beema': 'insurance',
    'insurence': 'insurance',
    'kisan': 'farmer',
    'kisans': 'farmers',
    'krishi': 'agriculture',
    'mahila': 'women',
    'ladki': 'girl',
    'balika': 'girl',
}

SCHEME_ALIASES = {
    'pm-kisan': ['pm kisan', 'pmkisan', 'kisan samman nidhi', 'pm kisan samman'],
    'pm-fasal-bima': ['pmfby', 'pm fasal bima', 'fasal bima', 'crop insurance', 'fasal bima yojana'],
    'post-matric-scholarship': ['post matric', 'post-matric', 'post matric scholarship', 'sc st obc scholarship', 'nsp post matric'],
    'central-sector-scholarship': ['central sector scholarship', 'central sector scheme', 'merit scholarship', 'top class education'],
    'sukanya-samriddhi': ['sukanya samriddhi', 'ssy', 'sukanya', 'girl child scheme', 'sukanya samriddhi yojana'],
    'pmmvy-scheme': ['pmmvy', 'matru vandana', 'matritva vandana', 'pregnant women scheme', 'maternity benefit'],
    'ladli-behna-maharashtra': ['ladli behna', 'majhi ladki bahin', 'ladki bahin', 'maharashtra ladki bahin'],
    'savitribai-phule-scholarship': ['savitribai phule', 'savitribai phule scholarship', 'savitribai', 'maharashtra girl scholarship'],
    'pragati-scholarship-girls': ['pragati scholarship', 'aicte pragati', 'pragati', 'pragati girl scholarship', 'technical scholarship girls', 'engineering scholarship'],
    'pudhumai-penn-tn': ['pudhumai penn', 'moovalur ramamirtham', 'pudhumai pen', 'tamil nadu girl higher education'],
    'tn-uzhavar-pathukappu': ['uzhavar pathukappu', 'tn uzhavar', 'tamil nadu farmer security', 'uzhavar pathukappu thittam'],
    'kalaignar-magalir-urimai-tn': ['kalaignar magalir urimai', 'magalir urimai', 'kmut', 'tamil nadu women rights grant'],
    'kisan-mitra-urja-rajasthan': ['kisan mitra urja', 'rajasthan kisan mitra', 'rajasthan agriculture electricity subsidy', 'kisan urja yojana'],
    'rajasthan-uttar-matric': ['rajasthan uttar matric', 'rajasthan post matric', 'sjed scholarship rajasthan'],
    'rajasthan-kanya-shadi-sahyog': ['kanya kanyadan', 'hathleva yojana', 'rajasthan marriage assistance', 'mukhyamantri kanya kanyadan'],
    'lakshmir-bhandar-wb': ['lakshmir bhandar', 'lakshmi bhandar', 'wb women financial assistance', 'lokkhi bhandar'],
    'kanyashree-prakalpa-wb': ['kanyashree', 'kanyashree prakalpa', 'k1 k2 scholarship', 'wb girl student grant'],
    'krishak-bandhu-wb': ['krishak bandhu', 'krishak bandhu natun', 'wb farmer income', 'krishak bandhu yojana'],
    'namo-shetkari-maharashtra': ['namo shetkari', 'namo shetkari mahasanman', 'maharashtra farmer 6000', 'nsmn'],
}

UNSUPPORTED_SECTOR_KEYWORDS = {
    'HEALTHCARE': [
        'health', 'healthcare', 'hospital', 'medical', 'disease', 'illness', 'treatment',
        'ayushman', 'pmjay', 'doctor', 'medicine', 'mediclaim', 'surgery'
    ],
    'HOUSING': [
        'housing', 'house', 'home', 'awas', 'pmay', 'shelter', 'flat'
    ],
    'PENSION': [
        'pension', 'pensions', 'senior citizen', 'senior citizens', 'old age', 'elderly', 'retirement', 'atal pension', 'apy'
    ],
    'BUSINESS': [
        'business', 'startup', 'startups', 'mudra', 'standup india', 'msme', 'commercial', 'shopkeeper', 'enterprise', 'enterprises'
    ],
    'EMPLOYMENT_GENERAL': [
        'employment', 'job', 'jobs', 'mnrega', 'unemployment', 'berojgari', 'nrega', 'rozgar'
    ]
}

def normalize_text(text):
    text = text.lower()
    for typo, correction in TYPO_MAP.items():
        text = re.sub(r'\b' + re.escape(typo) + r'\b', correction, text)
    return text


def detect_unsupported_sector(norm_query):
    """
    Checks if user is asking for an unsupported sector (healthcare, housing, pension, business, general employment)
    when no allowed sector intent is present.
    """
    for sector_name, words in UNSUPPORTED_SECTOR_KEYWORDS.items():
        for w in words:
            if re.search(r'\b' + re.escape(w) + r'\b', norm_query):
                return sector_name, w
    return None, None


def search_schemes(user_query, user_profile=None, conversation_history=None, context=None):
    """
    Intelligently classify, search, and rank GovernmentScheme instances strictly within
    the three allowed sectors:
      1. STUDENT (Education & Student Welfare)
      2. FARMER (Farmers & Agriculture)
      3. WOMEN (Women Welfare)

    Applies:
      - Strict Sector Allowlist
      - Strict State-wise Filtering (requested state + verified Central schemes; excludes all other states)
      - Conversation Context Preservation (preserves state and sector across follow-ups)
      - Query Classification & Disambiguation
      - Unsupported Sector Rejection with polite explanation
    """
    norm_query = normalize_text(user_query)
    raw_lower = user_query.lower()

    # Extract previous context if provided
    prev_sector = None
    prev_state = None
    prev_beneficiary = None
    if context and isinstance(context, dict):
        prev_sector = context.get('sector')
        prev_state = context.get('state')
        prev_beneficiary = context.get('beneficiary')
    elif conversation_history and isinstance(conversation_history, list):
        for msg in reversed(conversation_history):
            if isinstance(msg, dict) and msg.get('context'):
                c = msg['context']
                prev_sector = prev_sector or c.get('sector')
                prev_state = prev_state or c.get('state')
                prev_beneficiary = prev_beneficiary or c.get('beneficiary')
                break

    # 1. Direct scheme lookup check
    direct_matched_scheme_id = None
    for scheme_id, aliases in SCHEME_ALIASES.items():
        if scheme_id in raw_lower or scheme_id in norm_query:
            direct_matched_scheme_id = scheme_id
            break
        for alias in aliases:
            if alias in raw_lower or alias in norm_query:
                direct_matched_scheme_id = scheme_id
                break
        if direct_matched_scheme_id:
            break

    # 2. Extract sector signals from current query
    is_women_intent = any(re.search(r'\b' + re.escape(w) + r'\b', norm_query) for w in [
        'women', 'woman', 'girl', 'girls', 'female', 'females', 'mother', 'mothers',
        'maternal', 'maternity', 'pregnancy', 'pregnant', 'lactating', 'mahila',
        'ladki', 'behna', 'kanya', 'widow', 'widows', 'beti', 'matru', 'women empowerment', 'daughter'
    ])

    is_education_intent = any(re.search(r'\b' + re.escape(w) + r'\b', norm_query) for w in [
        'education', 'student', 'students', 'scholarship', 'scholarships',
        'study', 'college', 'school', 'university', 'tuition', 'matric', 'degree',
        'diploma', 'engineering', 'fellowship', 'fellowships', 'stipend', 'phd',
        'higher education', 'academic', 'hostel'
    ])

    is_farmer_intent = any(re.search(r'\b' + re.escape(w) + r'\b', norm_query) for w in [
        'farmer', 'farmers', 'kisan', 'crop', 'crops', 'agriculture', 'agricultural',
        'farming', 'cultivator', 'cultivators', 'land', 'sowing', 'harvest', 'krishi',
        'tractor', 'fertilizer', 'fasal', 'crop insurance', 'irrigation', 'horticulture'
    ])

    # 3. Detect state in query
    state_in_query = extract_state_from_query(user_query)

    # 4. Check for unsupported sectors (healthcare, housing, pension, business, general jobs)
    # Only trigger if user did not ask for any allowed sector
    has_allowed_intent = is_women_intent or is_education_intent or is_farmer_intent or direct_matched_scheme_id
    if not has_allowed_intent:
        unsupported_sector, trigger_word = detect_unsupported_sector(norm_query)
        if unsupported_sector:
            sector_label_map = {
                'HEALTHCARE': 'general healthcare and hospital medical insurance',
                'HOUSING': 'general housing and urban infrastructure',
                'PENSION': 'general senior citizen and retirement pension',
                'BUSINESS': 'commercial business loans and startup financing',
                'EMPLOYMENT_GENERAL': 'general employment and unemployment allowance',
            }
            label = sector_label_map.get(unsupported_sector, 'unsupported sectors')
            return [], {
                'status': 'UNSUPPORTED_SECTOR',
                'explanation': (
                    f"SchemeSync AI currently supports schemes exclusively for three sectors:\n"
                    f"1. **Students & Education** (Scholarships, tuition support, fellowships, and student aid)\n"
                    f"2. **Farmers & Agriculture** (Crop insurance, subsidies, and farmer financial assistance)\n"
                    f"3. **Women Welfare** (Maternity benefits, women empowerment, and financial grants)\n\n"
                    f"We currently do not cover **{label}**. Please ask for schemes related to students, farmers, or women welfare!"
                ),
                'requested_sector': None,
                'active_sector': None,
                'active_state': state_in_query or prev_state,
                'direct_matched_scheme_id': None,
            }

    # 5. Resolve active sector with conversation context preservation
    active_sector = None
    if is_farmer_intent and not is_education_intent and not is_women_intent:
        active_sector = 'FARMER'
    elif is_education_intent and not is_farmer_intent and not is_women_intent:
        active_sector = 'STUDENT'
    elif is_women_intent and not is_farmer_intent and not is_education_intent:
        active_sector = 'WOMEN'
    elif is_education_intent and is_women_intent:
        active_sector = 'STUDENT_WOMEN'
    elif is_farmer_intent and is_women_intent:
        active_sector = 'FARMER_WOMEN'
    elif direct_matched_scheme_id:
        # Resolve sector from direct scheme
        direct_scheme = GovernmentScheme.objects.filter(scheme_id=direct_matched_scheme_id).first()
        if direct_scheme:
            active_sector = direct_scheme.sector
    else:
        # Fall back to previous sector from conversation context if follow-up
        if prev_sector:
            active_sector = prev_sector
            if prev_sector == 'STUDENT':
                is_education_intent = True
            elif prev_sector == 'FARMER':
                is_farmer_intent = True
            elif prev_sector == 'WOMEN':
                is_women_intent = True
            elif prev_sector == 'STUDENT_WOMEN':
                is_education_intent = True
                is_women_intent = True

    # 6. Resolve active state with conversation context preservation
    active_state = state_in_query or prev_state

    # 7. Check for Ambiguous Query (no sector identifiable and no direct match)
    if not active_sector and not direct_matched_scheme_id:
        return [], {
            'status': 'AMBIGUOUS',
            'explanation': (
                "Please specify which sector or beneficiary you are looking for. SchemeSync AI provides schemes in:\n"
                "• **Students & Education** (e.g. *Education schemes in Tamil Nadu*, *Engineering scholarships*)\n"
                "• **Farmers & Agriculture** (e.g. *Farmer schemes in Rajasthan*, *Crop insurance*)\n"
                "• **Women Welfare** (e.g. *Women welfare schemes in West Bengal*, *Maternity support*)\n\n"
                "You can also include your state to see state-specific welfare benefits!"
            ),
            'requested_sector': None,
            'active_sector': None,
            'active_state': active_state,
            'direct_matched_scheme_id': None,
        }

    # 8. Query database: STRICT ALLOWLIST ENFORCEMENT
    # Filter strictly to the 3 allowed categories (EDUCATION, FARMER, WOMEN_CHILD) and ACTIVE schemes
    queryset = GovernmentScheme.objects.prefetch_related('eligibility_rules', 'required_documents').filter(
        category__in=GovernmentScheme.ALLOWED_CATEGORIES,
        scheme_status='ACTIVE'
    )

    # Apply strict sector filter
    if active_sector == 'FARMER':
        queryset = queryset.filter(category='FARMER')
    elif active_sector == 'STUDENT':
        queryset = queryset.filter(category='EDUCATION')
    elif active_sector == 'WOMEN':
        queryset = queryset.filter(category='WOMEN_CHILD')
    elif active_sector == 'STUDENT_WOMEN':
        queryset = queryset.filter(category__in=['EDUCATION', 'WOMEN_CHILD'])
    elif active_sector == 'FARMER_WOMEN':
        queryset = queryset.filter(category__in=['FARMER', 'WOMEN_CHILD'])

    # Apply strict state filter
    if active_state:
        # Return ONLY schemes specific to that state, OR verified Central schemes applicable to All India
        # STRICTLY EXCLUDE schemes belonging to any other state
        queryset = queryset.filter(
            Q(applicable_state__iexact=active_state) |
            (Q(applicable_state__iexact='All India') & Q(scheme_type__in=['CENTRAL', 'JOINT']))
        )

    all_schemes = list(queryset)

    # 9. Beneficiary & condition keyword extraction
    is_engineering = any(re.search(r'\b' + re.escape(w) + r'\b', norm_query) for w in ['engineering', 'technical', 'btech', 'polytechnic'])
    is_sc_st_obc = any(re.search(r'\b' + re.escape(w) + r'\b', norm_query) for w in ['sc', 'st', 'obc', 'caste', 'minority', 'backward', 'ews'])
    is_merit = any(re.search(r'\b' + re.escape(w) + r'\b', norm_query) for w in ['merit', '80th', 'top class', 'topper', 'marks'])
    is_girl_student = is_women_intent and is_education_intent

    stop_words = {'the', 'for', 'and', 'are', 'what', 'which', 'any', 'give', 'tell', 'show', 'please', 'scheme', 'schemes', 'yojana', 'yojanas', 'in', 'of', 'to', 'only', 'all'}
    query_tokens = [w for w in re.findall(r'\w+', norm_query) if len(w) > 2 and w not in stop_words]

    # 10. Scoring and ranking
    scored_schemes = []
    for scheme in all_schemes:
        rules = list(scheme.eligibility_rules.all())
        rules_text = ' '.join([r.description.lower() for r in rules if r.description])
        name_lower = scheme.scheme_name.lower()
        desc_lower = (scheme.short_description + ' ' + scheme.detailed_description + ' ' + scheme.benefits).lower()

        score = 0

        # Direct scheme match
        if direct_matched_scheme_id and scheme.scheme_id == direct_matched_scheme_id:
            score += 200

        if scheme.scheme_name.lower() in norm_query or scheme.scheme_id.replace('-', ' ') in norm_query:
            score += 100

        # State match bonus (give high preference to state-specific schemes over All India Central)
        if active_state:
            if scheme.applicable_state.lower() == active_state.lower():
                score += 50
            elif scheme.applicable_state.lower() == 'all india':
                score += 20

        # Sector alignment
        if active_sector == 'STUDENT' and scheme.category == 'EDUCATION':
            score += 30
        elif active_sector == 'FARMER' and scheme.category == 'FARMER':
            score += 30
        elif active_sector == 'WOMEN' and scheme.category == 'WOMEN_CHILD':
            score += 30
        elif active_sector == 'STUDENT_WOMEN':
            if scheme.category == 'EDUCATION' and any(r.attribute == 'gender' and 'FEMALE' in str(r.value).upper() for r in rules):
                score += 60
            elif scheme.category in ['EDUCATION', 'WOMEN_CHILD']:
                score += 30

        # Beneficiary / Condition matching
        if is_engineering:
            if any(w in desc_lower or w in name_lower for w in ['engineering', 'technical', 'degree/diploma', 'aicte']):
                score += 60
        if is_sc_st_obc:
            if any(w in name_lower or w in desc_lower or w in rules_text for w in ['sc', 'st', 'obc', 'caste']):
                score += 40
        if is_merit:
            if any(w in name_lower or w in desc_lower for w in ['merit', 'top class']):
                score += 40
        if is_girl_student:
            if any(r.attribute == 'gender' and 'FEMALE' in str(r.value).upper() for r in rules):
                score += 40

        # Query token matching
        for token in query_tokens:
            if token in name_lower:
                score += 20
            elif token in desc_lower:
                score += 8
            elif token in rules_text:
                score += 8

        # Profile context boost
        if user_profile:
            if getattr(user_profile, 'state', None) and user_profile.state.lower() == scheme.applicable_state.lower():
                score += 10
            if getattr(user_profile, 'is_farmer', False) and scheme.category == 'FARMER':
                score += 10
            if getattr(user_profile, 'is_student', False) and scheme.category == 'EDUCATION':
                score += 10
            if getattr(user_profile, 'gender', '') == 'FEMALE' and scheme.category == 'WOMEN_CHILD':
                score += 10

        scored_schemes.append((scheme, score))

    scored_schemes.sort(key=lambda x: x[1], reverse=True)

    if direct_matched_scheme_id:
        results = [s for s, sc in scored_schemes if sc >= 100]
        if not results and scored_schemes:
            results = [scored_schemes[0][0]]
    else:
        results = [s for s, sc in scored_schemes if sc > 0]
        if not results and scored_schemes:
            results = [scored_schemes[0][0]]

    final_results = results[:6]

    resolved_beneficiary = 'engineering' if is_engineering else (prev_beneficiary if not (is_farmer_intent or is_women_intent) else None)

    return final_results, {
        'status': 'OK',
        'direct_matched_scheme_id': direct_matched_scheme_id,
        'active_sector': active_sector,
        'active_state': active_state,
        'is_women_intent': is_women_intent or active_sector in ('WOMEN', 'STUDENT_WOMEN', 'FARMER_WOMEN'),
        'is_education_intent': is_education_intent or active_sector in ('STUDENT', 'STUDENT_WOMEN'),
        'is_farmer_intent': is_farmer_intent or active_sector in ('FARMER', 'FARMER_WOMEN'),
        'beneficiary': resolved_beneficiary,
    }
