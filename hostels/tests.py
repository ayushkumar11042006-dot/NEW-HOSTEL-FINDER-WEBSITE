from django.test import TestCase
from django.urls import reverse
from .models import Hostel, Review, ContactRequest, HostelSubmission
from django.contrib.auth.models import User

class HostelFinderTests(TestCase):
    def setUp(self):
        # Create test hostel
        self.hostel = Hostel.objects.create(
            name="Test Green Valley",
            location="Civil Lines, Prayagraj",
            college="MNNIT Allahabad",
            gender_type="Boys",
            price=6000.00,
            rating=4.5,
            description="Comfortable student accommodation.",
            is_recommended=True,
            available_rooms=10,
            wifi=True,
            mess=True
        )

    def test_home_page_status_code(self):
        response = self.client.get(reverse('hostels:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hostels/home.html')
        # Check that we pass distinct college lists
        self.assertIn('colleges', response.context)
        self.assertIn('MNNIT Allahabad', response.context['colleges'])

    def test_search_page_status_code_and_filters(self):
        # Unfiltered search
        response = self.client.get(reverse('hostels:search'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hostels/search.html')
        self.assertContains(response, "Test Green Valley")
        
        # Gender filter mismatch
        response = self.client.get(reverse('hostels:search') + '?gender=Girls')
        self.assertNotContains(response, "Test Green Valley")
        
        # Price filter match
        response = self.client.get(reverse('hostels:search') + '?max_price=7000')
        self.assertContains(response, "Test Green Valley")

    def test_hostel_detail_page(self):
        response = self.client.get(reverse('hostels:detail', args=[self.hostel.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hostels/detail.html')
        self.assertContains(response, "Test Green Valley")
        self.assertContains(response, "MNNIT Allahabad")

    def test_submit_review(self):
        review_url = reverse('hostels:submit_review', args=[self.hostel.id])
        data = {
            'rating': 5,
            'author_name': 'Tester John',
            'comment': 'Really amazing service and hygiene!'
        }
        response = self.client.post(review_url, data)
        self.assertRedirects(response, reverse('hostels:detail', args=[self.hostel.id]))
        
        # Verify review created in DB
        self.assertEqual(Review.objects.count(), 1)
        rev = Review.objects.first()
        self.assertEqual(rev.author_name, 'Tester John')
        self.assertEqual(rev.rating, 5)
        
        # Verify hostel average rating updated
        self.hostel.refresh_from_db()
        self.assertEqual(self.hostel.rating, 5.0)

    def test_contact_hostel_lead_form(self):
        contact_url = reverse('hostels:contact_hostel', args=[self.hostel.id])
        data = {
            'name': 'Inquirer student',
            'email': 'student@mail.com',
            'phone': '9876543210',
            'message': 'Is AC double sharing room available?'
        }
        response = self.client.post(contact_url, data)
        self.assertRedirects(response, reverse('hostels:detail', args=[self.hostel.id]))
        
        # Verify ContactRequest created in DB
        self.assertEqual(ContactRequest.objects.count(), 1)
        lead = ContactRequest.objects.first()
        self.assertEqual(lead.name, 'Inquirer student')
        self.assertEqual(lead.phone, '9876543210')

    def test_list_hostel_owner_submission(self):
        # Create user and log them in since view is protected
        user = User.objects.create_user(username='submitting_owner', password='password123')
        self.client.login(username='submitting_owner', password='password123')

        list_url = reverse('hostels:list_hostel')
        data = {
            'name': 'Sunset Girls PG',
            'location': 'Mumfordganj, Prayagraj',
            'college': 'Allahabad University',
            'gender_type': 'Girls',
            'price': 5200,
            'contact_phone': '9988776655',
            'description': 'Beautiful PG for girls with meals included.',
            'wifi': 'on',
            'mess': 'on'
        }
        response = self.client.post(list_url, data)
        self.assertRedirects(response, reverse('hostels:home'))
        
        # Verify HostelSubmission created in DB
        self.assertEqual(HostelSubmission.objects.count(), 1)
        sub = HostelSubmission.objects.first()
        self.assertEqual(sub.name, 'Sunset Girls PG')
        self.assertFalse(sub.is_approved)
        self.assertTrue(sub.wifi)
        self.assertTrue(sub.mess)

        # Verify active Hostel listing is NOT created directly without approval
        self.assertFalse(Hostel.objects.filter(name='Sunset Girls PG').exists())

    def test_admin_approval_action(self):
        # Create a pending submission in the DB
        submission = HostelSubmission.objects.create(
            name="Pending Hostel",
            location="Civil Lines, Prayagraj",
            college="Allahabad University",
            gender_type="Girls",
            price=6000.00,
            contact_phone="9988776655",
            description="Pending approval description.",
            wifi=True,
            is_approved=False
        )
        
        # Verify no active hostel exists yet
        self.assertFalse(Hostel.objects.filter(name="Pending Hostel").exists())
        
        # Simulate triggering the admin action
        from django.contrib.admin.sites import AdminSite
        from hostels.admin import HostelSubmissionAdmin
        from django.test import RequestFactory
        from django.contrib.messages.storage.fallback import FallbackStorage
        
        admin_site = AdminSite()
        model_admin = HostelSubmissionAdmin(HostelSubmission, admin_site)
        
        # Build mock request with message storage setup
        factory = RequestFactory()
        request = factory.post('/admin/hostels/hostelsubmission/')
        setattr(request, 'session', {})
        messages = FallbackStorage(request)
        setattr(request, '_messages', messages)
        
        queryset = HostelSubmission.objects.filter(id=submission.id)
        # Call the approve_submissions action with mock request
        model_admin.approve_submissions(request, queryset)
        
        # Check that submission is marked approved and the active Hostel is created
        submission.refresh_from_db()
        self.assertTrue(submission.is_approved)
        
        self.assertTrue(Hostel.objects.filter(name="Pending Hostel").exists())
        hostel = Hostel.objects.get(name="Pending Hostel")
        self.assertEqual(hostel.location, "Civil Lines, Prayagraj")
        self.assertEqual(hostel.college, "Allahabad University")
        self.assertTrue(hostel.wifi)

    def test_manual_save_approval(self):
        # Create a pending submission in the DB
        submission = HostelSubmission.objects.create(
            name="Manual Approved Hostel",
            location="Civil Lines, Prayagraj",
            college="Allahabad University",
            gender_type="Girls",
            price=6000.00,
            contact_phone="9988776655",
            description="Manual description.",
            wifi=True,
            is_approved=False
        )
        
        # Verify no active hostel exists yet
        self.assertFalse(Hostel.objects.filter(name="Manual Approved Hostel").exists())
        
        # Toggle is_approved manually and call .save()
        submission.is_approved = True
        submission.save()
        
        # Assert active Hostel is created
        self.assertTrue(Hostel.objects.filter(name="Manual Approved Hostel").exists())
        hostel = Hostel.objects.get(name="Manual Approved Hostel")
        self.assertEqual(hostel.location, "Civil Lines, Prayagraj")
        self.assertTrue(hostel.wifi)

    def test_multiple_college_matching(self):
        # Create a hostel near two colleges separated by '/'
        multi_hostel = Hostel.objects.create(
            name="Multi College Hostel",
            location="Georgetown, Prayagraj",
            college="MNNIT Allahabad / Allahabad University",
            gender_type="Boys",
            price=7000.00,
            rating=4.0,
            description="Near both campuses.",
            available_rooms=3,
        )

        # 1. Verify that both colleges appear split and clean in the autocomplete context of the home page
        response = self.client.get(reverse('hostels:home'))
        self.assertIn('Allahabad University', response.context['colleges'])
        self.assertIn('MNNIT Allahabad', response.context['colleges'])
        # Also verify that the raw combined string does NOT appear as a single option
        self.assertNotIn('MNNIT Allahabad / Allahabad University', response.context['colleges'])

        # 2. Verify that filtering by "Allahabad University" matches the hostel
        response = self.client.get(reverse('hostels:search') + '?college=Allahabad University')
        self.assertContains(response, "Multi College Hostel")

        # 3. Verify that filtering by "MNNIT Allahabad" also matches the hostel
        response = self.client.get(reverse('hostels:search') + '?college=MNNIT Allahabad')
        self.assertContains(response, "Multi College Hostel")

        # 4. Verify that filtering by a non-matching college does NOT match it
        response = self.client.get(reverse('hostels:search') + '?college=SHUATS')
        self.assertNotContains(response, "Multi College Hostel")

    def test_login_required_protection_on_listing(self):
        # Access listing page as guest
        response = self.client.get(reverse('hostels:list_hostel'))
        # Should redirect to login page
        login_url = reverse('hostels:login')
        self.assertRedirects(response, f"{login_url}?next={reverse('hostels:list_hostel')}")

    def test_login_workflow(self):
        # Create a user
        User.objects.create_user(username='testowner', email='owner@mail.com', password='password123')
        
        # Submit login form
        login_url = reverse('hostels:login')
        data = {
            'action': 'login',
            'username': 'testowner',
            'password': 'password123'
        }
        response = self.client.post(login_url, data)
        self.assertRedirects(response, reverse('hostels:home'))
        
        # Verify user is logged in
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_signup_workflow(self):
        # Submit signup form
        signup_url = reverse('hostels:login')
        data = {
            'action': 'signup',
            'username': 'newowner',
            'email': 'newowner@mail.com',
            'password': 'password123',
            'confirm_password': 'password123'
        }
        response = self.client.post(signup_url, data)
        # Should redirect to list_hostel page
        self.assertRedirects(response, reverse('hostels:list_hostel'))
        
        # Verify user is logged in and user object exists
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertTrue(User.objects.filter(username='newowner').exists())

    def test_dashboard_isolation(self):
        # Create two owners
        owner1 = User.objects.create_user(username='owner1', password='password123')
        owner2 = User.objects.create_user(username='owner2', password='password123')
        
        # Submissions
        sub1 = HostelSubmission.objects.create(
            name="Owner1 Hostel", location="Civils", college="AU", gender_type="Girls", price=5000, contact_phone="1", owner=owner1
        )
        sub2 = HostelSubmission.objects.create(
            name="Owner2 Hostel", location="Civils", college="AU", gender_type="Girls", price=5000, contact_phone="1", owner=owner2
        )
        
        # Log in as owner1
        self.client.login(username='owner1', password='password123')
        response = self.client.get(reverse('hostels:my_listings'))
        
        # Verify sub1 is present, sub2 is absent
        self.assertContains(response, "Owner1 Hostel")
        self.assertNotContains(response, "Owner2 Hostel")

    def test_edit_listing_isolation(self):
        # Create two owners
        owner1 = User.objects.create_user(username='owner1', password='password123')
        owner2 = User.objects.create_user(username='owner2', password='password123')
        
        # Submission for owner2
        sub2 = HostelSubmission.objects.create(
            name="Owner2 Hostel", location="Civils", college="AU", gender_type="Girls", price=5000, contact_phone="1", owner=owner2
        )
        
        # Log in as owner1 and try to edit owner2's listing
        self.client.login(username='owner1', password='password123')
        response = self.client.get(reverse('hostels:edit_listing', args=[sub2.id]))
        self.assertEqual(response.status_code, 404)

    def test_edit_updates_live_hostel(self):
        # Create owner1
        owner1 = User.objects.create_user(username='owner1', password='password123')
        
        # Create approved submission for owner1
        submission = HostelSubmission.objects.create(
            name="Pre-approved Hostel", location="Civils", college="AU", gender_type="Girls", price=5000, contact_phone="1", owner=owner1, is_approved=True
        )
        submission.save() # Triggers save override -> creates active Hostel
        
        self.assertTrue(Hostel.objects.filter(name="Pre-approved Hostel").exists())
        live_hostel = Hostel.objects.get(name="Pre-approved Hostel")
        self.assertEqual(submission.hostel, live_hostel)
        
        # Log in as owner1 and post an edit
        self.client.login(username='owner1', password='password123')
        edit_url = reverse('hostels:edit_listing', args=[submission.id])
        edit_data = {
            'name': 'Updated Hostel Name',
            'location': 'New Location',
            'college': 'AU',
            'gender_type': 'Girls',
            'price': '6000',
            'contact_phone': '1',
            'description': 'Updated description here.',
            'wifi': 'on'
        }
        response = self.client.post(edit_url, edit_data)
        self.assertRedirects(response, reverse('hostels:my_listings'))
        
        # Refresh from database and verify the changes propagated to BOTH submission and live Hostel
        submission.refresh_from_db()
        self.assertEqual(submission.name, 'Updated Hostel Name')
        
        live_hostel.refresh_from_db()
        self.assertEqual(live_hostel.name, 'Updated Hostel Name')
        self.assertEqual(live_hostel.location, 'New Location')
        self.assertTrue(live_hostel.wifi)



