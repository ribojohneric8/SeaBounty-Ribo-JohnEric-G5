from django.core.management import call_command
from django.test import TestCase

from accounts.models import User
from catches.models import CatchUpdate
from stalls.models import Stall


class SeedDemoTests(TestCase):
    def test_seed_creates_accounts_and_data_and_is_repeatable(self):
        call_command("seed_demo")
        call_command("seed_demo")
        for email, role in [("admin@seabounty.demo", "ADMIN"), ("vendor@seabounty.demo", "VENDOR"),
                            ("buyer@seabounty.demo", "BUYER")]:
            self.assertTrue(User.objects.get(email=email).role == role)
        self.assertEqual(Stall.objects.count(), 6)
        self.assertEqual(CatchUpdate.objects.count(), 15)
        admin = User.objects.get(email="admin@seabounty.demo")
        self.assertFalse(admin.is_staff)  # demo admin can't open the Django admin site

    def test_demo_accounts_can_log_in(self):
        call_command("seed_demo")
        for email, pw in [("admin@seabounty.demo", "Admin#Demo2026"), ("vendor@seabounty.demo", "Vendor#Demo2026"),
                          ("buyer@seabounty.demo", "Buyer#Demo2026")]:
            self.assertTrue(self.client.login(username=email, password=pw), email)
