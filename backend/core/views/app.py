"""Application page views — donations, volunteers, teams, profile,
notifications, messages, support, relief, leaderboard, admin."""
import json
import os
import uuid
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.db import transaction
from django.db.models import Avg, Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .. import constants as C
from ..models import (
    AchievementDefinitions, AdminSettings, AuditLogs, ChatMessages,
    DisasterAlertDistricts, DisasterAlertEvents, DisasterAlertPrefCategories,
    DisasterAlertPrefDistricts, DisasterAlertPreferences, DisasterAlerts,
    DisasterIncidentHistory, DisasterIncidents, DonationAssignments,
    DonationRequests, DonationStatusHistory, EmailVerifications,
    NotificationSettings, NotificationTemplates, Notifications,
    PasswordHistory, PasswordResets, Ratings, RecurringDonations,
    RefreshTokens, ReliefDeliveryCorrections, ReliefItemQuantityHistory,
    ReliefPledgeReports, ReliefPledges, ReliefRequestItems, ReliefRequests,
    ReliefTaskAssignments, Reports, SavedAddresses, SchemaMigrations,
    SupportMessages, SupportTickets, TeamInvitations, TeamJoinRequests,
    TeamMembers, Teams, User, UserAchievements, UserPreferences,
    VolunteerProfiles,
)
from .decorators import admin_required, role_required
from .pages import _dashboard_path


def _notify(user, ntype, title, message, related_id=None, incident=None,
            relief_request_id=None, relief_pledge_id=None, severity=None):
    Notifications.objects.create(
        user=user, type=ntype, title=title, message=message,
        related_id=related_id, incident=incident,
        relief_request_id=relief_request_id, relief_pledge_id=relief_pledge_id,
        severity=severity, is_read=0)


def _audit(user, action, ip=None, ua=None, metadata=None):
    AuditLogs.objects.create(
        user=user, action=action, ip_address=ip,
        user_agent=(ua or '')[:255],
        metadata=json.dumps(metadata) if metadata else None)


def _save_upload(file, prefix=''):
    """Save an uploaded image under MEDIA_ROOT/uploads and return the stored path."""
    if not file:
        return None
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ('.jpg', '.jpeg', '.png', '.webp', '.gif'):
        return None
    name = f'{prefix}{uuid.uuid4().hex}{ext}'
    path = default_storage.save(f'uploads/{name}', file)
    return path


def _get_or_create_json(row, key):
    try:
        return json.loads(getattr(row, key) or '[]')
    except Exception:
        return []


def _set_json(row, key, value):
    setattr(row, key, json.dumps(value))


# ================================================================ DONATIONS

def _donation_form_context(request, donation=None, category=None):
    saved = SavedAddresses.objects.filter(user=request.user).order_by('-is_default', '-created_at')
    return {
        'donation': donation,
        'category': category or (donation.category if donation else 'food'),
        'saved_addresses': saved,
        'food_types': C.FOOD_TYPE.values(),
        'quantity_units': C.QUANTITY_UNIT.values(),
        'storage_requirements': C.STORAGE_REQUIREMENT.values(),
        'clothing_categories': C.CLOTHING_CATEGORY.values(),
        'genders': C.GENDER.values(),
        'age_groups': C.AGE_GROUP.values(),
        'conditions': C.CONDITION.values(),
        'sizes': C.SIZE.values(),
        'seasons': C.SEASON.values(),
        'time_slots': C.TIME_SLOT.values(),
        'allergens_list': C.ALLERGENS,
    }


@login_required
@role_required('donor')
def donation_create(request):
    category = request.GET.get('category', 'food')
    if category not in ('food', 'clothes'):
        category = 'food'
    if request.method == 'POST':
        category = request.POST.get('category', category)
        d = _donation_from_post(request, category)
        if isinstance(d, str):
            messages.error(request, d)
        else:
            _audit(request.user, 'donation_created',
                   ip=request.META.get('REMOTE_ADDR'), ua=request.META.get('HTTP_USER_AGENT'),
                   metadata={'donation_id': d.id})
            messages.success(request, 'Donation created successfully!')
            return redirect('donation_detail', donation_id=d.id)
    return render(request, 'donation/create.html', _donation_form_context(request, category=category))


def _donation_from_post(request, category):
    p = request.POST
    try:
        quantity = int(p.get('quantity') or 0)
    except ValueError:
        return 'Quantity must be a number'
    if quantity <= 0:
        return 'Quantity must be greater than 0'
    pickup_time = p.get('pickup_time')
    pickup_date = p.get('pickup_date')
    if not pickup_time or not pickup_date:
        return 'Pickup date and time are required'
    photo = _save_upload(request.FILES.get('photo'))
    saved_address_id = p.get('saved_address') or None
    saved = SavedAddresses.objects.filter(id=saved_address_id, user=request.user).first() if saved_address_id else None

    d = DonationRequests(
        title=(p.get('title') or '').strip()[:200] or f"{category.title()} donation",
        donor=request.user,
        assignment_mode=C.ASSIGNMENT_MODE['INDIVIDUAL'],
        category=category,
        quantity=quantity,
        description=(p.get('description') or '')[:500] or None,
        pickup_location=(p.get('pickup_location') or '').strip()[:255] or (saved.full_address if saved else ''),
        saved_address=saved,
        pickup_address_details=(p.get('pickup_address_details') or '') or None,
        contact_phone=(p.get('contact_phone') or request.user.phone or '')[:20],
        pickup_time_slot=p.get('pickup_time_slot') or 'morning',
        status=C.DONATION_STATUS['PENDING'],
        is_deleted=0,
    )
    try:
        d.pickup_date = timezone.datetime.strptime(pickup_date, '%Y-%m-%d').date()
        d.pickup_time = timezone.datetime.strptime(f'{pickup_date} {pickup_time}', '%Y-%m-%d %H:%M')
        if timezone.is_naive(d.pickup_time):
            d.pickup_time = timezone.make_aware(d.pickup_time)
    except ValueError:
        return 'Invalid pickup date/time format'

    if category == 'food':
        d.food_type = p.get('food_type') or None
        d.food_name = (p.get('food_name') or '')[:200] or None
        d.quantity_unit = p.get('quantity_unit') or 'piece'
        d.number_of_servings = int(p['number_of_servings']) if p.get('number_of_servings', '').isdigit() else None
        d.ingredients = (p.get('ingredients') or '')[:500] or None
        allergens = [a for a in p.getlist('allergens')]
        d.allergens = json.dumps(allergens) if allergens else None
        d.storage_requirement = p.get('storage_requirement') or None
        d.is_vegetarian = p.get('is_vegetarian') or None
        d.is_halal = p.get('is_halal') or None
        d.refrigeration_required = p.get('refrigeration_required') or None
    else:
        d.clothing_category = p.get('clothing_category') or None
        d.gender = p.get('gender') or None
        d.age_group = p.get('age_group') or None
        d.item_condition = p.get('item_condition') or None
        d.brand = (p.get('brand') or '')[:100] or None
        d.size = p.get('size') or None
        d.color = (p.get('color') or '')[:50] or None
        d.season = p.get('season') or None
        d.quantity_unit = 'piece'
    d.photo = photo
    d.additional_notes = p.get('additional_notes') or None
    try:
        d.save()
    except Exception as e:
        return f'Could not save donation: {e}'
    DonationStatusHistory.objects.create(
        donation_request=d, changed_by=request.user,
        old_status=None, new_status=d.status, changed_at=timezone.now())
    return d


