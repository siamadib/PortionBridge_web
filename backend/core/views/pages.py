"""Server-rendered page views."""
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from .. import constants as C
from ..models import (
    DonationRequests, Notifications, ReliefPledges, ReliefRequests,
    DisasterIncidents, Ratings, TeamMembers, Teams, User, VolunteerProfiles,
)
from ..services import public_data
from .decorators import admin_required, role_required


def landing(request):
    active_role = request.GET.get('role') if request.GET.get('role') in ('donor', 'volunteer') else 'donor'
    return render(request, 'landing.html', {
        'active_role': active_role,
        'stats': public_data.get_public_stats(),
        'activities': public_data.get_activity_feed(12),
        'zones': public_data.get_public_zones(3),
        'donors': public_data.get_public_donor_leaderboard(5),
        'volunteers': public_data.get_public_volunteer_leaderboard(5),
        'reviews': public_data.get_public_reviews(8),
        'rating_summary': public_data.get_ratings_summary(),
    })


def zone_details(request, zone_id):
    zone = public_data.get_zone_details(zone_id)
    if not zone:
        return render(request, 'errors/404.html', status=404)
    return render(request, 'landing_zone.html', {'zone': zone})


# ---------------------------------------------------------------- dashboards

def _dashboard_path(user):
    return {'donor': 'donor_dashboard', 'volunteer': 'volunteer_dashboard',
            'admin': 'admin_dashboard'}.get(user.role, 'landing')


@login_required
def dashboard_redirect(request):
    from django.shortcuts import redirect
    return redirect(_dashboard_path(request.user))


@role_required('donor')
def donor_dashboard(request):
    u = request.user
    donations = DonationRequests.objects.filter(donor=u, is_deleted=0)
    stats = {
        'total': donations.count(),
        'pending': donations.filter(status='pending').count(),
        'active': donations.filter(status__in=['accepted', 'scheduled', 'on_the_way', 'picked_up']).count(),
        'completed': donations.filter(status='completed').count(),
    }
    recent = donations.select_related('volunteer').order_by('-created_at')[:6]
    notifications = Notifications.objects.filter(user=u, is_read=0).order_by('-created_at')[:5]
    return render(request, 'dashboard/donor_dashboard.html', {
        'stats': stats, 'recent': recent, 'notifications': notifications,
    })


@role_required('volunteer')
def volunteer_dashboard(request):
    u = request.user
    assigned = DonationRequests.objects.filter(
        Q(volunteer=u) | Q(assigned_member=u), is_deleted=0)
    stats = {
        'total': assigned.count(),
        'pending': DonationRequests.objects.filter(status='pending', is_deleted=0).count(),
        'active': assigned.filter(status__in=['accepted', 'scheduled', 'on_the_way', 'picked_up']).count(),
        'completed': assigned.filter(status='completed').count(),
    }
    active = assigned.filter(status__in=['accepted', 'scheduled', 'on_the_way', 'picked_up']).order_by('-updated_at')[:5]
    try:
        profile = VolunteerProfiles.objects.get(user=u)
    except VolunteerProfiles.DoesNotExist:
        profile = None
    notifications = Notifications.objects.filter(user=u, is_read=0).order_by('-created_at')[:5]
    return render(request, 'dashboard/volunteer_dashboard.html', {
        'stats': stats, 'active': active, 'profile': profile,
        'notifications': notifications,
    })


@admin_required
def admin_dashboard(request):
    stats = {
        'users': User.objects.filter(is_deleted=0).count(),
        'donors': User.objects.filter(role='donor', is_deleted=0).count(),
        'volunteers': User.objects.filter(role='volunteer', is_deleted=0).count(),
        'donations': DonationRequests.objects.filter(is_deleted=0).count(),
        'pending_donations': DonationRequests.objects.filter(status='pending', is_deleted=0).count(),
        'incidents': DisasterIncidents.objects.count(),
        'relief_requests': ReliefRequests.objects.count(),
        'open_tickets': 0,
    }
    try:
        from ..models import SupportTickets
        stats['open_tickets'] = SupportTickets.objects.filter(status__in=['open', 'in_progress']).count()
    except Exception:
        pass
    recent_users = User.objects.filter(is_deleted=0).order_by('-created_at')[:6]
    recent_donations = DonationRequests.objects.filter(is_deleted=0).select_related('donor').order_by('-created_at')[:6]
    return render(request, 'dashboard/admin_dashboard.html', {
        'stats': stats, 'recent_users': recent_users, 'recent_donations': recent_donations,
    })
