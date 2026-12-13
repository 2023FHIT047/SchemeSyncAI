from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from .models import GovernmentScheme, SavedScheme
from .serializers import GovernmentSchemeSerializer, SavedSchemeSerializer


class SchemePagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 60

    def get_page_size(self, request):
        limit = request.query_params.get('limit')
        if limit is not None:
            try:
                return min(int(limit), self.max_page_size)
            except (TypeError, ValueError):
                pass
        return super().get_page_size(request)

    def get_paginated_response(self, data):
        return Response({
            'count': self.page.paginator.count,
            'page_size': self.get_page_size(self.request),
            'current_page': self.page.number,
            'total_pages': self.page.paginator.num_pages,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
        })


from .state_utils import normalize_state

class SchemeListView(generics.ListCreateAPIView):
    serializer_class = GovernmentSchemeSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)
    pagination_class = SchemePagination

    def get_queryset(self):
        # 1. Strict Allowlist: ONLY schemes belonging to the 3 allowed sectors
        queryset = GovernmentScheme.objects.filter(
            category__in=GovernmentScheme.ALLOWED_CATEGORIES,
            scheme_status='ACTIVE'
        )
        
        # Filtering parameters
        category = self.request.query_params.get('category', None)
        sector = self.request.query_params.get('sector', None)
        state = self.request.query_params.get('state', None)
        scheme_type = self.request.query_params.get('scheme_type', None)
        benefit_type = self.request.query_params.get('benefit_type', None)
        search_query = self.request.query_params.get('search', None)

        target_cat = category or sector
        if target_cat:
            cat_upper = target_cat.strip().upper()
            if cat_upper in ['STUDENT', 'EDUCATION']:
                queryset = queryset.filter(category='EDUCATION')
            elif cat_upper in ['FARMER', 'AGRICULTURE']:
                queryset = queryset.filter(category='FARMER')
            elif cat_upper in ['WOMEN', 'WOMEN_CHILD', 'WOMEN_WELFARE']:
                queryset = queryset.filter(category='WOMEN_CHILD')
            else:
                # Unsupported category requested - strictly return empty
                return GovernmentScheme.objects.none()

        if state and state.strip().lower() not in ('all', 'all india', 'all states', 'all states / pan-india', ''):
            canonical_state = normalize_state(state.strip()) or state.strip()
            # Return schemes specific to that state + verified Central Government schemes applicable to all states
            queryset = queryset.filter(
                Q(applicable_state__iexact=canonical_state) |
                (Q(applicable_state__iexact='All India') & Q(scheme_type__in=['CENTRAL', 'JOINT']))
            )

        if scheme_type:
            queryset = queryset.filter(scheme_type__iexact=scheme_type)

        if benefit_type:
            queryset = queryset.filter(benefit_type__iexact=benefit_type)

        if search_query:
            import re
            sq_norm = search_query.strip().lower()
            if not target_cat:
                if any(w in sq_norm for w in ['farmer', 'farmers', 'kisan', 'agriculture', 'crop', 'crops']):
                    queryset = queryset.filter(category='FARMER')
                elif any(w in sq_norm for w in ['education', 'student', 'students', 'scholarship', 'scholarships', 'study', 'college', 'school']):
                    queryset = queryset.filter(category='EDUCATION')
                elif any(w in sq_norm for w in ['women', 'woman', 'girl', 'girls', 'female', 'mahila', 'ladki', 'matru', 'maternity']):
                    queryset = queryset.filter(category='WOMEN_CHILD')

            stop_words = {'scheme', 'schemes', 'for', 'in', 'the', 'and', 'of', 'to', 'a', 'an'}
            tokens = [w for w in re.findall(r'\w+', sq_norm) if len(w) > 2 and w not in stop_words]
            if tokens:
                token_q = Q()
                for t in tokens:
                    token_q |= (
                        Q(scheme_name__icontains=t) |
                        Q(short_description__icontains=t) |
                        Q(ministry__icontains=t) |
                        Q(benefits__icontains=t) |
                        Q(subcategory__icontains=t)
                    )
                queryset = queryset.filter(token_q)

        return queryset

class SchemeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = GovernmentScheme.objects.all()
    serializer_class = GovernmentSchemeSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)
    lookup_field = 'scheme_id'

class SavedSchemeListView(generics.ListCreateAPIView):
    serializer_class = SavedSchemeSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return SavedScheme.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class SavedSchemeDetailView(generics.DestroyAPIView):
    serializer_class = SavedSchemeSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return SavedScheme.objects.filter(user=self.request.user)

class ToggleSaveSchemeView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, scheme_id):
        try:
            scheme = GovernmentScheme.objects.get(scheme_id=scheme_id)
        except GovernmentScheme.DoesNotExist:
            return Response({'error': 'Scheme not found'}, status=status.HTTP_404_NOT_FOUND)

        saved_item = SavedScheme.objects.filter(user=request.user, scheme=scheme).first()
        if saved_item:
            saved_item.delete()
            return Response({'saved': False, 'message': 'Scheme removed from saved list'}, status=status.HTTP_200_OK)
        else:
            SavedScheme.objects.create(user=request.user, scheme=scheme)
            return Response({'saved': True, 'message': 'Scheme saved successfully'}, status=status.HTTP_201_CREATED)

class SchemeCompareView(APIView):
    permission_classes = (permissions.AllowAny,)

    def get(self, request):
        scheme_ids = request.query_params.get('ids', '')
        if not scheme_ids:
            return Response({'error': 'Please provide comma-separated scheme_ids parameter (e.g. ?ids=pm-kisan,beti-bachao)'}, status=status.HTTP_400_BAD_REQUEST)
        
        id_list = [sid.strip() for sid in scheme_ids.split(',') if sid.strip()]
        schemes = list(GovernmentScheme.objects.prefetch_related('eligibility_rules', 'required_documents').filter(
            scheme_id__in=id_list,
            category__in=GovernmentScheme.ALLOWED_CATEGORIES
        ))
        
        # Preserve user selection ordering
        scheme_map = {s.scheme_id: s for s in schemes}
        ordered_schemes = [scheme_map[sid] for sid in id_list if sid in scheme_map]

        serializer = GovernmentSchemeSerializer(ordered_schemes, many=True, context={'request': request})
        return Response({'compared_schemes': serializer.data})

