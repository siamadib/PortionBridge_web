"""Public (unauthenticated) data — ported from public.controller.js / leaderboard.model."""
from django.db import connection
from django.db.models import Count, Q

from ..models import (
    AuditLogs, DonationRequests, Ratings, Teams, TeamMembers, User,
    VolunteerProfiles,
)


def get_public_stats():
    meals = DonationRequests.objects.filter(
        category='food', status='completed', is_deleted=0).count()
    clothes = DonationRequests.objects.filter(
        category='clothes', status='completed', is_deleted=0).count()
    volunteers = User.objects.filter(
        role='volunteer', email_verified=1, is_deleted=0).count()
    zones = Teams.objects.count()
    return {
        'mealsDelivered': meals,
        'clothesDonated': clothes,
        'verifiedVolunteers': volunteers,
        'activeZones': zones,
    }


def get_file_url(path):
    if not path:
        return None
    if path.startswith(('http://', 'https://', '//', 'data:')):
        return path
    cleaned = path.lstrip('/')
    for prefix in ('media/uploads/', 'uploads/'):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):]
            break
    return f'/media/uploads/{cleaned}'


def get_public_donor_leaderboard(limit=5):
    """top_donors is a DB view — query via raw SQL like the Node version."""
    with connection.cursor() as cur:
        cur.execute(
            """SELECT user_id, donor_name AS name, profile_photo,
                      total_donations AS donations, completed_count,
                      total_quantity_donated AS items, average_rating
               FROM top_donors
               ORDER BY completed_count DESC
               LIMIT %s""",
            [limit],
        )
        cols = [c[0] for c in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    for r in rows:
        r['profile_photo'] = get_file_url(r.get('profile_photo'))
        r['area'] = 'Various areas'
        r['kind'] = 'Mixed donations'
    return rows


def get_public_volunteer_leaderboard(limit=5):
    with connection.cursor() as cur:
        cur.execute(
            """SELECT user_id, volunteer_name AS name, profile_photo,
                      total_pickups AS pickups, completed_count, average_rating
               FROM top_volunteers
               ORDER BY completed_count DESC
               LIMIT %s""",
            [limit],
        )
        cols = [c[0] for c in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    for r in rows:
        r['profile_photo'] = get_file_url(r.get('profile_photo'))
        r['area'] = 'Various zones'
        r['kind'] = 'Mixed pickups'
    return rows


def get_public_reviews(limit=9):
    rows = (
        Ratings.objects
        .filter(rated_user__is_deleted=0)
        .select_related('rated_user')
        .order_by('-created_at')[:limit]
    )
    return [
        {'name': r.rated_user.name, 'rating': r.stars, 'text': r.comment,
         'createdAt': r.created_at}
        for r in rows
    ]


def get_ratings_summary():
    qs = Ratings.objects.filter(rated_user__is_deleted=0)
    total = qs.count()
    counts = {row['stars']: row['n'] for row in
              qs.values('stars').annotate(n=Count('id'))}
    breakdown = []
    for star in range(5, 0, -1):
        count = counts.get(star, 0)
        pct = round(count / total * 100) if total else 0
        breakdown.append({'star': star, 'count': count, 'percentage': pct})
    from django.db.models import Avg
    avg = qs.aggregate(a=Avg('stars'))['a'] if total else 0
    return {
        'totalReviews': total,
        'averageRating': round(float(avg), 1) if avg else 0,
        'breakdown': breakdown,
    }


def get_activity_feed(limit=10):
    rows = (
        AuditLogs.objects
        .filter(action__in=[
            'donation_completed', 'donation_picked_up',
            'donation_on_the_way', 'login_success',
        ])
        .select_related('user')
        .order_by('-created_at')[:limit]
    )
    icon_map = {
        'donation_completed': 'check',
        'donation_picked_up': 'shirt',
        'donation_on_the_way': 'pin',
        'login_success': 'bolt',
    }
    activities = []
    for a in rows:
        name = a.user.name if a.user else 'A user'
        if a.action == 'donation_completed':
            text = f'{name} completed a donation'
        elif a.action == 'donation_picked_up':
            text = f'{name} picked up a donation'
        elif a.action == 'donation_on_the_way':
            text = f'{name} is on the way'
        else:
            text = f'{name} just logged in'
        activities.append({'text': text, 'icon': icon_map.get(a.action, 'bolt'),
                           'timestamp': a.created_at})
    return activities


def get_public_zones(limit=3):
    with connection.cursor() as cur:
        cur.execute(
            """SELECT t.id, t.name AS zone_name, t.description, t.leader_id,
                      u.name AS leader_name, u.profile_photo AS leader_photo,
                      COUNT(DISTINCT tm.user_id) AS volunteer_count,
                      COUNT(DISTINCT CASE WHEN dr.id IS NOT NULL THEN dr.id END) AS total_donations,
                      COUNT(DISTINCT CASE WHEN dr.status = 'pending' THEN dr.id END) AS pending_donations,
                      COUNT(DISTINCT CASE WHEN dr.status = 'completed' THEN dr.id END) AS completed_donations,
                      COUNT(DISTINCT CASE WHEN dr.category = 'food' AND dr.status = 'completed' THEN dr.id END) AS completed_food,
                      COUNT(DISTINCT CASE WHEN dr.category = 'clothes' AND dr.status = 'completed' THEN dr.id END) AS completed_clothes,
                      COUNT(DISTINCT CASE WHEN dr.status IN ('pending','accepted','scheduled') THEN dr.id END) AS active_requests
               FROM teams t
               LEFT JOIN users u ON t.leader_id = u.id
               LEFT JOIN team_members tm ON t.id = tm.team_id
               LEFT JOIN donation_requests dr ON t.id = dr.team_id AND dr.is_deleted = 0
               GROUP BY t.id, t.name, t.description, t.leader_id, u.name, u.profile_photo
               ORDER BY completed_donations DESC, active_requests DESC
               LIMIT %s""",
            [limit],
        )
        cols = [c[0] for c in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    zones = []
    for z in rows:
        zones.append({
            'id': z['id'],
            'name': z['zone_name'],
            'description': z['description'] or 'Volunteer team coverage area',
            'leader': {
                'id': z['leader_id'],
                'name': z['leader_name'] or 'Team Leader',
                'photo': get_file_url(z['leader_photo']),
            },
            'volunteerCount': z['volunteer_count'],
            'stats': {
                'completedDonations': z['completed_donations'],
                'pendingDonations': z['pending_donations'],
                'totalDonations': z['total_donations'],
                'completedFood': z['completed_food'],
                'completedClothes': z['completed_clothes'],
                'activeRequests': z['active_requests'],
            },
            'status': 'active' if z['active_requests'] > 0 else 'idle',
        })
    return zones


def get_zone_details(zone_id):
    with connection.cursor() as cur:
        cur.execute(
            """SELECT t.id, t.name AS zone_name, t.description, t.leader_id,
                      u.name AS leader_name, u.profile_photo AS leader_photo,
                      COUNT(DISTINCT tm.user_id) AS volunteer_count,
                      COUNT(DISTINCT CASE WHEN dr.id IS NOT NULL THEN dr.id END) AS total_donations,
                      COUNT(DISTINCT CASE WHEN dr.status = 'pending' THEN dr.id END) AS pending_donations,
                      COUNT(DISTINCT CASE WHEN dr.status = 'completed' THEN dr.id END) AS completed_donations
               FROM teams t
               LEFT JOIN users u ON t.leader_id = u.id
               LEFT JOIN team_members tm ON t.id = tm.team_id
               LEFT JOIN donation_requests dr ON t.id = dr.team_id AND dr.is_deleted = 0
               WHERE t.id = %s
               GROUP BY t.id, t.name, t.description, t.leader_id, u.name, u.profile_photo
               LIMIT 1""",
            [zone_id],
        )
        cols = [c[0] for c in cur.description]
        row = cur.fetchone()
        if not row:
            return None
        z = dict(zip(cols, row))

        cur.execute(
            """SELECT dr.id, dr.title, dr.category, dr.quantity, dr.status,
                      dr.created_at, u.name AS donor_name
               FROM donation_requests dr
               LEFT JOIN users u ON dr.donor_id = u.id
               WHERE dr.team_id = %s AND dr.is_deleted = 0
               ORDER BY dr.created_at DESC LIMIT 5""",
            [zone_id],
        )
        cols2 = [c[0] for c in cur.description]
        recent = [dict(zip(cols2, r)) for r in cur.fetchall()]

        cur.execute(
            """SELECT u.id, u.name, u.profile_photo, tm.role
               FROM team_members tm JOIN users u ON tm.user_id = u.id
               WHERE tm.team_id = %s ORDER BY tm.role = 'leader' DESC LIMIT 12""",
            [zone_id],
        )
        cols3 = [c[0] for c in cur.description]
        members = [dict(zip(cols3, r)) for r in cur.fetchall()]

    return {
        'id': z['id'],
        'name': z['zone_name'],
        'description': z['description'] or 'Volunteer team coverage area',
        'leader': {'id': z['leader_id'], 'name': z['leader_name'] or 'Team Leader',
                   'photo': get_file_url(z['leader_photo'])},
        'volunteerCount': z['volunteer_count'],
        'stats': {
            'completedDonations': z['completed_donations'],
            'pendingDonations': z['pending_donations'],
            'totalDonations': z['total_donations'],
        },
        'status': 'active' if z['pending_donations'] > 0 else 'idle',
        'recentDonations': [
            {'id': d['id'], 'title': d['title'], 'category': d['category'],
             'quantity': d['quantity'], 'status': d['status'],
             'created_at': d['created_at'], 'donor_name': d['donor_name']}
            for d in recent
        ],
        'members': [
            {'name': m['name'], 'photo': get_file_url(m['profile_photo']), 'role': m['role']}
            for m in members
        ],
    }
