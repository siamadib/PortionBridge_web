"""Seed demo data: users, volunteer profiles, donations, notifications, teams."""
import json
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core import constants as C
from core.models import (
    ChatMessages, DonationRequests, DonationStatusHistory,
    Notifications, Ratings, SavedAddresses, TeamMembers, Teams,
    User, VolunteerProfiles,
)

DONOR_NAMES = [
    ('Rahim Uddin', 'rahim@example.com'), ('Fatema Khan', 'fatema@example.com'),
    ('Arif Hossain', 'arif@example.com'), ('Nusrat Jahan', 'nusrat@example.com'),
    ('Tanvir Ahmed', 'tanvir@example.com'), ('Sharmin Akter', 'sharmin@example.com'),
    ('Imran Sheikh', 'imran@example.com'), ('Priya Das', 'priya@example.com'),
    ('Kamal Uddin', 'kamal@example.com'), ('Ayesha Rahman', 'ayesha@example.com'),
]
VOL_NAMES = [
    ('Karim Mia', 'karim.v@example.com'), ('Rina Begum', 'rina.v@example.com'),
    ('Sajid Hasan', 'sajid.v@example.com'), ('Mimi Akter', 'mimi.v@example.com'),
    ('Farhan Islam', 'farhan.v@example.com'), ('Lamia Khatun', 'lamia.v@example.com'),
    ('Rafiq Alam', 'rafiq.v@example.com'), ('Sumaiya Islam', 'sumaiya.v@example.com'),
]
PASSWORD = 'Demo1234'

FOOD_TITLES = [
    'Homemade chicken biryani', 'Fresh vegetable curry', 'Beef khichuri',
    'Homemade desserts (mishti)', 'Packaged biscuits & chips',
    'Cooked rice & dal', 'Fruit basket', 'Homemade sandwiches',
]
CLOTHES_TITLES = [
    'Winter jackets ×8', 'Children school uniforms', 'Men\'s shirts bundle',
    'Baby clothes bundle', 'Blankets & bedsheets', 'School bags ×5',
    'Sports shoes (new)', 'Traditional panjabi set',
]
AREAS = [
    ('Dhanmondi', 'Dhaka'), ('Mirpur', 'Dhaka'), ('Uttara', 'Dhaka'),
    ('Savar', 'Dhaka'), ('Wari', 'Dhaka'), ('Banani', 'Dhaka'),
    ('Mohammadpur', 'Dhaka'), ('Gulshan', 'Dhaka'),
]
STATUSES = ['pending', 'pending', 'pending', 'accepted', 'scheduled',
            'on_the_way', 'picked_up', 'completed', 'completed', 'completed',
            'completed', 'cancelled']


STATUS_PATH = {
    'pending': [],
    'accepted': ['accepted'],
    'scheduled': ['accepted', 'scheduled'],
    'on_the_way': ['accepted', 'scheduled', 'on_the_way'],
    'picked_up': ['accepted', 'scheduled', 'on_the_way', 'picked_up'],
    'completed': ['accepted', 'scheduled', 'on_the_way', 'picked_up', 'completed'],
    'cancelled': ['cancelled'],
}


def _dt(days_ago, hour=12, minute=0):
    d = (timezone.now() - timedelta(days=days_ago)).replace(
        hour=hour, minute=minute, second=0, microsecond=0)
    return d


