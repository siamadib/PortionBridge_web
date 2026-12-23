"""
Admin Oversight, Moderation, Live Operations, Announcements, Audit Logs & Support Inbox.
Matched to the exact live XAMPP MySQL `portionbridge` schema.
"""
from django.views.decorators.csrf import csrf_exempt
from api import db
from api.response import ok, created, fail, parse_json_body
from api.auth_utils import require_roles, log_audit
from realtime.emitter import push_notification


@require_roles("admin")
def admin_dashboard(request):
    kpis = {
        "totalUsers": int(db.query_scalar("SELECT COUNT(*) FROM users WHERE is_deleted = 0", default=0)),
        "totalDonors": int(db.query_scalar("SELECT COUNT(*) FROM users WHERE role = 'donor' AND is_deleted = 0", default=0)),
        "totalVolunteers": int(db.query_scalar("SELECT COUNT(*) FROM users WHERE role = 'volunteer' AND is_deleted = 0", default=0)),
        "totalDonations": int(db.query_scalar("SELECT COUNT(*) FROM donation_requests WHERE is_deleted = 0", default=0)),
        "pendingDonations": int(db.query_scalar("SELECT COUNT(*) FROM donation_requests WHERE status = 'pending' AND is_deleted = 0", default=0)),
        "activeDonations": int(db.query_scalar("SELECT COUNT(*) FROM donation_requests WHERE status IN ('accepted','scheduled','on_the_way','picked_up') AND is_deleted = 0", default=0)),
        "completedDonations": int(db.query_scalar("SELECT COUNT(*) FROM donation_requests WHERE status = 'completed' AND is_deleted = 0", default=0)),
        "openReports": int(db.query_scalar("SELECT COUNT(*) FROM reports WHERE status = 'pending'", default=0)),
        "openTickets": int(db.query_scalar("SELECT COUNT(*) FROM support_tickets WHERE status IN ('open','in_progress')", default=0)),
        "totalTeams": int(db.query_scalar("SELECT COUNT(*) FROM teams", default=0)),
    }
    recent_donations = db.query_all(
        """
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, d.created_at, u.name AS donor_name
        FROM donation_requests d JOIN users u ON u.id = d.donor_id
        WHERE d.is_deleted = 0
        ORDER BY d.created_at DESC LIMIT 8
        """
    )
    by_status = db.query_all(
        "SELECT status, COUNT(*) AS cnt FROM donation_requests WHERE is_deleted = 0 GROUP BY status"
    )
    return ok(data={"kpis": kpis, "recentDonations": recent_donations, "byStatus": by_status})


@require_roles("admin")
def admin_users(request):
    role = request.GET.get("role")
    search = (request.GET.get("search") or "").strip()
    where = ["is_deleted = 0"]
    params = []
    if role:
        where.append("role = %s")
        params.append(role)
    if search:
        where.append("(name LIKE %s OR email LIKE %s)")
        params.extend([f"%{search}%", f"%{search}%"])
    rows = db.query_all(
        f"""
        SELECT id, name, email, role, phone, address AS area,
               email_verified AS is_verified,
               CASE WHEN is_banned = 0 THEN 1 ELSE 0 END AS is_active,
               created_at
        FROM users
        WHERE {' AND '.join(where)}
        ORDER BY created_at DESC
        LIMIT 200
        """,
        params,
    )
    return ok(data=rows)


@csrf_exempt
@require_roles("admin")
def admin_user_status(request, user_id, action):
    is_banned = 1 if action == "disable" else 0
    db.execute("UPDATE users SET is_banned = %s WHERE id = %s", [is_banned, user_id])
    log_audit(request.pb_user["id"], f"user_{action}", "user", user_id)
    return ok(message=f"User {'disabled' if is_banned else 'enabled'} successfully")


@require_roles("admin")
def admin_donations(request):
    status = request.GET.get("status")
    where = ["d.is_deleted = 0"]
    params = []
    if status:
        where.append("d.status = %s")
        params.append(status)
    rows = db.query_all(
        f"""
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, d.created_at,
               u.name AS donor_name, v.name AS volunteer_name
        FROM donation_requests d
        JOIN users u ON u.id = d.donor_id
        LEFT JOIN users v ON v.id = d.volunteer_id
        WHERE {' AND '.join(where)}
        ORDER BY d.created_at DESC
        LIMIT 200
        """,
        params,
    )
    return ok(data=rows)