@login_required
def donation_detail(request, donation_id):
    d = get_object_or_404(
        DonationRequests.objects.select_related('donor', 'volunteer', 'team', 'assigned_member'),
        id=donation_id, is_deleted=0)
    u = request.user
    is_donor = d.donor_id == u.id
    is_volunteer = (d.volunteer_id == u.id or d.assigned_member_id == u.id
                    or (d.status == 'pending' and u.role == 'volunteer'))
    is_admin = u.role == 'admin'
    if not (is_donor or is_volunteer or is_admin):
        messages.error(request, 'You do not have access to this donation.')
        return redirect(_dashboard_path(u))

    can = {}
    transitions = C.DONATION_TRANSITIONS.get(d.status, [])
    if is_donor:
        can['cancel'] = 'cancelled' in transitions and not d.volunteer_id
    if is_volunteer and u.role == 'volunteer':
        can['accept'] = d.status == 'pending' and not d.volunteer_id
        action_names = {'scheduled': 'schedule', 'cancelled': 'cancel'}
        for t in transitions:
            can[action_names.get(t, t)] = True
    messages_qs = ChatMessages.objects.filter(donation_request=d).select_related('sender').order_by('created_at')
    ratings = Ratings.objects.filter(donation_request=d)
    my_rating = ratings.filter(rated_by=u).first()
    counterpart = d.volunteer if is_donor else d.donor
    can_rate = (d.status == 'completed' and counterpart and not my_rating
                and counterpart.id != u.id)
    history = DonationStatusHistory.objects.filter(donation_request=d).order_by('-changed_at')[:20]
    return render(request, 'donation/detail.html', {
        'd': d, 'is_donor': is_donor, 'is_volunteer': is_volunteer,
        'is_admin': is_admin, 'can': can, 'transitions': transitions,
        'chat': messages_qs, 'my_rating': my_rating, 'can_rate': can_rate,
        'counterpart': counterpart, 'history': history,
    })


def _transition_donation(request, donation, new_status, extra=None):
    old = donation.status
    if new_status not in C.DONATION_TRANSITIONS.get(old, []):
        messages.error(request, f'Cannot move donation from {old} to {new_status}.')
        return redirect('donation_detail', donation_id=donation.id)
    with transaction.atomic():
        donation.status = new_status
        now = timezone.now()
        if new_status == 'accepted':
            donation.volunteer = request.user
            donation.accepted_at = now
        elif new_status == 'scheduled':
            donation.scheduled_at = now
        elif new_status == 'on_the_way':
            pass
        elif new_status == 'picked_up':
            pass
        elif new_status == 'completed':
            donation.completed_at = now
        elif new_status == 'cancelled':
            donation.deleted_at = now
        if extra:
            for k, v in extra.items():
                setattr(donation, k, v)
        donation.save()
        DonationStatusHistory.objects.create(
            donation_request=donation, changed_by=request.user,
            old_status=old, new_status=new_status, changed_at=now)
    _audit(request.user, f'donation_{new_status}', metadata={'donation_id': donation.id})
    _notify(donation.donor, C.NOTIFICATION_TYPES['STATUS_UPDATED'],
            'Donation status updated',
            f'"{donation.title}" is now {new_status.replace("_", " ")}.',
            related_id=donation.id)
    if donation.volunteer and donation.volunteer_id != request.user.id:
        _notify(donation.volunteer, C.NOTIFICATION_TYPES['STATUS_UPDATED'],
                'Donation status updated',
                f'"{donation.title}" is now {new_status.replace("_", " ")}.',
                related_id=donation.id)
    messages.success(request, f'Donation marked as {new_status.replace("_", " ")}.')
    return redirect('donation_detail', donation_id=donation.id)


@login_required
def donation_action(request, donation_id):
    d = get_object_or_404(DonationRequests, id=donation_id, is_deleted=0)
    if request.method != 'POST':
        return redirect('donation_detail', donation_id=d.id)
    action = request.POST.get('action')
    u = request.user
    is_donor = d.donor_id == u.id
    is_volunteer = (d.volunteer_id == u.id or d.assigned_member_id == u.id
                    or (d.status == 'pending' and u.role == 'volunteer'))
    if action == 'cancel' and is_donor:
        return _transition_donation(request, d, 'cancelled')
    if not (is_donor or is_volunteer or u.role == 'admin'):
        messages.error(request, 'Not allowed.')
        return redirect('donation_detail', donation_id=d.id)
    mapping = {
        'accept': 'accepted', 'schedule': 'scheduled', 'on_the_way': 'on_the_way',
        'picked_up': 'picked_up', 'complete': 'completed', 'cancel': 'cancelled',
    }
    new_status = mapping.get(action)
    if not new_status:
        messages.error(request, 'Unknown action.')
        return redirect('donation_detail', donation_id=d.id)
    return _transition_donation(request, d, new_status)


@login_required
@role_required('donor')
def my_donations(request):
    status = request.GET.get('status', '')
    qs = DonationRequests.objects.filter(donor=request.user, is_deleted=0).select_related('volunteer')
    if status:
        qs = qs.filter(status=status)
    qs = qs.order_by('-created_at')
    from django.core.paginator import Paginator
    page = Paginator(qs, 10).get_page(request.GET.get('page'))
    return render(request, 'donation/my_donations.html', {
        'page_obj': page, 'status': status, 'statuses': C.DONATION_STATUS.values(),
    })


@login_required
@role_required('volunteer')
def opportunities(request):
    qs = DonationRequests.objects.filter(
        status='pending', is_deleted=0).select_related('donor').order_by('-created_at')
    cat = request.GET.get('category', '')
    if cat in ('food', 'clothes'):
        qs = qs.filter(category=cat)
    from django.core.paginator import Paginator
    page = Paginator(qs, 10).get_page(request.GET.get('page'))
    return render(request, 'volunteer/opportunities.html', {
        'page_obj': page, 'category': cat,
    })


@login_required
@role_required('volunteer')
def mission(request):
    u = request.user
    active = DonationRequests.objects.filter(
        Q(volunteer=u) | Q(assigned_member=u), is_deleted=0,
        status__in=['accepted', 'scheduled', 'on_the_way', 'picked_up']
    ).select_related('donor').order_by('pickup_time')
    try:
        profile = VolunteerProfiles.objects.get(user=u)
    except VolunteerProfiles.DoesNotExist:
        profile = None
    team = TeamMembers.objects.filter(user=u).select_related('team').first()
    return render(request, 'volunteer/mission.html', {
        'active': active, 'profile': profile, 'membership': team,
    })


@login_required
@role_required('volunteer')
def active_missions(request):
    u = request.user
    qs = DonationRequests.objects.filter(
        Q(volunteer=u) | Q(assigned_member=u), is_deleted=0,
        status__in=['accepted', 'scheduled', 'on_the_way', 'picked_up']
    ).select_related('donor').order_by('-updated_at')
    return render(request, 'volunteer/active_missions.html', {'missions': qs})


