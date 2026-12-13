from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from ai.chatbot_service import ChatbotService
from .search_engine import search_schemes

class ChatbotQueryView(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        query = request.data.get('query', '').strip()
        if not query:
            return Response({'error': 'Please provide a non-empty user query'}, status=status.HTTP_400_BAD_REQUEST)

        # Context and conversation history for follow-ups
        conversation_history = request.data.get('history') or request.data.get('conversation_history') or []
        client_context = request.data.get('context') or {}

        # Get user profile if authenticated
        user_profile = None
        user_summary = ""
        if request.user.is_authenticated and hasattr(request.user, 'profile'):
            user_profile = request.user.profile
            user_summary = f"Age: {user_profile.age}, Gender: {user_profile.gender}, State: {user_profile.state}, Occupation: {user_profile.occupation}, Farmer: {user_profile.is_farmer}, Student: {user_profile.is_student}"

        # Intelligent search engine matching with strict 3-sector allowlist and state filtering
        relevant_schemes, search_intent = search_schemes(
            query,
            user_profile=user_profile,
            conversation_history=conversation_history,
            context=client_context
        )

        # Generate response using ChatbotService
        service = ChatbotService()
        result = service.generate_response(
            query,
            context_schemes=relevant_schemes,
            user_profile_summary=user_summary,
            search_intent=search_intent
        )

        # Build detailed referenced scheme payload for frontend cards
        serialized_schemes = []
        for s in relevant_schemes:
            rules_list = [r.description for r in s.eligibility_rules.all() if r.description]
            if not rules_list:
                rules_list = [f"{r.attribute} {r.operator} {r.value}" for r in s.eligibility_rules.all()]

            serialized_schemes.append({
                'scheme_id': s.scheme_id,
                'scheme_name': s.scheme_name,
                'sector': s.sector,
                'sector_display': s.sector_display,
                'category': s.category,
                'category_display': s.get_category_display(),
                'scheme_type': s.scheme_type,
                'scheme_type_display': s.get_scheme_type_display(),
                'applicable_state': s.applicable_state,
                'ministry': s.ministry,
                'short_description': s.short_description,
                'benefits': s.benefits,
                'benefit_amount': s.benefit_amount,
                'application_link': s.application_link,
                'official_website': s.official_website,
                'portal_path': f"/schemes/{s.scheme_id}",
                'eligibility_rules': rules_list,
                'required_documents': [d.document_name for d in s.required_documents.all()[:6]]
            })

        active_context = {
            'sector': search_intent.get('active_sector'),
            'state': search_intent.get('active_state'),
            'beneficiary': search_intent.get('beneficiary'),
        }

        return Response({
            'query': query,
            'answer': result['answer'],
            'source': result['source'],
            'is_fallback': result['is_fallback'],
            'referenced_schemes': serialized_schemes,
            'search_intent': search_intent,
            'context': active_context
        }, status=status.HTTP_200_OK)
