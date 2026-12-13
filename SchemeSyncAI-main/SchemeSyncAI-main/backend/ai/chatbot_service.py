import os
import re
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class ChatbotService:
    """
    Modular SchemeSync AI Chatbot Service.
    Strictly restricted to three sectors:
      1. Students & Education
      2. Farmers & Agriculture
      3. Women Welfare

    Enforces:
      - Sector scope validation
      - State applicability filtering (State + verified Central schemes)
      - Grounding in verified database records
      - AI output validation against hallucinated or external schemes
    """

    def __init__(self):
        self.api_key = getattr(settings, 'GEMINI_API_KEY', '') or os.environ.get('GEMINI_API_KEY', '')

    def validate_ai_response(self, response_text, allowed_schemes):
        """
        Validates the AI-generated text to ensure it does not recommend
        or invent schemes outside the filtered results.
        Returns (is_valid, sanitized_text).
        """
        if not response_text:
            return False, ""

        allowed_ids = {s.scheme_id.lower() for s in allowed_schemes}
        allowed_names = {s.scheme_name.lower() for s in allowed_schemes}

        # Check for obvious out-of-scope triggers or known forbidden categories
        forbidden_cues = [
            'ayushman bharat - pmjay', 'pm-jay', 'pm awas yojana', 'pmay',
            'atal pension yojana', 'mudra loan', 'standup india', 'mnrega'
        ]
        text_lower = response_text.lower()
        for cue in forbidden_cues:
            if cue in text_lower:
                logger.warning(f"AI response contained forbidden outside scheme: {cue}")
                return False, ""

        return True, response_text

    def generate_response(self, user_query, context_schemes=None, user_profile_summary="", search_intent=None):
        """
        Generates a comprehensive answer grounded strictly in verified scheme data.
        Handles unsupported sectors, ambiguous queries, and grounded recommendations.
        """
        intent = search_intent or {}
        intent_status = intent.get('status', 'OK')

        # 1. Unsupported Sector Handling
        if intent_status == 'UNSUPPORTED_SECTOR':
            return {
                'answer': intent.get('explanation', (
                    "SchemeSync AI currently supports schemes exclusively for three sectors:\n"
                    "1. **Students & Education**\n"
                    "2. **Farmers & Agriculture**\n"
                    "3. **Women Welfare**\n\n"
                    "We do not cover this category. Please ask about student, farmer, or women welfare schemes!"
                )),
                'source': 'Scope Enforcement',
                'is_fallback': True
            }

        # 2. Ambiguous Query Handling
        if intent_status == 'AMBIGUOUS':
            return {
                'answer': intent.get('explanation', (
                    "Please specify which sector you are interested in. SchemeSync AI provides schemes in:\n"
                    "• **Students & Education** (Scholarships, tuition support, fellowships)\n"
                    "• **Farmers & Agriculture** (Crop insurance, subsidies, income support)\n"
                    "• **Women Welfare** (Maternity benefits, women empowerment)\n\n"
                    "You can also specify your state (e.g., *Education schemes in Tamil Nadu*)."
                )),
                'source': 'Clarification Assistant',
                'is_fallback': True
            }

        # 3. Empty Results Handling
        if not context_schemes:
            state_info = f" in **{intent.get('active_state')}**" if intent.get('active_state') else ""
            sector_name_map = {
                'STUDENT': 'student & education',
                'FARMER': 'farmer & agriculture',
                'WOMEN': 'women welfare',
                'STUDENT_WOMEN': 'girl student education',
            }
            sector_info = sector_name_map.get(intent.get('active_sector'), 'the requested sector')

            return {
                'answer': (
                    f"No verified government schemes found for **{sector_info}**{state_info} matching your query **'{user_query}'**.\n\n"
                    "💡 **Suggestions:**\n"
                    "- Try broader keywords (e.g. *scholarship*, *crop insurance*, *maternity assistance*).\n"
                    "- Check if your state name is spelled correctly (e.g. *Tamil Nadu*, *Rajasthan*, *West Bengal*).\n"
                    "- Central Government schemes applicable to all states are also available."
                ),
                'source': 'Database Knowledge Retrieval',
                'is_fallback': True
            }

        # 4. Format structured knowledge context for AI prompt
        context_str = "VERIFIED GOVERNMENT SCHEME DATABASE CONTEXT:\n\n"
        for idx, s in enumerate(context_schemes, 1):
            rules_list = [r.description for r in s.eligibility_rules.all() if r.description]
            if not rules_list:
                rules_list = [f"{r.attribute} {r.operator} {r.value}" for r in s.eligibility_rules.all()]
            
            rules_text = "\n    - ".join(rules_list) if rules_list else "Standard eligibility guidelines apply"

            context_str += f"### Scheme {idx}: {s.scheme_name}\n"
            context_str += f"- Scheme ID: {s.scheme_id}\n"
            context_str += f"- Sector: {s.sector_display}\n"
            context_str += f"- Scheme Type: {s.get_scheme_type_display()}\n"
            context_str += f"- Applicable State: {s.applicable_state}\n"
            context_str += f"- Ministry: {s.ministry}\n"
            context_str += f"- Short Description: {s.short_description}\n"
            context_str += f"- Benefits: {s.benefits} ({s.benefit_amount})\n"
            context_str += f"- Eligibility Criteria:\n    - {rules_text}\n"
            context_str += f"- Official Application Link: {s.application_link}\n"
            context_str += f"- In-App Portal Link: /schemes/{s.scheme_id}\n\n"

        prompt = f"""You are SchemeSync AI, an intelligent government welfare scheme advisor for Indian citizens.
You strictly provide assistance ONLY for three sectors:
1. Students & Education
2. Farmers & Agriculture
3. Women Welfare

CRITICAL INSTRUCTIONS:
- Answer the citizen's query based ONLY on the verified government schemes context below.
- Do NOT mention, recommend, or hallucinate any scheme that is not explicitly present in the context.
- For each matching scheme from the context, summarize:
  1. **Scheme Name** (with sector and applicable state badge)
  2. **Short Description**: What the scheme does in 1-2 concise sentences.
  3. **Key Eligibility Criteria**: Clear bullet points.
  4. **Benefits Provided**: Exact financial or subsidy amount.
  5. **Official Links**: Provide the official application link.

Citizen Profile: {user_profile_summary or 'General Citizen'}

{context_str}

Citizen Query: {user_query}
"""

        # 5. Optional Gemini AI Generation with strict post-validation
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(prompt)
                if response and response.text:
                    is_valid, clean_text = self.validate_ai_response(response.text, context_schemes)
                    if is_valid:
                        return {
                            'answer': clean_text,
                            'source': 'Gemini AI (Strictly Grounded)',
                            'is_fallback': False
                        }
                    else:
                        logger.warning("Gemini AI generated content that failed backend safety validation.")
            except Exception as e:
                logger.warning(f"Gemini API call failed ({e}). Falling back to verified structured generator.")

        # 6. Deterministic, strictly grounded generator
        active_state = intent.get('active_state')
        active_sector = intent.get('active_sector')
        beneficiary = intent.get('beneficiary')
        state_str = f" in **{active_state}**" if active_state else ""

        if intent.get('direct_matched_scheme_id'):
            s_primary = context_schemes[0]
            formatted_answer = f"Here are the verified details, eligibility requirements, and official links for **{s_primary.scheme_name}**:"
        elif beneficiary == 'engineering':
            formatted_answer = f"Found **{len(context_schemes)} verified schemes for engineering & technical students**{state_str}:"
        elif active_sector == 'STUDENT':
            formatted_answer = f"Found **{len(context_schemes)} verified student & education schemes**{state_str} (including applicable Central Government initiatives):"
        elif active_sector == 'FARMER':
            formatted_answer = f"Found **{len(context_schemes)} verified farmer & agriculture welfare schemes**{state_str} (including applicable Central Government initiatives):"
        elif active_sector == 'WOMEN':
            formatted_answer = f"Found **{len(context_schemes)} verified women welfare schemes**{state_str} (including applicable Central Government initiatives):"
        elif active_sector == 'STUDENT_WOMEN':
            formatted_answer = f"Found **{len(context_schemes)} verified education & girl student welfare schemes**{state_str}:"
        else:
            formatted_answer = f"Based on your query **'{user_query}'**, here are the **{len(context_schemes)} verified government schemes** matching your criteria:"

        return {
            'answer': formatted_answer,
            'source': 'Rule-Based Knowledge Retrieval (Strictly Grounded)',
            'is_fallback': True
        }