@login_required
@role_required('volunteer')
def mission_history(request):
    u = request.user
    qs = DonationRequests.objects.filter(
        Q(volunteer=u) | Q(assigned_member=u), is_deleted=0,
        status__in=['completed', 'cancelled']
    ).select_related('donor').order_by('-completed_at', '-updated_at')
    from django.core.paginator import Paginator
    page = Paginator(qs, 15).get_page(request.GET.get('page'))
    return render(request, 'volunteer/history.html', {'page_obj': page})


@login_required
@role_required('volunteer')
def my_team(request):
    u = request.user
    membership = TeamMembers.objects.filter(user=u).select_related('team__leader').first()
    team = membership.team if membership else None
    pending_invitations = TeamInvitations.objects.filter(
        invited_user=u, status='pending', expires_at__gt=timezone.now()
    ).select_related('team')
    join_requests = TeamJoinRequests.objects.filter(user=u).select_related('team')
    return render(request, 'volunteer/team.html', {
        'membership': membership, 'team': team,
        'pending_invitations': pending_invitations, 'join_requests': join_requests,
    })


@login_required
def team_detail_public(request, team_id):
    team = get_object_or_404(Teams, id=team_id)
    members = TeamMembers.objects.filter(team=team).select_related('user')
    recent = DonationRequests.objects.filter(team=team, is_deleted=0).select_related('donor').order_by('-created_at')[:10]
    is_member = request.user.is_authenticated and TeamMembers.objects.filter(team=team, user=request.user).exists()
    is_leader = request.user.is_authenticated and team.leader_id == request.user.id
    pending_joins = (TeamJoinRequests.objects.filter(team=team, status='pending')
                     .select_related('user') if is_leader else [])
    return render(request, 'team_detail.html', {
        'team': team, 'members': members, 'recent': recent,
        'is_member': is_member, 'is_leader': is_leader,
        'pending_joins': pending_joins,
    })


@login_required
def team_action(request, team_id):
    team = get_object_or_404(Teams, id=team_id)
    u = request.user
    if request.method != 'POST':
        return redirect('team_detail', team_id=team.id)
    action = request.POST.get('action')
    if action == 'join':
        if TeamMembers.objects.filter(user=u).exists():
            messages.error(request, 'You are already in a team.')
        elif TeamJoinRequests.objects.filter(team=team, user=u, status='pending').exists():
            messages.info(request, 'Join request already pending.')
        else:
            TeamJoinRequests.objects.create(
                team=team, user=u, status='pending',
                message=request.POST.get('message', '')[:255])
            leader = team.leader
            _notify(leader, C.NOTIFICATION_TYPES['TEAM_JOIN_REQUEST_RECEIVED'],
                    'New team join request',
                    f'{u.name} wants to join {team.name}.',
                    related_id=team.id)
            messages.success(request, 'Join request sent to the team leader.')
    elif action in ('accept_invite', 'decline_invite'):
        inv = get_object_or_404(TeamInvitations, team=team, invited_user=u,
                                status='pending', expires_at__gt=timezone.now())
        if action == 'accept_invite':
            inv.status = 'accepted'
            inv.responded_at = timezone.now()
            inv.save()
            TeamMembers.objects.get_or_create(team=team, user=u, defaults={'role': 'member', 'joined_at': timezone.now()})
            _notify(team.leader, C.NOTIFICATION_TYPES['TEAM_INVITATION_ACCEPTED'],
                    'Invitation accepted', f'{u.name} joined {team.name}.')
            messages.success(request, f'You joined {team.name}!')
        else:
            inv.status = 'declined'
            inv.responded_at = timezone.now()
            inv.save()
            messages.info(request, 'Invitation declined.')
    elif action in ('accept', 'reject') and team.leader_id == u.id:
        jr = get_object_or_404(TeamJoinRequests, team=team, status='pending',
                               user_id=request.POST.get('user_id'))
        jr.status = 'accepted' if action == 'accept' else 'rejected'
        jr.responded_at = timezone.now()
        jr.save()
        if action == 'accept':
            TeamMembers.objects.get_or_create(team=team, user=jr.user, defaults={'role': 'member', 'joined_at': timezone.now()})
            _notify(jr.user, C.NOTIFICATION_TYPES['TEAM_JOIN_REQUEST_ACCEPTED'],
                    'Join request accepted', f'You joined {team.name}.')
        else:
            _notify(jr.user, C.NOTIFICATION_TYPES['TEAM_JOIN_REQUEST_REJECTED'],
                    'Join request rejected', f'Your request to join {team.name} was declined.')
        messages.success(request, 'Request ' + action + 'ed.')
    return redirect('team_detail', team_id=team.id)


@login_required
@role_required('volunteer')
def create_team(request):
    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()[:100]
        if not name:
            messages.error(request, 'Team name is required.')
        elif TeamMembers.objects.filter(user=request.user).exists():
            messages.error(request, 'You are already in a team.')
        else:
            team = Teams.objects.create(
                name=name,
                description=(request.POST.get('description') or '')[:500] or None,
                leader=request.user,
                base_address=(request.POST.get('base_address') or '')[:255] or None,
                coverage_radius=request.POST.get('coverage_radius') or None,
            )
            TeamMembers.objects.create(team=team, user=request.user, role='leader', joined_at=timezone.now())
            messages.success(request, f'Team "{name}" created!')
            return redirect('team_detail', team_id=team.id)
    return render(request, 'volunteer/create_team.html')


@login_required
@role_required('volunteer')
def leave_team(request):
    u = request.user
    membership = TeamMembers.objects.filter(user=u).select_related('team').first()
    if not membership:
        messages.error(request, 'You are not in a team.')
        return redirect('my_team')
    team = membership.team
    if team.leader_id == u.id:
        messages.error(request, 'Team leaders cannot leave. Transfer leadership first.')
        return redirect('my_team')
    if request.method == 'POST':
        membership.delete()
        _notify(team.leader, C.NOTIFICATION_TYPES['TEAM_MEMBER_LEFT'],
                'Team member left', f'{u.name} left {team.name}.')
        messages.success(request, 'You left the team.')
    return redirect('my_team')


# ================================================================ PROFILE

@login_required
def profile(request):
    u = request.user
    if request.method == 'POST':
        u.name = (request.POST.get('name') or u.name)[:100]
        u.phone = (request.POST.get('phone') or '')[:20] or None
        u.address = (request.POST.get('address') or '')[:255] or None
        u.date_of_birth = request.POST.get('date_of_birth') or None
        u.gender = request.POST.get('gender') or None
        photo = request.FILES.get('photo')
        if photo:
            path = _save_upload(photo, 'profile_')
            if path:
                u.profile_photo = path
        u.save()
        if u.role == 'volunteer':
            vp, _ = VolunteerProfiles.objects.get_or_create(user=u, defaults={'total_pickups': 0})
            vp.bio = request.POST.get('bio') or None
            vp.skills = json.dumps(request.POST.getlist('skills')) if request.POST.getlist('skills') else None
            vp.vehicle_type = request.POST.get('vehicle_type') or None
            vp.base_address = request.POST.get('base_address') or None
            vp.coverage_radius = request.POST.get('coverage_radius') or None
            vp.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')
    profile_obj = None
    if u.role == 'volunteer':
        profile_obj = VolunteerProfiles.objects.filter(user=u).first()
    return render(request, 'profile.html', {'profile_obj': profile_obj})


