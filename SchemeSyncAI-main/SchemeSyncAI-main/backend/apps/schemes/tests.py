from django.test import TestCase
from rest_framework.test import APIClient
from apps.schemes.models import GovernmentScheme
from apps.schemes.state_utils import normalize_state, extract_state_from_query

class SchemeBackendRestrictionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # 1. Allowed: Education / Students
        GovernmentScheme.objects.create(
            scheme_id="test-tn-edu",
            scheme_name="Tamil Nadu Higher Education Aid",
            category="EDUCATION",
            scheme_type="STATE",
            applicable_state="Tamil Nadu",
            short_description="Higher education stipend for students in Tamil Nadu.",
            benefits="₹1,000 / month",
            application_link="https://tn.gov.in/edu",
            official_website="https://tn.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-central-edu",
            scheme_name="National Merit Scholarship Scheme",
            category="EDUCATION",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Central scholarship for college students across all states.",
            benefits="₹20,000 / year",
            application_link="https://scholarships.gov.in/",
            official_website="https://scholarships.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-mh-edu",
            scheme_name="Maharashtra Student Scholarship",
            category="EDUCATION",
            scheme_type="STATE",
            applicable_state="Maharashtra",
            short_description="State scholarship for Maharashtra students.",
            benefits="₹5,000 / year",
            application_link="https://mahadbt.maharashtra.gov.in/",
            official_website="https://maharashtra.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

        # 2. Allowed: Farmers
        GovernmentScheme.objects.create(
            scheme_id="test-rj-farmer",
            scheme_name="Rajasthan Kisan Mitra Subsidy",
            category="FARMER",
            scheme_type="STATE",
            applicable_state="Rajasthan",
            short_description="Farm electricity tariff subsidy in Rajasthan.",
            benefits="₹1,000 / month",
            application_link="https://energy.rajasthan.gov.in/",
            official_website="https://rajasthan.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-central-farmer",
            scheme_name="PM Kisan Samman Central Scheme",
            category="FARMER",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Central farmer direct income assistance across all states.",
            benefits="₹6,000 / year",
            application_link="https://pmkisan.gov.in/",
            official_website="https://pmkisan.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-mh-farmer",
            scheme_name="Maharashtra Shetkari Yojana",
            category="FARMER",
            scheme_type="STATE",
            applicable_state="Maharashtra",
            short_description="State farmer aid in Maharashtra.",
            benefits="₹6,000 / year",
            application_link="https://krishi.maharashtra.gov.in/",
            official_website="https://maharashtra.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

        # 3. Allowed: Women Welfare
        GovernmentScheme.objects.create(
            scheme_id="test-wb-women",
            scheme_name="West Bengal Women Basic Grant",
            category="WOMEN_CHILD",
            scheme_type="STATE",
            applicable_state="West Bengal",
            short_description="Monthly basic income for women heads in West Bengal.",
            benefits="₹1,000 / month",
            application_link="https://wb.gov.in/women",
            official_website="https://wb.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-central-women",
            scheme_name="National Maternity Support Central Scheme",
            category="WOMEN_CHILD",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Central maternity grant across all states.",
            benefits="₹5,000 one-time",
            application_link="https://wcd.nic.in/",
            official_website="https://wcd.nic.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-mh-women",
            scheme_name="Maharashtra Ladki Bahin Grant",
            category="WOMEN_CHILD",
            scheme_type="STATE",
            applicable_state="Maharashtra",
            short_description="Monthly assistance for women in Maharashtra.",
            benefits="₹1,500 / month",
            application_link="https://mahadbt.maharashtra.gov.in/",
            official_website="https://maharashtra.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

        # 4. Strictly Disallowed Sectors (Controls in DB)
        GovernmentScheme.objects.create(
            scheme_id="test-healthcare",
            scheme_name="General Public Hospital Insurance",
            category="HEALTHCARE",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="General public hospitalization insurance.",
            benefits="₹5 Lakh",
            application_link="https://pmjay.gov.in/",
            official_website="https://pmjay.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-employment",
            scheme_name="Prime Minister General Employment Scheme",
            category="EMPLOYMENT",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Credit subsidy for micro enterprises.",
            benefits="₹25 Lakh loan",
            application_link="https://msme.gov.in/",
            official_website="https://msme.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )
        GovernmentScheme.objects.create(
            scheme_id="test-housing",
            scheme_name="General Public Housing Subsidy",
            category="HOUSING",
            scheme_type="CENTRAL",
            applicable_state="All India",
            short_description="Urban housing subsidy for citizens.",
            benefits="₹2.5 Lakh subsidy",
            application_link="https://pmay.gov.in/",
            official_website="https://pmay.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

        # 5. Unverified / unknown state scheme
        GovernmentScheme.objects.create(
            scheme_id="test-unverified-state",
            scheme_name="Unverified Regional Student Grant",
            category="EDUCATION",
            scheme_type="STATE",
            applicable_state="Unknown Region",
            short_description="Unverified regional aid.",
            benefits="₹1,000",
            application_link="https://example.gov.in/",
            official_website="https://example.gov.in/",
            scheme_status="ACTIVE",
            is_demo_data=True
        )

    def setUp(self):
        self.client = APIClient()

    def test_only_three_allowed_sectors_appear_in_scheme_list(self):
        """Verify GET /api/schemes/ never returns healthcare, employment, housing, or other outside sectors."""
        response = self.client.get('/api/schemes/')
        self.assertEqual(response.status_code, 200)
        returned_ids = [s['scheme_id'] for s in response.data['results']]

        # Assert no disallowed sector scheme is present
        self.assertNotIn("test-healthcare", returned_ids)
        self.assertNotIn("test-employment", returned_ids)
        self.assertNotIn("test-housing", returned_ids)

        # Assert every returned scheme belongs to the 3 allowed categories
        for item in response.data['results']:
            self.assertIn(item['category'], ['EDUCATION', 'FARMER', 'WOMEN_CHILD'])
            self.assertIn(item['sector'], ['STUDENT', 'FARMER', 'WOMEN'])

    def test_unsupported_category_parameter_returns_empty(self):
        """Verify requesting an unsupported category returns 0 results."""
        for unsupported in ['HEALTHCARE', 'EMPLOYMENT', 'HOUSING', 'SENIOR_CITIZEN', 'OTHER']:
            response = self.client.get(f'/api/schemes/?category={unsupported}')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['count'], 0)
            self.assertEqual(len(response.data['results']), 0)

    def test_strict_state_filtering_in_scheme_list(self):
        """Verify state filter returns only schemes for that state and verified Central schemes; excludes other states."""
        # Tamil Nadu
        response_tn = self.client.get('/api/schemes/?state=Tamil Nadu')
        self.assertEqual(response_tn.status_code, 200)
        tn_ids = [s['scheme_id'] for s in response_tn.data['results']]

        self.assertIn("test-tn-edu", tn_ids)
        self.assertIn("test-central-edu", tn_ids)
        self.assertIn("test-central-farmer", tn_ids)
        self.assertIn("test-central-women", tn_ids)

        # Exclude other states
        self.assertNotIn("test-mh-edu", tn_ids)
        self.assertNotIn("test-mh-farmer", tn_ids)
        self.assertNotIn("test-mh-women", tn_ids)
        self.assertNotIn("test-rj-farmer", tn_ids)
        self.assertNotIn("test-wb-women", tn_ids)
        self.assertNotIn("test-unverified-state", tn_ids)

    def test_state_normalization_in_filter(self):
        """Verify aliases like 'TN', 'tamilnadu', 'raj' correctly filter state."""
        r1 = self.client.get('/api/schemes/?state=TN')
        r2 = self.client.get('/api/schemes/?state=tamilnadu')
        ids1 = [s['scheme_id'] for s in r1.data['results']]
        ids2 = [s['scheme_id'] for s in r2.data['results']]
        self.assertIn("test-tn-edu", ids1)
        self.assertIn("test-tn-edu", ids2)
        self.assertNotIn("test-mh-edu", ids1)

    def test_state_utils_normalization(self):
        """Verify state normalization utility handles common Indian state aliases."""
        self.assertEqual(normalize_state("TN"), "Tamil Nadu")
        self.assertEqual(normalize_state("tamilnadu"), "Tamil Nadu")
        self.assertEqual(normalize_state("raj"), "Rajasthan")
        self.assertEqual(normalize_state("rj"), "Rajasthan")
        self.assertEqual(normalize_state("west bengal"), "West Bengal")
        self.assertEqual(normalize_state("wb"), "West Bengal")
        self.assertEqual(normalize_state("mh"), "Maharashtra")
        self.assertEqual(normalize_state("maharastra"), "Maharashtra")

    def test_extract_state_from_query(self):
        """Verify state extraction from natural language chatbot queries."""
        self.assertEqual(extract_state_from_query("Education schemes in Tamil Nadu"), "Tamil Nadu")
        self.assertEqual(extract_state_from_query("Farmer schemes in Rajasthan"), "Rajasthan")
        self.assertEqual(extract_state_from_query("Women welfare in West Bengal"), "West Bengal")
        self.assertEqual(extract_state_from_query("scholarships in TN"), "Tamil Nadu")
        self.assertIsNone(extract_state_from_query("schemes for farmers without state"))