@require_roles("admin")
def admin_volunteers_teams(request):
    volunteers = db.query_all(
        """
        SELECT u.id, u.name, u.email, COALESCE(vp.base_address, u.address) AS area,
               CASE WHEN u.is_banned = 0 THEN 1 ELSE 0 END AS is_active,
               COALESCE(vp.vehicle_type, 'none') AS vehicle_type,
               COALESCE(vp.is_online, 0) AS is_online,
               COUNT(DISTINCT CASE WHEN d.status = 'completed' THEN d.id END) AS completed_missions
        FROM users u
        LEFT JOIN volunteer_profiles vp ON vp.user_id = u.id
        LEFT JOIN donation_requests d ON d.volunteer_id = u.id AND d.is_deleted = 0
        WHERE u.role = 'volunteer' AND u.is_deleted = 0
        GROUP BY u.id, u.name, u.email, vp.base_address, u.address, u.is_banned, vp.vehicle_type, vp.is_online
        ORDER BY completed_missions DESC
        """
    )
    teams = db.query_all(
        """
        SELECT t.*, u.name AS leader_name,
               (SELECT COUNT(*) FROM team_members tm WHERE tm.team_id = t.id) AS member_count
        FROM teams t LEFT JOIN users u ON u.id = t.leader_id
        ORDER BY t.created_at DESC
        """
    )
    return ok(data={"volunteers": volunteers, "teams": teams})


@require_roles("admin")
def admin_reports(request):
    rows = db.query_all(
        """
        SELECT r.*, r.details AS description,
               rep.name AS reporter_name, tar.name AS reported_user_name
        FROM reports r
        LEFT JOIN users rep ON rep.id = r.reporter_id
        LEFT JOIN users tar ON tar.id = r.reported_user_id
        ORDER BY r.created_at DESC
        """
    )
    return ok(data=rows)


@csrf_exempt
@require_roles("admin")
def admin_report_action(request, report_id, status):
    body = parse_json_body(request)
    db.execute(
        "UPDATE reports SET status = %s, resolution_notes = %s, resolved_by = %s, resolved_at = NOW() WHERE id = %s",
        [status, body.get("notes") or "", request.pb_user["id"], report_id],
    )
    log_audit(request.pb_user["id"], f"report_{status}", "report", report_id)
    return ok(message=f"Report marked as {status}")


@require_roles("admin")
def admin_audit_logs(request):
    rows = db.query_all(
        """
        SELECT al.id, al.action, al.ip_address, al.metadata, al.created_at,
               u.name AS user_name, u.email AS user_email
        FROM audit_logs al LEFT JOIN users u ON u.id = al.user_id
        ORDER BY al.created_at DESC LIMIT 200
        """
    )
    return ok(data=rows)


@csrf_exempt
@require_roles("admin")
def admin_announcements(request):
    if request.method == "POST":
        body = parse_json_body(request)
        title = (body.get("title") or "").strip()
        message = (body.get("message") or "").strip()
        target_role = (body.get("target_role") or "all").strip()
        if not title or not message:
            return fail("Title and message are required.", status=400)
        if target_role in ("donor", "volunteer", "admin"):
            users = db.query_all("SELECT id FROM users WHERE role = %s AND is_banned = 0 AND is_deleted = 0", [target_role])
        else:
            users = db.query_all("SELECT id FROM users WHERE is_banned = 0 AND is_deleted = 0")
        for u in users:
            nid, _ = db.execute(
                "INSERT INTO notifications (user_id, title, message, type, is_read) VALUES (%s, %s, %s, 'admin_announcement', 0)",
                [u["id"], title, message],
            )
            push_notification(u["id"], {"id": nid, "title": title, "message": message, "type": "admin_announcement", "is_read": False})
        return created(data={"sent_count": len(users)}, message=f"Announcement sent to {len(users)} users")
    rows = db.query_all(
        "SELECT * FROM notifications WHERE type = 'admin_announcement' ORDER BY created_at DESC LIMIT 50"
    )
    return ok(data=rows)


@require_roles("admin")
def admin_support_inbox(request):
    rows = db.query_all(
        """
        SELECT st.*, u.name AS user_name, u.email AS user_email, u.role AS user_role
        FROM support_tickets st JOIN users u ON u.id = st.user_id
        ORDER BY FIELD(st.status, 'open', 'in_progress', 'awaiting_user', 'resolved', 'closed'), st.created_at DESC
        """
    )
    return ok(data=rows)


@csrf_exempt
@require_roles("admin")
def admin_support_status(request, ticket_id):
    body = parse_json_body(request)
    status = body.get("status") or "in_progress"
    db.execute("UPDATE support_tickets SET status = %s WHERE id = %s", [status, ticket_id])
    return ok(message=f"Ticket status updated to {status}")


@require_roles("admin")
def admin_live_operations(request):
    active = db.query_all(
        """
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, d.scheduled_at,
               u.name AS donor_name, v.name AS volunteer_name
        FROM donation_requests d
        JOIN users u ON u.id = d.donor_id
        LEFT JOIN users v ON v.id = d.volunteer_id
        WHERE d.status IN ('pending','accepted','scheduled','on_the_way','picked_up')
          AND d.is_deleted = 0
        ORDER BY d.updated_at DESC
        """
    )
    return ok(data=active)