@login_required
@role_required('donor')
def addresses(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'add')
        if action == 'delete':
            SavedAddresses.objects.filter(id=request.POST.get('id'), user=request.user).delete()
            messages.success(request, 'Address deleted.')
        elif action == 'default':
            addr = get_object_or_404(SavedAddresses, id=request.POST.get('id'), user=request.user)
            SavedAddresses.objects.filter(user=request.user).update(is_default=0)
            addr.is_default = 1
            addr.save()
        else:
            full = (request.POST.get('full_address') or '').strip()
            if not full:
                messages.error(request, 'Full address is required.')
            else:
                SavedAddresses.objects.create(
                    user=request.user,
                    label=request.POST.get('label') or 'home',
                    custom_label=(request.POST.get('custom_label') or '')[:50] or None,
                    full_address=full[:500],
                    division=(request.POST.get('division') or '')[:100],
                    district=(request.POST.get('district') or '')[:100],
                    area=(request.POST.get('area') or '')[:100],
                    postal_code=(request.POST.get('postal_code') or '')[:20] or None,
                    building_name=(request.POST.get('building_name') or '')[:100] or None,
                    floor=(request.POST.get('floor') or '')[:20] or None,
                    landmark=(request.POST.get('landmark') or '')[:255] or None,
                    delivery_instructions=(request.POST.get('delivery_instructions') or '')[:500] or None,
                    contact_person_name=(request.POST.get('contact_person_name') or request.user.name)[:100],
                    contact_phone=(request.POST.get('contact_phone') or request.user.phone or '')[:20],
                    is_default=1 if request.POST.get('is_default') else 0,
                )
                messages.success(request, 'Address saved.')
        return redirect('addresses')
    return render(request, 'addresses.html', {
        'addresses': SavedAddresses.objects.filter(user=request.user).order_by('-is_default', '-created_at'),
        'labels': C.ADDRESS_LABEL.values(),
    })


@login_required
def settings_page(request):
    if request.method == 'POST':
        section = request.POST.get('section')
        u = request.user
        if section == 'account':
            u.name = (request.POST.get('name') or u.name)[:100]
            u.phone = (request.POST.get('phone') or '')[:20] or None
            u.address = (request.POST.get('address') or '')[:255] or None
            u.save()
            messages.success(request, 'Account settings saved.')
        elif section == 'password':
            from ..services.auth_service import change_password
            ok, err = change_password(u, request.POST.get('current_password', ''),
                                      request.POST.get('new_password', ''))
            if ok:
                messages.success(request, 'Password changed.')
            else:
                messages.error(request, err)
        elif section == 'notifications':
            ns, _ = NotificationSettings.objects.get_or_create(user=u)
            for f in ('email_notifications', 'push_notifications', 'sms_notifications',
                      'donation_updates', 'chat_messages', 'rating_notifications'):
                setattr(ns, f, 1 if request.POST.get(f) else 0)
            ns.save()
            messages.success(request, 'Notification preferences saved.')
        return redirect('settings')
    ns = NotificationSettings.objects.filter(user=request.user).first()
    notif_fields = [
        ('email_notifications', 'Email notifications'),
        ('push_notifications', 'Push notifications'),
        ('sms_notifications', 'SMS notifications'),
        ('donation_updates', 'Donation updates'),
        ('chat_messages', 'Chat messages'),
        ('rating_notifications', 'Rating notifications'),
    ]
    return render(request, 'settings.html', {'ns': ns, 'notif_fields': notif_fields})


@login_required
def help_page(request):
    return render(request, 'help.html')


# ================================================================ NOTIFICATIONS / MESSAGES

@login_required
def notifications(request):
    qs = Notifications.objects.filter(user=request.user).order_by('-created_at')
    if request.method == 'POST':
        Notifications.objects.filter(user=request.user, is_read=0).update(is_read=1)
        return redirect('notifications')
    from django.core.paginator import Paginator
    page = Paginator(qs, 20).get_page(request.GET.get('page'))
    return render(request, 'notifications.html', {'page_obj': page})


@login_required
def notification_read(request, notif_id):
    n = get_object_or_404(Notifications, id=notif_id, user=request.user)
    if request.method == 'POST':
        n.is_read = 1
        n.save()
    if n.related_id:
        return redirect('donation_detail', donation_id=n.related_id)
    return redirect('notifications')


@login_required
def messages_page(request):
    u = request.user
    # threads = donations where user is donor or volunteer and has messages
    donation_ids = ChatMessages.objects.filter(sender=u).values_list('donation_request_id', flat=True).distinct()
    qs = DonationRequests.objects.filter(
        Q(donor=u) | Q(volunteer=u) | Q(assigned_member=u),
        is_deleted=0).order_by('-updated_at')
    return render(request, 'messages.html', {'threads': qs, 'active': None})


@login_required
def message_thread(request, donation_id):
    d = get_object_or_404(DonationRequests, id=donation_id, is_deleted=0)
    u = request.user
    if not (d.donor_id == u.id or d.volunteer_id == u.id or d.assigned_member_id == u.id or u.role == 'admin'):
        messages.error(request, 'Not allowed.')
        return redirect('messages')
    if request.method == 'POST':
        text = (request.POST.get('message') or '').strip()
        if text:
            ChatMessages.objects.create(
                donation_request=d, sender=u, message=text[:2000], is_read=0)
            other = d.donor if u.id != d.donor_id else d.volunteer
            if other:
                _notify(other, C.NOTIFICATION_TYPES['NEW_MESSAGE'],
                        'New message', f'{u.name}: {text[:80]}',
                        related_id=d.id)
        return redirect('message_thread', donation_id=d.id)
    msgs = ChatMessages.objects.filter(donation_request=d).select_related('sender').order_by('created_at')
    ChatMessages.objects.filter(donation_request=d, is_read=0).exclude(sender=u).update(is_read=1)
    counterpart = d.donor if u.id != d.donor_id else (d.volunteer or d.assigned_member)
    return render(request, 'message_thread.html', {'d': d, 'msgs': msgs, 'counterpart': counterpart})


# ================================================================ SUPPORT

@login_required
def support_page(request):
    u = request.user
    if request.method == 'POST' and request.POST.get('action') == 'create':
        subject = (request.POST.get('subject') or '').strip()[:150]
        if subject:
            ticket = SupportTickets.objects.create(
                user=u, subject=subject,
                category=request.POST.get('category') or 'other',
                priority=request.POST.get('priority') or 'normal',
                status='open', user_unread=0, admin_unread=1,
                last_message_at=timezone.now(),
            )
            SupportMessages.objects.create(
                ticket=ticket, sender=u, sender_role='admin' if u.role == 'admin' else 'user',
                message=(request.POST.get('message') or '')[:5000], is_internal=0)
            messages.success(request, 'Support ticket created.')
            return redirect('support_thread', ticket_id=ticket.id)
    tickets = SupportTickets.objects.filter(user=u).order_by('-last_message_at')
    return render(request, 'support.html', {
        'tickets': tickets, 'categories': C.SUPPORT_CATEGORIES,
        'priorities': C.SUPPORT_PRIORITIES,
    })


