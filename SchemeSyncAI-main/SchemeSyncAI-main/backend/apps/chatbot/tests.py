from django.test import TestCase
from rest_framework.test import APIClient
from apps.schemes.models import GovernmentScheme
from apps.chatbot.search_engine import search_schemes
from ai.chatbot_service import ChatbotService

class ChatbotSectorAndStateRestrictionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # 1. Students & Education
        GovernmentScheme.objects.create(
            scheme_id="tn-pudhumai-penn",
            scheme_name="Tamil Nadu Higher Education Pudhumai Penn",
            category="EDUCATION",
            scheme_type="STATE",
            applicable_state="Tamil Nadu",
            short_description="Higher education stipend for female students and engineering diploma courses in Tamil Nadu.",
            benefits="₹1,000 / month",
            application_link="https://penkalvi.tn.gov.in/",
            official_website="https://tn.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="central-pragati-engg",
            scheme_name="AICTE Pragati Scholarship for Girl Students in Engineering",
            category="EDUCATION",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Central scholarship for girls enrolled in technical degree and engineering courses.",
            benefits="₹50,000 / year",
            application_link="https://scholarships.gov.in/",
            official_website="https://aicte-india.org/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="central-post-matric",
            scheme_name="Post-Matric Scholarship for SC/ST/OBC Students",
            category="EDUCATION",
            scheme_type="JOINT",
            applicable_state="All India",
            short_description="Tuition fee assistance and scholarship for college students across all states.",
            benefits="100% Fee Waiver",
            application_link="https://scholarships.gov.in/",
            official_website="https://scholarships.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="mh-savitribai-edu",
            scheme_name="Savitribai Phule Maharashtra Girl Scholarship",
            category="EDUCATION",
            scheme_type="STATE",
            applicable_state="Maharashtra",
            short_description="Maharashtra girl student scholarship.",
            benefits="₹3,000 / year",
            application_link="https://mahadbt.maharashtra.gov.in/",
            official_website="https://maharashtra.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

        # 2. Farmers & Agriculture
        GovernmentScheme.objects.create(
            scheme_id="rj-kisan-mitra",
            scheme_name="Mukhyamantri Kisan Mitra Urja Rajasthan",
            category="FARMER",
            scheme_type="STATE",
            applicable_state="Rajasthan",
            short_description="Agricultural electricity tariff subsidy for cultivating farmers in Rajasthan.",
            benefits="Up to ₹12,000 / year",
            application_link="https://energy.rajasthan.gov.in/",
            official_website="https://rajasthan.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="central-pm-kisan",
            scheme_name="Pradhan Mantri Kisan Samman Nidhi",
            category="FARMER",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Direct income support of ₹6,000 per year to farmers across India.",
            benefits="₹6,000 / year",
            application_link="https://pmkisan.gov.in/",
            official_website="https://pmkisan.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="central-pm-fasal-bima",
            scheme_name="Pradhan Mantri Fasal Bima Yojana",
            category="FARMER",
            scheme_type="JOINT",
            applicable_state="All India",
            short_description="Subsidized crop insurance against agricultural losses.",
            benefits="Up to 98% Premium Subsidy",
            application_link="https://pmfby.gov.in/",
            official_website="https://pmfby.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="mh-namo-shetkari",
            scheme_name="Namo Shetkari Mahasanman Maharashtra",
            category="FARMER",
            scheme_type="STATE",
            applicable_state="Maharashtra",
            short_description="Financial grant for landholding farmers in Maharashtra.",
            benefits="₹6,000 / year",
            application_link="https://mahadbt.maharashtra.gov.in/",
            official_website="https://maharashtra.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

        # 3. Women Welfare
        GovernmentScheme.objects.create(
            scheme_id="wb-lakshmir-bhandar",
            scheme_name="Lakshmir Bhandar West Bengal",
            category="WOMEN_CHILD",
            scheme_type="STATE",
            applicable_state="West Bengal",
            short_description="Universal monthly basic income grant for women in West Bengal.",
            benefits="₹1,000 / month",
            application_link="https://wb.gov.in/",
            official_website="https://wb.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="central-sukanya-samriddhi",
            scheme_name="Sukanya Samriddhi Yojana (SSY)",
            category="WOMEN_CHILD",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Tax-free savings scheme for girl children across India.",
            benefits="8.2% tax-free interest",
            application_link="https://www.indiapost.gov.in/",
            official_website="https://wcd.nic.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="central-pmmvy",
            scheme_name="Pradhan Mantri Matru Vandana Yojana",
            category="WOMEN_CHILD",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Maternity financial benefit for pregnant women and lactating mothers.",
            benefits="₹5,000 cash transfer",
            application_link="https://pmmvy.wcd.gov.in/",
            official_website="https://pmmvy.wcd.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="mh-ladli-behna",
            scheme_name="Mukhyamantri Majhi Ladki Bahin Maharashtra",
            category="WOMEN_CHILD",
            scheme_type="STATE",
            applicable_state="Maharashtra",
            short_description="Monthly cash assistance for women in Maharashtra.",
            benefits="₹1,500 / month",
            application_link="https://ladlibahin.maharashtra.gov.in/",
            official_website="https://maharashtra.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

        # 4. Out-of-scope controls in DB
        GovernmentScheme.objects.create(
            scheme_id="ayushman-general-health",
            scheme_name="Ayushman Bharat - PMJAY (General Healthcare)",
            category="HEALTHCARE",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="General public hospital insurance.",
            benefits="₹5 Lakh",
            application_link="https://pmjay.gov.in/",
            official_website="https://pmjay.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="pm-awas-housing",
            scheme_name="Pradhan Mantri Awas Yojana (General Housing)",
            category="HOUSING",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Housing subsidy for general public.",
            benefits="₹2.5 Lakh subsidy",
            application_link="https://pmay.gov.in/",
            official_website="https://pmay.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

    def setUp(self):
        self.client = APIClient()

    def test_student_query_in_tamil_nadu_excludes_other_states_and_sectors(self):
        """Query: 'Education schemes in Tamil Nadu' returns only TN education schemes and applicable Central education schemes."""
        response = self.client.post('/api/chatbot/query/', {'query': 'Education schemes in Tamil Nadu'}, format='json')
        self.assertEqual(response.status_code, 200)
        schemes = response.data['referenced_schemes']
        scheme_ids = [s['scheme_id'] for s in schemes]

        # Verify TN education and Central education schemes are returned
        self.assertIn("tn-pudhumai-penn", scheme_ids)
        self.assertIn("central-pragati-engg", scheme_ids)
        self.assertIn("central-post-matric", scheme_ids)

        # Exclude other-state education schemes
        self.assertNotIn("mh-savitribai-edu", scheme_ids)

        # Exclude pure farmer schemes and pure women schemes
        self.assertNotIn("central-pm-kisan", scheme_ids)
        self.assertNotIn("central-pm-fasal-bima", scheme_ids)
        self.assertNotIn("mh-namo-shetkari", scheme_ids)
        self.assertNotIn("mh-ladli-behna", scheme_ids)
        self.assertNotIn("central-pmmvy", scheme_ids)

        # Exclude outside sectors
        self.assertNotIn("ayushman-general-health", scheme_ids)
        self.assertNotIn("pm-awas-housing", scheme_ids)

    def test_farmer_query_in_rajasthan_excludes_other_states_and_sectors(self):
        """Query: 'Farmer schemes in Rajasthan' returns only Rajasthan farmer schemes and Central farmer schemes."""
        response = self.client.post('/api/chatbot/query/', {'query': 'Farmer schemes in Rajasthan'}, format='json')
        self.assertEqual(response.status_code, 200)
        schemes = response.data['referenced_schemes']
        scheme_ids = [s['scheme_id'] for s in schemes]

        # Verify Rajasthan and Central farmer schemes
        self.assertIn("rj-kisan-mitra", scheme_ids)
        self.assertIn("central-pm-kisan", scheme_ids)
        self.assertIn("central-pm-fasal-bima", scheme_ids)

        # Exclude other states
        self.assertNotIn("mh-namo-shetkari", scheme_ids)

        # Exclude student and women schemes
        self.assertNotIn("tn-pudhumai-penn", scheme_ids)
        self.assertNotIn("central-post-matric", scheme_ids)
        self.assertNotIn("wb-lakshmir-bhandar", scheme_ids)
        self.assertNotIn("central-sukanya-samriddhi", scheme_ids)

    def test_women_welfare_query_in_west_bengal_excludes_other_states_and_sectors(self):
        """Query: 'Women welfare schemes in West Bengal' returns only WB women welfare and Central women schemes."""
        response = self.client.post('/api/chatbot/query/', {'query': 'Women welfare schemes in West Bengal'}, format='json')
        self.assertEqual(response.status_code, 200)
        schemes = response.data['referenced_schemes']
        scheme_ids = [s['scheme_id'] for s in schemes]

        # Verify WB women scheme and Central women schemes
        self.assertIn("wb-lakshmir-bhandar", scheme_ids)
        self.assertIn("central-sukanya-samriddhi", scheme_ids)
        self.assertIn("central-pmmvy", scheme_ids)

        # Exclude other states
        self.assertNotIn("mh-ladli-behna", scheme_ids)

        # Exclude farmer and general student schemes
        self.assertNotIn("central-pm-kisan", scheme_ids)
        self.assertNotIn("rj-kisan-mitra", scheme_ids)
        self.assertNotIn("central-post-matric", scheme_ids)

    def test_unsupported_sector_queries_receive_polite_explanation(self):
        """Verify queries for healthcare, housing, pensions, business receive polite explanation and 0 schemes."""
        unsupported_queries = [
            "Tell me about healthcare schemes and hospital insurance",
            "What housing schemes are available in Delhi?",
            "Are there old age pension schemes for senior citizens?",
            "Show me business loans for startups",
            "General employment job guarantee schemes"
        ]
        for query in unsupported_queries:
            response = self.client.post('/api/chatbot/query/', {'query': query}, format='json')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data['referenced_schemes']), 0)
            self.assertEqual(response.data['search_intent']['status'], 'UNSUPPORTED_SECTOR')
            self.assertIn("currently supports schemes exclusively for three sectors", response.data['answer'])

    def test_ambiguous_queries_receive_clarifying_question(self):
        """Verify ambiguous or broad queries ask clarifying questions rather than guessing."""
        ambiguous_queries = [
            "Tell me schemes",
            "What schemes are available?",
            "Give me government schemes"
        ]
        for query in ambiguous_queries:
            response = self.client.post('/api/chatbot/query/', {'query': query}, format='json')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data['referenced_schemes']), 0)
            self.assertEqual(response.data['search_intent']['status'], 'AMBIGUOUS')
            self.assertIn("Please specify which sector", response.data['answer'])

    def test_follow_up_questions_preserve_state_and_sector_context(self):
        """Preserve state and sector during follow-up questions:
        User 1: 'Education schemes in Tamil Nadu'
        User 2: 'Only for engineering students' -> retains Tamil Nadu and STUDENT sector.
        User 3: 'What about farmer schemes in Rajasthan?' -> updates to Rajasthan and FARMER sector.
        """
        # Turn 1
        r1 = self.client.post('/api/chatbot/query/', {'query': 'Education schemes in Tamil Nadu'}, format='json')
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.data['context']['sector'], 'STUDENT')
        self.assertEqual(r1.data['context']['state'], 'Tamil Nadu')

        # Turn 2: Follow-up question narrowing down
        r2 = self.client.post('/api/chatbot/query/', {
            'query': 'Only for engineering students',
            'context': r1.data['context']
        }, format='json')
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.data['context']['sector'], 'STUDENT')
        self.assertEqual(r2.data['context']['state'], 'Tamil Nadu')
        self.assertEqual(r2.data['context']['beneficiary'], 'engineering')

        # Pragati Engineering Scholarship and Pudhumai Penn should be present
        r2_ids = [s['scheme_id'] for s in r2.data['referenced_schemes']]
        self.assertIn("central-pragati-engg", r2_ids)
        self.assertIn("tn-pudhumai-penn", r2_ids)
        # Other states must NOT leak in
        self.assertNotIn("mh-savitribai-edu", r2_ids)
        self.assertNotIn("rj-kisan-mitra", r2_ids)

        # Turn 3: User changes state and sector
        r3 = self.client.post('/api/chatbot/query/', {
            'query': 'What about farmer schemes in Rajasthan?',
            'context': r2.data['context']
        }, format='json')
        self.assertEqual(r3.status_code, 200)
        self.assertEqual(r3.data['context']['sector'], 'FARMER')
        self.assertEqual(r3.data['context']['state'], 'Rajasthan')
        self.assertIsNone(r3.data['context']['beneficiary'])

        r3_ids = [s['scheme_id'] for s in r3.data['referenced_schemes']]
        self.assertIn("rj-kisan-mitra", r3_ids)
        self.assertIn("central-pm-kisan", r3_ids)
        self.assertNotIn("tn-pudhumai-penn", r3_ids)

    def test_ai_response_validation_rejects_hallucinated_schemes(self):
        """Verify ChatbotService rejects hallucinated out-of-scope schemes."""
        service = ChatbotService()
        allowed_schemes = list(GovernmentScheme.objects.filter(scheme_id="central-pm-kisan"))

        # Text with an unapproved scheme
        bad_text = "I recommend Ayushman Bharat - PMJAY for medical expenses and PM-KISAN."
        is_valid, _ = service.validate_ai_response(bad_text, allowed_schemes)
        self.assertFalse(is_valid)

        # Safe grounded text
        good_text = "Here are the details for Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)."
        is_valid, _ = service.validate_ai_response(good_text, allowed_schemes)
        self.assertTrue(is_valid)
