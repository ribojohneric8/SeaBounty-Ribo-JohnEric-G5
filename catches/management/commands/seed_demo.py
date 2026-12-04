"""Create the test account for each role and sample stalls/catch updates.

Safe to run many times: existing accounts and stalls are left as they are.
Usage:  python manage.py seed_demo
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from catches.models import CatchUpdate
from stalls.models import SeafoodCategory, Stall

# Test accounts (test passwords only - listed in README.md)
ACCOUNTS = [
    ("admin@seabounty.demo", "Admin#Demo2026", "Ana Admin", User.Role.ADMIN),
    ("vendor@seabounty.demo", "Vendor#Demo2026", "Vicente Vendor", User.Role.VENDOR),
    ("buyer@seabounty.demo", "Buyer#Demo2026", "Bea Buyer", User.Role.BUYER),
    ("lorna@seabounty.demo", "Vendor#Demo2026", "Lorna Dela Cruz", User.Role.VENDOR),
    ("ramon@seabounty.demo", "Vendor#Demo2026", "Ramon Villacarlos", User.Role.VENDOR),
]

# (owner email, stall name, location, hours, [(category, price per kg, notes)])
STALLS = [
    ("vendor@seabounty.demo", "Vicente's Fresh Catch", "Santa Fe Port, beside the ferry terminal", "5:00 AM - 11:00 AM",
     [("Crab", "480.00", "Live blue crabs, about 6 kg left"), ("Squid", "320.00", "Caught last night"),
      ("Shrimp", "550.00", "Medium size")]),
    ("vendor@seabounty.demo", "Kota Beach Seafood", "Kota Beach road, Santa Fe", "6:00 AM - 2:00 PM",
     [("Tuna", "360.00", "Yellowfin, whole or sliced"), ("Grouper", "620.00", "Lapu-lapu, limited")]),
    ("lorna@seabounty.demo", "Lorna's Isda Stall", "Bantayan Public Market, stall 12", "4:30 AM - 12:00 NN",
     [("Milkfish", "220.00", "Bangus, cleaned on request"), ("Mackerel", "180.00", "Galunggong"),
      ("Seaweed", "90.00", "Fresh guso")]),
    ("lorna@seabounty.demo", "Bantayan Plaza Seafoods", "Near Bantayan town plaza", "7:00 AM - 5:00 PM",
     [("Scallops", "260.00", "Bantayan scallops, per kg"), ("Octopus", "300.00", "")]),
    ("ramon@seabounty.demo", "Madridejos Pier Fish", "Madridejos Fish Port", "4:00 AM - 10:00 AM",
     [("Tuna", "340.00", "Skipjack"), ("Lobster", "1800.00", "Spiny lobster, 3 pieces left"),
      ("Squid", "300.00", "")]),
    ("ramon@seabounty.demo", "Sugar Beach Grill & Catch", "Sugar Beach, Santa Fe", "9:00 AM - 8:00 PM",
     [("Shrimp", "520.00", "Grill-ready"), ("Tilapia", "160.00", "")]),
]


class Command(BaseCommand):
    help = "Create one test account per role and sample stalls and catch updates."

    @transaction.atomic
    def handle(self, *args, **options):
        users = {}
        for email, password, name, role in ACCOUNTS:
            user, created = User.objects.get_or_create(email=email, defaults={"full_name": name, "role": role})
            if created:
                user.set_password(password)
                user.save()
            users[email] = user
            self.stdout.write(f"{'Created' if created else 'Exists '}  {role:<6} {email}")

        categories = {c.name: c for c in SeafoodCategory.objects.all()}
        for owner_email, name, location, hours, catches in STALLS:
            owner = users[owner_email]
            stall, created = Stall.objects.get_or_create(
                stall_name=name,
                defaults={"owner": owner, "location": location, "operating_hours": hours, "is_active": True},
            )
            if created or not stall.updates.exists():
                for category_name, price, notes in catches:
                    category = categories.get(category_name)
                    if category is None:
                        continue
                    CatchUpdate.objects.create(
                        stall=stall, category=category, posted_by=stall.owner,
                        price_per_kg=Decimal(price), notes=notes,
                    )
            self.stdout.write(f"{'Created' if created else 'Exists '}  stall  {name}")

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