@login_required
def support_thread(request, ticket_id):
    t = get_object_or_404(SupportTickets.objects.select_related('user', 'assigned_admin'), id=ticket_id)
    u = request.user
    is_admin = u.role == 'admin'
    if t.user_id != u.id and not is_admin:
        messages.error(request, 'Not allowed.')
        return redirect('support')
    if request.method == 'POST':
        msg = (request.POST.get('message') or '').strip()
        if msg:
            SupportMessages.objects.create(
                ticket=t, sender=u, sender_role='admin' if u.role == 'admin' else 'user',
                message=msg[:5000], is_internal=1 if is_admin and request.POST.get('internal') else 0)
            t.last_message_at = timezone.now()
            if is_admin:
                t.admin_unread = 0
                t.user_unread = (t.user_unread or 0) + 1
            else:
                t.user_unread = 0
                t.admin_unread = (t.admin_unread or 0) + 1
                if t.status in ('resolved', 'closed'):
                    t.status = 'open'
            t.save()
        return redirect('support_thread', ticket_id=t.id)
    msgs = SupportMessages.objects.filter(ticket=t).select_related('sender').order_by('created_at')
    if is_admin:
        t.admin_unread = 0
        t.save()
    else:
        t.user_unread = 0
        t.save()
    return render(request, 'support_thread.html', {'t': t, 'msgs': msgs, 'is_admin': is_admin})