class Command(BaseCommand):
    help = 'Seed demo data for PortionBridge'

    def handle(self, *args, **opts):
        random.seed(42)
        donors = self._users(DONOR_NAMES, 'donor')
        vols = self._users(VOL_NAMES, 'volunteer')
        self._profiles(vols)
        self._addresses(donors + vols)
        self._teams(vols)
        donations = self._donations(donors, vols)
        self._notifications(donors, vols, donations)
        self._ratings(donations)
        self._chat(donations)
        self._leaderboard_flags(donors + vols)
        self.stdout.write(self.style.SUCCESS(
            f'Seeded: {len(donors)} donors, {len(vols)} volunteers, '
            f'{len(donations)} donations'))

    def _users(self, names, role):
        out = []
        for i, (name, email) in enumerate(names):
            u, created = User.objects.get_or_create(
                email=email,
                defaults={'name': name, 'role': role, 'email_verified': True})
            if created:
                u.set_password(PASSWORD)
                u.email_verified = True
                u.phone = f'017{i+10000000:08d}'[:20]
                u.save()
            out.append(u)
        return out

    def _profiles(self, vols):
        for i, v in enumerate(vols):
            VolunteerProfiles.objects.update_or_create(
                user=v,
                defaults={
                    'bio': f'Volunteer since 2024. Covering {AREAS[i % len(AREAS)][0]} area.',
                    'skills': json.dumps(['pickup', 'delivery', 'first-aid'] if i % 3 else ['pickup', 'delivery']),
                    'availability': json.dumps(['morning', 'afternoon', 'evening']),
                    'service_areas': json.dumps([AREAS[i % len(AREAS)][0], AREAS[(i+3) % len(AREAS)][0]]),
                    'vehicle_type': 'motorcycle' if i % 2 else 'bicycle',
                    'total_pickups': random.randint(5, 120),
                    'rating': round(random.uniform(3.8, 5.0), 2),
                    'is_online': 1 if i % 3 else 0,
                    'base_address': AREAS[i % len(AREAS)][0],
                    'coverage_radius': 8,
                })

    def _addresses(self, users):
        for u in users:
            for j, (area, dist) in enumerate(AREAS[:2]):
                SavedAddresses.objects.get_or_create(
                    user=u, label='home' if j == 0 else 'office',
                    defaults={
                        'full_address': f'House {random.randint(1,90)}, Road {random.randint(1,30)}, {area}',
                        'division': 'Dhaka', 'district': dist, 'area': area,
                        'contact_person_name': u.name,
                        'contact_phone': u.phone or '01700000000',
                        'is_default': 1 if j == 0 else 0,
                    })

    def _teams(self, vols):
        leads = vols[:4]
        for i, lead in enumerate(leads):
            team, _ = Teams.objects.get_or_create(
                leader=lead,
                defaults={
                    'name': f'{AREAS[i % len(AREAS)][0]} Relief Team',
                    'description': f'Volunteer team covering {AREAS[i % len(AREAS)][0]} and nearby zones.',
                    'base_address': AREAS[i % len(AREAS)][0],
                    'coverage_radius': 10,
                })
            for m in vols[i::4][:3]:
                if m.id != lead.id:
                    TeamMembers.objects.get_or_create(
                        team=team, user=m,
                        defaults={'role': 'leader' if m.id == lead.id else 'member',
                                  'joined_at': _dt(60)})

    def _donations(self, donors, vols):
        out = []
        n = 0
        for days_ago in [0, 0, 1, 1, 2, 3, 5, 8, 12, 15, 20, 25, 30, 40, 55, 70, 90]:
            for _ in range(3):
                donor = random.choice(donors)
                vol = random.choice(vols)
                area, dist = random.choice(AREAS)
                is_food = random.random() < 0.55
                status = random.choice(STATUSES)
                category = 'food' if is_food else 'clothes'
                title = random.choice(FOOD_TITLES if is_food else CLOTHES_TITLES)
                pickup = _dt(max(days_ago - 1, 0), random.choice([9, 12, 15, 18]))
                d = DonationRequests.objects.create(
                    title=title,
                    donor=donor,
                    assignment_mode=C.ASSIGNMENT_MODE['INDIVIDUAL'],
                    category=category,
                    food_type='cooked' if is_food else None,
                    food_name=title if is_food else None,
                    quantity=random.randint(2, 20),
                    quantity_unit=random.choice(['plate', 'box', 'piece', 'kg']),
                    number_of_servings=random.randint(4, 40) if is_food else None,
                    description='Fresh and safe to consume. Please handle with care.' if is_food else 'Gently used, cleaned items.',
                    is_vegetarian='vegetarian' if is_food and random.random() < 0.4 else 'non_vegetarian',
                    is_halal='yes' if is_food else None,
                    refrigeration_required='yes' if is_food and random.random() < 0.5 else 'no',
                    clothing_category=random.choice(['jacket','shirt','pants','saree','shoes','blanket']) if not is_food else None,
                    gender='unisex' if not is_food else None,
                    age_group='adult' if not is_food else None,
                    item_condition='good' if not is_food else None,
                    size=random.choice(['m','l','xl','free_size']) if not is_food else None,
                    season='winter' if not is_food else None,
                    pickup_location=f'House {random.randint(1,90)}, {area}, Dhaka',
                    pickup_address_details=json.dumps({
                        'fullAddress': f'House {random.randint(1,90)}, Road {random.randint(1,30)}, {area}',
                        'area': area, 'district': 'Dhaka', 'division': 'Dhaka',
                        'landmark': f'Near {area} bazaar',
                        'contactPersonName': donor.name,
                        'contactPhone': donor.phone or '01700000000',
                    }),
                    contact_phone=donor.phone or '01700000000',
                    pickup_time=pickup,
                    pickup_date=pickup.date(),
                    pickup_time_slot=random.choice(['morning', 'afternoon', 'evening']),
                    status=status,
                    is_deleted=0,
                    volunteer=vol if status != 'pending' else None,
                    accepted_at=_dt(days_ago) if status != 'pending' else None,
                    scheduled_at=_dt(days_ago) if status in ('scheduled', 'on_the_way', 'picked_up', 'completed') else None,
                    completed_at=_dt(max(days_ago - 1, 0)) if status == 'completed' else None,
                )
                DonationStatusHistory.objects.create(
                    donation_request=d, changed_by=donor,
                    old_status=None, new_status='pending', changed_at=d.created_at)
                path = STATUS_PATH.get(status, [])
                cur = 'pending'
                for st in path:
                    DonationStatusHistory.objects.create(
                        donation_request=d, changed_by=vol,
                        old_status=cur, new_status=st,
                        changed_at=d.created_at + timedelta(hours=n))
                    cur = st
                n += 1
                out.append(d)
        return out

    def _notifications(self, donors, vols, donations):
        titles = [
            ('Your donation was accepted', 'A volunteer accepted your donation pickup.'),
            ('Volunteer is on the way', 'Your pickup is in progress.'),
            ('Donation completed', 'Your donation was delivered successfully.'),
            ('New donation nearby', 'A pending donation is available in your zone.'),
            ('Team update', 'Your team has a new assignment.'),
        ]
        for d in donations[:20]:
            for u in {d.donor_id, d.volunteer_id} - {None}:
                t, m = random.choice(titles)
                Notifications.objects.create(
                    user_id=u, type=random.choice(list(C.NOTIFICATION_TYPES.values())),
                    title=t, message=m, related_id=d.id, is_read=random.randint(0, 1))
        for u in donors + vols:
            t, m = random.choice(titles)
            Notifications.objects.create(
                user=u, type='donation_created', title=t, message=m,
                is_read=0)

    def _ratings(self, donations):
        for d in donations:
            if d.status == 'completed' and d.volunteer_id and random.random() < 0.6:
                try:
                    Ratings.objects.create(
                        donation_request=d, rated_by=d.donor,
                        rated_user=d.volunteer, stars=random.randint(4, 5),
                        comment=random.choice([
                            'Fast and careful pickup!', 'Very professional volunteer.',
                            'Great experience, thank you!', 'Prompt delivery, highly recommended.',
                        ]))
                except Exception:
                    pass

    def _chat(self, donations):
        samples = [
            'Hi! I\'ll be there at the scheduled time.',
            'Thanks! The items look great.',
            'Can we reschedule pickup to tomorrow morning?',
            'Pickup done — photos attached on delivery.',
            'See you soon!',
        ]
        for d in donations[:10]:
            if d.volunteer_id and d.status in ('accepted', 'scheduled', 'on_the_way', 'picked_up', 'completed'):
                for i in range(random.randint(1, 3)):
                    sender = d.donor if i % 2 == 0 else d.volunteer
                    ChatMessages.objects.create(
                        donation_request=d, sender=sender,
                        message=random.choice(samples), is_read=1)

    def _leaderboard_flags(self, users):
        for u in users:
            u.show_on_leaderboard = True
            u.save(update_fields=['show_on_leaderboard'])