@login_required
@admin_required
def admin_support_ticket_action(request, ticket_id):
    t = get_object_or_404(SupportTickets, id=ticket_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'assign':
            t.assigned_admin = request.user
        elif action == 'status':
            new = request.POST.get('status')
            if new in C.SUPPORT_TICKET_STATUSES:
                t.status = new
                t.resolved_at = timezone.now() if new == 'resolved' else None
                t.closed_at = timezone.now() if new == 'closed' else None
        elif action == 'priority':
            if request.POST.get('priority') in C.SUPPORT_PRIORITIES:
                t.priority = request.POST['priority']
        t.save()
    return redirect('admin_support_thread', ticket_id=t.id)


# ================================================================ REPORTS

@login_required
def report_create(request):
    if request.method != 'POST':
        return redirect('landing')
    reason = (request.POST.get('reason') or '').strip()[:500]
    if not reason:
        messages.error(request, 'Reason is required.')
        return redirect(request.POST.get('next') or 'landing')
    donation_id = request.POST.get('donation_id') or None
    reported_user_id = request.POST.get('reported_user_id') or None
    try:
        Reports.objects.create(
            reporter=request.user,
            reported_user_id=int(reported_user_id) if reported_user_id else None,
            reported_donation_id=int(donation_id) if donation_id else None,
            reason=reason,
            details=(request.POST.get('details') or '') or None,
            status='pending',
        )
        _audit(request.user, 'report_filed', metadata={'reason': reason[:100]})
        messages.success(request, 'Report submitted. Our team will review it.')
    except Exception:
        messages.error(request, 'Could not submit report (duplicate or invalid).')
    return redirect(request.POST.get('next') or 'landing')


# ================================================================ LEADERBOARD

@login_required
def leaderboard(request):
    from ..services import public_data
    role = request.GET.get('role', 'donor')
    if role == 'volunteer':
        entries = public_data.get_public_volunteer_leaderboard(20)
        for e in entries:
            e['donations'] = e.get('pickups', 0)
        return render(request, 'leaderboard.html', {
            'role': 'volunteer',
            'entries': entries,
            'summary': public_data.get_ratings_summary(),
        })
    entries = public_data.get_public_donor_leaderboard(20)
    for e in entries:
        e['pickups'] = e.get('donations', 0)
    return render(request, 'leaderboard.html', {
        'role': 'donor',
        'entries': entries,
        'summary': public_data.get_ratings_summary(),
    })


@login_required
def analytics(request):
    u = request.user
    if u.role == 'donor':
        qs = DonationRequests.objects.filter(donor=u, is_deleted=0)
        by_cat = qs.values('category').annotate(n=Count('id'), qty=Sum('quantity'))
        by_status = qs.values('status').annotate(n=Count('id'))
        monthly = (qs.filter(created_at__gte=timezone.now() - timedelta(days=180))
                   .extra(select={'m': "DATE_FORMAT(created_at, '%%Y-%%m')"})
                   .values('m').annotate(n=Count('id')).order_by('m'))
    else:
        qs = DonationRequests.objects.filter(
            Q(volunteer=u) | Q(assigned_member=u), is_deleted=0)
        by_cat = qs.values('category').annotate(n=Count('id'), qty=Sum('quantity'))
        by_status = qs.values('status').annotate(n=Count('id'))
        monthly = (qs.filter(updated_at__gte=timezone.now() - timedelta(days=180))
                   .extra(select={'m': "DATE_FORMAT(updated_at, '%%Y-%%m')"})
                   .values('m').annotate(n=Count('id')).order_by('m'))
    achievements = UserAchievements.objects.filter(user=u).order_by('-unlocked_at')[:10]
    return render(request, 'analytics.html', {
        'by_cat': list(by_cat), 'by_status': list(by_status),
        'monthly': list(monthly), 'achievements': achievements,
    })


# ================================================================ CHAT rating

@login_required
def rate_donation(request, donation_id):
    d = get_object_or_404(DonationRequests, id=donation_id, is_deleted=0)
    u = request.user
    counterpart = d.volunteer if u.id == d.donor_id else d.donor
    if request.method == 'POST' and d.status == 'completed' and counterpart:
        stars = int(request.POST.get('stars') or 0)
        if 1 <= stars <= 5:
            Ratings.objects.update_or_create(
                donation_request=d, rated_by=u,
                defaults={'rated_user': counterpart, 'stars': stars,
                          'comment': (request.POST.get('comment') or '')[:500] or None})
            _notify(counterpart, C.NOTIFICATION_TYPES['RATING_RECEIVED'],
                    'New rating', f'{u.name} rated you {stars}/5.',
                    related_id=d.id)
            messages.success(request, 'Thanks for rating!')
    return redirect('donation_detail', donation_id=d.id)


# ================================================================ RELIEF

def _public_incidents():
    return DisasterIncidents.objects.filter(
        status__in=C.RELIEF['PUBLIC_INCIDENT_STATUSES']).order_by('-created_at')


def _public_requests():
    return ReliefRequests.objects.filter(
        status__in=C.RELIEF['PUBLIC_REQUEST_STATUSES']).select_related('incident').order_by('-created_at')


@login_required
def relief_home(request):
    incidents = _public_incidents()[:10]
    reqs = _public_requests()[:10]
    my_pledges = ReliefPledges.objects.filter(donor=request.user).select_related(
        'relief_request_item__relief_request').order_by('-created_at')[:10]
    if request.user.role == 'volunteer':
        tasks = ReliefPledges.objects.filter(status__in=['pledged', 'collected']).select_related(
            'relief_request_item__relief_request', 'donor').order_by('-created_at')[:20]
    else:
        tasks = []
    return render(request, 'relief/home.html', {
        'incidents': incidents, 'requests': reqs,
        'my_pledges': my_pledges, 'tasks': tasks,
    })


@login_required
def relief_incident_detail(request, incident_id):
    inc = get_object_or_404(DisasterIncidents, id=incident_id)
    reqs = ReliefRequests.objects.filter(incident=inc).prefetch_related('reliefrequestitems_set')
    return render(request, 'relief/incident.html', {'inc': inc, 'requests': reqs})


@login_required
def relief_request_detail(request, request_id):
    rr = get_object_or_404(
        ReliefRequests.objects.select_related('incident').prefetch_related('reliefrequestitems_set'),
        id=request_id)
    items = rr.reliefrequestitems_set.all()
    pledges = ReliefPledges.objects.filter(
        relief_request_item__relief_request=rr).select_related('donor')
    my_pledges = {p.relief_request_item_id: p for p in pledges.filter(donor=request.user)}
    return render(request, 'relief/request.html', {
        'rr': rr, 'items': items, 'pledges': pledges, 'my_pledges': my_pledges,
    })


@login_required
@role_required('donor')
def relief_pledge(request, item_id):
    item = get_object_or_404(ReliefRequestItems, id=item_id)
    rr = item.relief_request
    if request.method == 'POST':
        try:
            qty = float(request.POST.get('quantity') or 0)
        except ValueError:
            qty = 0
        if qty <= 0:
            messages.error(request, 'Quantity must be positive.')
        else:
            existing = ReliefPledges.objects.filter(
                relief_request_item=item, donor=request.user,
                status__in=['pledged', 'collected']).first()
            if existing:
                existing.quantity_pledged = (existing.quantity_pledged or 0) + qty
                existing.save()
            else:
                ReliefPledges.objects.create(
                    relief_request_item=item, donor=request.user,
                    quantity_pledged=qty, quantity_collected=0,
                    quantity_delivered=0, quantity_pending_verification=0,
                    status='pledged',
                    notes=(request.POST.get('notes') or '')[:500] or None)
            messages.success(request, 'Pledge recorded!')
        return redirect('relief_request_detail', request_id=rr.id)
    return redirect('relief_request_detail', request_id=rr.id)


@login_required
@role_required('donor')
def my_relief_pledges(request):
    pledges = ReliefPledges.objects.filter(donor=request.user).select_related(
        'relief_request_item__relief_request__incident').order_by('-created_at')
    reports = ReliefPledgeReports.objects.filter(pledge__donor=request.user).select_related('pledge')
    return render(request, 'relief/my_pledges.html', {'pledges': pledges, 'reports': reports})


@login_required
@role_required('volunteer')
def relief_tasks(request):
    pledges = ReliefPledges.objects.filter(
        status__in=['pledged', 'collected']).select_related(
        'relief_request_item__relief_request__incident', 'donor'
    ).order_by('-created_at')
    done = ReliefPledges.objects.filter(
        status__in=['delivered', 'cancelled', 'failed']).select_related(
        'relief_request_item__relief_request__incident', 'donor'
    ).order_by('-updated_at')[:20]
    return render(request, 'relief/tasks.html', {'pledges': pledges, 'done': done})


@login_required
@role_required('volunteer')
def relief_task_action(request, pledge_id):
    p = get_object_or_404(ReliefPledges.objects.select_related('relief_request_item__relief_request'), id=pledge_id)
    if request.method != 'POST':
        return redirect('relief_tasks')
    action = request.POST.get('action')
    qty = request.POST.get('quantity')
    note = (request.POST.get('note') or '')[:500]
    now = timezone.now()
    if action == 'collect' and p.status == 'pledged':
        q = float(qty) if qty else float(p.quantity_pledged or 0)
        p.quantity_collected = (p.quantity_collected or 0) + q
        p.collected_at = now
        remaining = float(p.quantity_pledged or 0) - float(p.quantity_collected or 0)
        p.status = 'collected' if remaining <= 0 else 'pledged'
        ReliefPledgeReports.objects.create(
            pledge=p, reporter=request.user, report_type='pickup',
            quantity=q, is_final=1 if remaining <= 0 else 0,
            status='approved', notes=note or None)
    elif action == 'deliver' and p.status == 'collected':
        q = float(qty) if qty else float(p.quantity_collected or 0)
        p.quantity_delivered = (p.quantity_delivered or 0) + q
        p.quantity_pending_verification = max(
            0.0, float(p.quantity_collected or 0) - float(p.quantity_delivered or 0))
        p.delivered_at = now
        if p.quantity_pending_verification <= 0:
            p.status = 'delivered'
        ReliefPledgeReports.objects.create(
            pledge=p, reporter=request.user, report_type='delivery',
            quantity=q, is_final=1 if p.status == 'delivered' else 0,
            status='pending' if C.RELIEF_REQUIRE_DELIVERY_VERIFICATION else 'approved',
            notes=note or None)
    elif action == 'fail' and p.status in ('pledged', 'collected'):
        p.status = 'failed'
        p.failed_at = now
        ReliefPledgeReports.objects.create(
            pledge=p, reporter=request.user, report_type='failed_delivery',
            quantity=float(p.quantity_collected or p.quantity_pledged or 0),
            is_final=1, status='approved', notes=note or 'Failed delivery')
    else:
        messages.error(request, 'Action not allowed for this pledge.')
        return redirect('relief_tasks')
    p.save()
    _notify(p.donor, C.NOTIFICATION_TYPES['STATUS_UPDATED'],
            'Relief update',
            f'Your relief pledge was updated to {p.status}.',
            relief_pledge_id=p.id)
    messages.success(request, f'Pledge updated to {p.status}.')
    return redirect('relief_tasks')


@login_required
@role_required('donor')
def relief_report(request, pledge_id):
    p = get_object_or_404(ReliefPledges, id=pledge_id, donor=request.user)
    if request.method == 'POST':
        ReliefPledgeReports.objects.create(
            pledge=p, reporter=request.user,
            report_type=request.POST.get('report_type') or 'problem',
            quantity=float(request.POST['quantity']) if request.POST.get('quantity') else None,
            is_final=1 if request.POST.get('is_final') else 0,
            status='pending',
            notes=(request.POST.get('notes') or '')[:1000] or None)
        messages.success(request, 'Report submitted for review.')
        return redirect('my_relief_pledges')
    return render(request, 'relief/report.html', {'p': p,
        'types': C.RELIEF['REPORT_TYPES']})


# ================================================================ ADMIN

@login_required
@admin_required
def admin_users(request):
    qs = User.objects.filter(is_deleted=0)
    q = request.GET.get('q', '').strip()
    role = request.GET.get('role', '')
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(email__icontains=q))
    if role in C.USER_ROLES.values():
        qs = qs.filter(role=role)
    from django.core.paginator import Paginator
    page = Paginator(qs.order_by('-created_at'), 20).get_page(request.GET.get('page'))
    return render(request, 'admin/users.html', {
        'page_obj': page, 'q': q, 'role': role,
        'roles': C.USER_ROLES.values(),
    })


@login_required
@admin_required
def admin_user_detail(request, user_id):
    target = get_object_or_404(User, id=user_id)
    donations = DonationRequests.objects.filter(Q(donor=target) | Q(volunteer=target), is_deleted=0).order_by('-created_at')[:10]
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ban':
            target.is_banned = not target.is_banned
            target.save()
            _audit(request.user, 'user_ban_toggle', metadata={'target': target.id, 'banned': target.is_banned})
        elif action == 'role' and request.POST.get('role') in C.USER_ROLES.values():
            target.role = request.POST['role']
            target.save()
            _audit(request.user, 'user_role_change', metadata={'target': target.id, 'role': target.role})
        elif action == 'verify':
            target.email_verified = not target.email_verified
            target.save()
        messages.success(request, 'User updated.')
        return redirect('admin_user_detail', user_id=target.id)
    return render(request, 'admin/user_detail.html', {'target': target, 'donations': donations})


@login_required
@admin_required
def admin_donations(request):
    qs = DonationRequests.objects.filter(is_deleted=0).select_related('donor', 'volunteer')
    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)
    from django.core.paginator import Paginator
    page = Paginator(qs.order_by('-created_at'), 20).get_page(request.GET.get('page'))
    return render(request, 'admin/donations.html', {
        'page_obj': page, 'status': status, 'statuses': C.DONATION_STATUS.values(),
    })


@login_required
@admin_required
def admin_volunteers_teams(request):
    teams = Teams.objects.all().annotate(members=Count('teammembers')).order_by('-created_at')
    volunteers = User.objects.filter(role='volunteer', is_deleted=0).annotate(
        pickups=Count('donationrequests_volunteer_set', filter=Q(donationrequests_volunteer_set__status='completed')))
    return render(request, 'admin/volunteers_teams.html', {
        'teams': teams, 'volunteers': volunteers[:50],
    })


@login_required
@admin_required
def admin_live_operations(request):
    active = DonationRequests.objects.filter(
        is_deleted=0, status__in=['accepted', 'scheduled', 'on_the_way', 'picked_up']
    ).select_related('donor', 'volunteer').order_by('-updated_at')[:30]
    return render(request, 'admin/live_operations.html', {'active': active})


@login_required
@admin_required
def admin_attention_center(request):
    pending_reports = Reports.objects.filter(status='pending').select_related('reporter', 'reported_user').order_by('-created_at')[:20]
    pending_tickets = SupportTickets.objects.filter(status__in=['open', 'in_progress']).order_by('-last_message_at')[:20]
    pending_relief_reports = ReliefPledgeReports.objects.filter(status='pending').select_related('pledge').order_by('-created_at')[:20]
    return render(request, 'admin/attention_center.html', {
        'pending_reports': pending_reports, 'pending_tickets': pending_tickets,
        'pending_relief_reports': pending_relief_reports,
    })


@login_required
@admin_required
def admin_reports(request):
    status = request.GET.get('status', '')
    qs = Reports.objects.select_related('reporter', 'reported_user', 'reported_donation').order_by('-created_at')
    if status:
        qs = qs.filter(status=status)
    from django.core.paginator import Paginator
    page = Paginator(qs, 20).get_page(request.GET.get('page'))
    return render(request, 'admin/reports.html', {
        'page_obj': page, 'status': status, 'statuses': C.REPORT_STATUS.values(),
    })


@login_required
@admin_required
def admin_report_action(request, report_id):
    r = get_object_or_404(Reports, id=report_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'resolve':
            r.status = 'resolved'
            r.resolved_by = request.user
            r.resolved_at = timezone.now()
            r.resolution_notes = request.POST.get('notes', '')[:2000] or None
            if r.reported_user_id:
                _notify(r.reported_user, C.NOTIFICATION_TYPES['REPORT_FILED'],
                        'Report resolved', 'A report about you was reviewed and resolved.')
        elif action == 'dismiss':
            r.status = 'dismissed'
            r.resolved_by = request.user
            r.resolved_at = timezone.now()
            r.resolution_notes = request.POST.get('notes', '')[:2000] or None
        r.save()
        _audit(request.user, 'report_' + r.status, metadata={'report_id': r.id})
        messages.success(request, 'Report updated.')
    return redirect('admin_reports')


@login_required
@admin_required
def admin_support(request):
    qs = SupportTickets.objects.select_related('user', 'assigned_admin').order_by('-last_message_at')
    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)
    return render(request, 'admin/support.html', {
        'tickets': qs[:50], 'statuses': C.SUPPORT_TICKET_STATUSES,
        'status': status,
    })


@login_required
@admin_required
def admin_support_thread(request, ticket_id):
    t = get_object_or_404(SupportTickets.objects.select_related('user', 'assigned_admin'), id=ticket_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'status':
            new = request.POST.get('status')
            if new in C.SUPPORT_TICKET_STATUSES:
                t.status = new
                t.resolved_at = timezone.now() if new == 'resolved' else t.resolved_at
                t.closed_at = timezone.now() if new == 'closed' else t.closed_at
                t.save()
                messages.success(request, 'Status updated.')
        elif action == 'priority':
            if request.POST.get('priority') in C.SUPPORT_PRIORITIES:
                t.priority = request.POST['priority']
                t.save()
                messages.success(request, 'Priority updated.')
        else:
            msg = (request.POST.get('message') or '').strip()
            if msg:
                SupportMessages.objects.create(
                    ticket=t, sender=request.user, sender_role='admin',
                    message=msg[:5000],
                    is_internal=1 if request.POST.get('internal') else 0)
                t.last_message_at = timezone.now()
                t.admin_unread = 0
                t.user_unread = (t.user_unread or 0) + 1
                if t.status == 'open':
                    t.status = 'in_progress'
                t.save()
            return redirect('admin_support_thread', ticket_id=t.id)
    msgs = SupportMessages.objects.filter(ticket=t).select_related('sender').order_by('created_at')
    t.admin_unread = 0
    t.save()
    return render(request, 'admin/support_thread.html', {'t': t, 'msgs': msgs})


@login_required
@admin_required
def admin_analytics(request):
    stats = {
        'users': User.objects.filter(is_deleted=0).count(),
        'donations': DonationRequests.objects.filter(is_deleted=0).count(),
        'completed': DonationRequests.objects.filter(is_deleted=0, status='completed').count(),
        'volunteers': User.objects.filter(role='volunteer', is_deleted=0).count(),
        'teams': Teams.objects.count(),
        'incidents': DisasterIncidents.objects.count(),
        'relief_requests': ReliefRequests.objects.count(),
        'open_tickets': SupportTickets.objects.filter(status__in=['open', 'in_progress']).count(),
    }
    by_cat = (DonationRequests.objects.filter(is_deleted=0)
              .values('category').annotate(n=Count('id'), qty=Sum('quantity')))
    by_status = (DonationRequests.objects.filter(is_deleted=0)
                 .values('status').annotate(n=Count('id')))
    monthly = (DonationRequests.objects.filter(is_deleted=0)
               .extra(select={'m': "DATE_FORMAT(created_at, '%%Y-%%m')"})
               .values('m').annotate(n=Count('id')).order_by('m'))
    top_donors = public_top_donors(10)
    return render(request, 'admin/analytics.html', {
        'stats': stats, 'by_cat': list(by_cat), 'by_status': list(by_status),
        'monthly': list(monthly), 'top_donors': top_donors,
    })


def public_top_donors(limit=10):
    from ..services import public_data
    return public_data.get_public_donor_leaderboard(limit)


@login_required
@admin_required
def admin_audit_logs(request):
    qs = AuditLogs.objects.select_related('user').order_by('-created_at')
    action = request.GET.get('action', '')
    if action:
        qs = qs.filter(action__icontains=action)
    from django.core.paginator import Paginator
    page = Paginator(qs, 30).get_page(request.GET.get('page'))
    return render(request, 'admin/audit_logs.html', {'page_obj': page, 'action': action})


@login_required
@admin_required
def admin_notifications(request):
    qs = Notifications.objects.filter(user=request.user).order_by('-created_at')
    if request.method == 'POST':
        Notifications.objects.filter(user=request.user, is_read=0).update(is_read=1)
        return redirect('admin_notifications')
    from django.core.paginator import Paginator
    page = Paginator(qs, 20).get_page(request.GET.get('page'))
    return render(request, 'admin/notifications.html', {'page_obj': page})


@login_required
@admin_required
def admin_settings(request):
    if request.method == 'POST':
        key = (request.POST.get('setting_key') or '').strip()[:100]
        value = request.POST.get('setting_value') or ''
        if key:
            AdminSettings.objects.update_or_create(setting_key=key, defaults={'setting_value': value})
            messages.success(request, 'Setting saved.')
        return redirect('admin_settings')
    return render(request, 'admin/settings.html', {
        'settings': AdminSettings.objects.all().order_by('setting_key'),
    })


# ---- Relief admin ----

@login_required
@admin_required
def admin_relief(request):
    requests_qs = ReliefRequests.objects.select_related('incident').order_by('-created_at')[:50]
    incidents = DisasterIncidents.objects.order_by('-created_at')[:50]
    return render(request, 'admin/relief.html', {
        'requests': requests_qs, 'incidents': incidents,
        'request_statuses': C.RELIEF['REQUEST_STATUS'].values(),
        'incident_statuses': C.RELIEF['INCIDENT_STATUS'].values(),
        'districts': sorted(set(C.BD_DISTRICTS.values())),
    })


@login_required
@admin_required
def admin_relief_request_action(request, request_id):
    rr = get_object_or_404(ReliefRequests.objects.select_related('incident'), id=request_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            rr.status = 'approved'
            rr.approved_by = request.user
            rr.approved_at = timezone.now()
            rr.review_notes = request.POST.get('notes', '')[:1000] or None
        elif action == 'reject':
            rr.status = 'rejected'
            rr.review_notes = request.POST.get('notes', '')[:1000] or None
        elif action == 'close':
            rr.status = 'completed'
            rr.closed_at = timezone.now()
        rr.save()
        _audit(request.user, f'relief_request_{action}', metadata={'request_id': rr.id})
        messages.success(request, 'Request updated.')
    return redirect('admin_relief')


@login_required
@admin_required
def admin_relief_report_action(request, report_id):
    rep = get_object_or_404(ReliefPledgeReports.objects.select_related('pledge'), id=report_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            rep.status = 'approved'
            rep.reviewed_by = request.user
            rep.reviewed_at = timezone.now()
            rep.review_notes = request.POST.get('notes', '')[:1000] or None
            p = rep.pledge
            if rep.report_type == 'delivery' and rep.verified_quantity is not None:
                p.quantity_pending_verification = max(
                    0.0, float(p.quantity_pending_verification or 0) - float(rep.verified_quantity))
                if p.quantity_pending_verification <= 0:
                    p.status = 'delivered'
                    p.save()
        elif action == 'reject':
            rep.status = 'rejected'
            rep.reviewed_by = request.user
            rep.reviewed_at = timezone.now()
            rep.review_notes = request.POST.get('notes', '')[:1000] or None
        rep.save()
        messages.success(request, 'Report updated.')
    return redirect('admin_attention_center')


@login_required
@admin_required
def admin_incident_create(request):
    if request.method == 'POST':
        DisasterIncidents.objects.create(
            title=(request.POST.get('title') or '')[:200],
            description=request.POST.get('description') or None,
            disaster_type=request.POST.get('disaster_type') or 'other',
            severity=request.POST.get('severity') or 'moderate',
            priority=request.POST.get('priority') or 'normal',
            district=(request.POST.get('district') or '')[:100],
            affected_area=(request.POST.get('affected_area') or '')[:255] or None,
            address=(request.POST.get('address') or '')[:255] or None,
            status='verified',
            source_type='admin_entry',
            verification_status='verified',
            verified_by=request.user,
            verified_at=timezone.now(),
            reported_by=request.user,
        )
        messages.success(request, 'Incident created.')
        return redirect('admin_relief')
    return render(request, 'admin/incident_form.html', {
        'types': C.RELIEF['DISASTER_TYPES'], 'severities': C.RELIEF['SEVERITIES'],
        'priorities': C.RELIEF['PRIORITIES'], 'districts': sorted(set(C.BD_DISTRICTS.values())),
    })


@login_required
@admin_required
def admin_operations(request):
    incidents = DisasterIncidents.objects.order_by('-created_at')[:30]
    reqs = ReliefRequests.objects.select_related('incident').order_by('-created_at')[:30]
    pledges = ReliefPledges.objects.select_related('relief_request_item__relief_request').order_by('-created_at')[:30]
    return render(request, 'admin/operations.html', {
        'incidents': incidents, 'requests': reqs, 'pledges': pledges,
    })


@login_required
@admin_required
def admin_alerts(request):
    alerts = DisasterAlerts.objects.select_related('incident').order_by('-created_at')[:30]
    if request.method == 'POST':
        action = request.POST.get('action')
        alert = get_object_or_404(DisasterAlerts, id=request.POST.get('alert_id'))
        if action == 'resolve':
            alert.status = 'resolved'
            alert.resolved_at = timezone.now()
        elif action == 'cancel':
            alert.status = 'cancelled'
            alert.cancelled_at = timezone.now()
            alert.cancelled_by = request.user
            alert.cancel_reason = request.POST.get('reason', '')[:500] or None
        alert.version += 1
        alert.save()
        messages.success(request, 'Alert updated.')
        return redirect('admin_alerts')
    return render(request, 'admin/alerts.html', {'alerts': alerts})


# ================================================================ PUBLIC volunteer profile

@login_required
def volunteer_public_profile(request, user_id):
    target = get_object_or_404(User, id=user_id, role='volunteer')
    vp = VolunteerProfiles.objects.filter(user=target).first()
    team = TeamMembers.objects.filter(user=target).select_related('team').first()
    ratings = Ratings.objects.filter(rated_user=target).select_related('rated_by').order_by('-created_at')[:10]
    avg = ratings.aggregate(a=Avg('stars'))['a']
    return render(request, 'volunteer_profile.html', {
        'target': target, 'vp': vp, 'team': team, 'ratings': ratings,
        'avg_rating': round(float(avg), 1) if avg else None,
    })
