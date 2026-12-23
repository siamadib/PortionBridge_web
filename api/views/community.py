"""
Volunteer dashboard & discovery, profiles, teams, leaderboard, achievements,
notifications, real-time chat REST fallback, and support tickets.
Matched to the exact live XAMPP MySQL `portionbridge` schema.
"""
from django.views.decorators.csrf import csrf_exempt
from api import db
from api.response import ok, created, fail, parse_json_body
from api.auth_utils import require_auth, require_roles, hash_password, verify_password
from realtime.emitter import push_donation_event


@require_roles("volunteer")
def volunteer_dashboard(request):
    uid = request.pb_user["id"]
    stats = db.query_one(
        """
        SELECT
          SUM(CASE WHEN status IN ('accepted','scheduled','on_the_way','picked_up') THEN 1 ELSE 0 END) AS active_missions,
          SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_missions,
          COALESCE(SUM(CASE WHEN category = 'food' AND status = 'completed' THEN quantity ELSE 0 END), 0) AS meals_delivered,
          COALESCE(SUM(CASE WHEN category = 'clothes' AND status = 'completed' THEN quantity ELSE 0 END), 0) AS clothes_delivered
        FROM donation_requests
        WHERE volunteer_id = %s AND is_deleted = 0
        """,
        [uid],
    ) or {}
    pending_count = db.query_scalar(
        "SELECT COUNT(*) FROM donation_requests WHERE status = 'pending' AND is_deleted = 0",
        default=0,
    )
    avg_rating = db.query_scalar("SELECT COALESCE(AVG(stars), 0) FROM ratings WHERE rated_user = %s", [uid], 0)
    active = db.query_all(
        """
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, d.scheduled_at, u.name AS donor_name, u.phone AS donor_phone
        FROM donation_requests d
        JOIN users u ON u.id = d.donor_id
        WHERE d.volunteer_id = %s AND d.is_deleted = 0 AND d.status IN ('accepted','scheduled','on_the_way','picked_up')
        ORDER BY d.updated_at DESC
        LIMIT 5
        """,
        [uid],
    )
    nearby = db.query_all(
        """
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, u.name AS donor_name
        FROM donation_requests d
        JOIN users u ON u.id = d.donor_id
        WHERE d.status = 'pending' AND d.is_deleted = 0
        ORDER BY d.created_at DESC
        LIMIT 5
        """
    )
    return ok(
        data={
            "stats": {**stats, "pending_opportunities": int(pending_count), "avg_rating": round(float(avg_rating or 0), 1)},
            "activeMissions": active,
            "nearbyOpportunities": nearby,
        }
    )


@require_roles("volunteer")
def volunteer_assignments(request):
    uid = request.pb_user["id"]
    status_filter = request.GET.get("status")
    where = ["d.volunteer_id = %s", "d.is_deleted = 0"]
    params = [uid]
    if status_filter == "active":
        where.append("d.status IN ('accepted','scheduled','on_the_way','picked_up')")
    elif status_filter:
        where.append("d.status = %s")
        params.append(status_filter)
    rows = db.query_all(
        f"""
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, d.scheduled_at, d.accepted_at, d.completed_at,
               u.name AS donor_name, u.phone AS donor_phone
        FROM donation_requests d
        JOIN users u ON u.id = d.donor_id
        WHERE {' AND '.join(where)}
        ORDER BY d.updated_at DESC
        """,
        params,
    )
    return ok(data=rows)


@require_auth
def volunteer_discovery(request):
    area = (request.GET.get("area") or "").strip()
    vehicle = (request.GET.get("vehicle") or "").strip()
    where = ["u.role = 'volunteer'", "u.is_banned = 0", "u.is_deleted = 0"]
    params = []
    if area:
        where.append("(u.address LIKE %s OR vp.base_address LIKE %s)")
        params.extend([f"%{area}%", f"%{area}%"])
    if vehicle:
        where.append("vp.vehicle_type = %s")
        params.append(vehicle)
    rows = db.query_all(
        f"""
        SELECT u.id, u.name, COALESCE(vp.base_address, u.address) AS area,
               COALESCE(u.profile_photo, u.profile_picture) AS profile_photo,
               vp.bio, COALESCE(vp.vehicle_type, 'none') AS vehicle_type,
               COALESCE(vp.is_online, 0) AS is_online,
               COUNT(DISTINCT CASE WHEN d.status = 'completed' THEN d.id END) AS completed_missions,
               COALESCE(AVG(r.stars), 0) AS avg_rating
        FROM users u
        LEFT JOIN volunteer_profiles vp ON vp.user_id = u.id
        LEFT JOIN donation_requests d ON d.volunteer_id = u.id AND d.is_deleted = 0
        LEFT JOIN ratings r ON r.rated_user = u.id
        WHERE {' AND '.join(where)}
        GROUP BY u.id, u.name, vp.base_address, u.address, u.profile_photo, u.profile_picture, vp.bio, vp.vehicle_type, vp.is_online
        ORDER BY is_online DESC, completed_missions DESC
        LIMIT 50
        """,
        params,
    )
    return ok(data=rows)


@csrf_exempt
@require_auth
def profile_view(request, user_id=None):
    target_id = user_id or request.pb_user["id"]
    if request.method == "GET":
        u = db.query_one(
            """
            SELECT id, name, email, role, phone, address, address AS area,
                   COALESCE(profile_photo, profile_picture) AS profile_photo,
                   email_verified AS is_verified,
                   CASE WHEN show_on_leaderboard = 0 THEN 1 ELSE 0 END AS leaderboard_opt_out,
                   created_at
            FROM users WHERE id = %s AND is_deleted = 0 LIMIT 1
            """,
            [target_id],
        )
        if not u:
            return fail("User not found.", status=404)
        vp = None
        if u["role"] == "volunteer":
            vp = db.query_one("SELECT * FROM volunteer_profiles WHERE user_id = %s", [target_id])
            if vp:
                u["bio"] = vp.get("bio") or ""
        ratings = db.query_all(
            """
            SELECT r.id, r.stars AS rating, r.comment, r.created_at, ru.name AS rater_name
            FROM ratings r JOIN users ru ON ru.id = r.rated_by
            WHERE r.rated_user = %s ORDER BY r.created_at DESC LIMIT 10
            """,
            [target_id],
        )
        return ok(data={"user": u, "volunteer_profile": vp, "ratings": ratings})

    if request.method in ("PATCH", "PUT"):
        body = parse_json_body(request)
        fields, params = [], []
        if "name" in body and body["name"]:
            fields.append("name = %s"); params.append(body["name"].strip())
        if "phone" in body:
            fields.append("phone = %s"); params.append((body["phone"] or "").strip() or None)
        if "area" in body or "address" in body:
            fields.append("address = %s"); params.append((body.get("address") or body.get("area") or "").strip() or None)
        if "profile_photo" in body:
            photo_val = body["profile_photo"] or None
            fields.append("profile_photo = %s"); params.append(photo_val)
            fields.append("profile_picture = %s"); params.append(photo_val)
        if "show_on_leaderboard" in body:
            fields.append("show_on_leaderboard = %s"); params.append(1 if body["show_on_leaderboard"] else 0)
        if fields:
            params.append(request.pb_user["id"])
            db.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = %s", params)
        if request.pb_user["role"] == "volunteer" and ("bio" in body or "vehicle_type" in body):
            try:
                if "bio" in body:
                    db.execute("UPDATE volunteer_profiles SET bio = %s WHERE user_id = %s", [body["bio"], request.pb_user["id"]])
                if "vehicle_type" in body:
                    db.execute("UPDATE volunteer_profiles SET vehicle_type = %s WHERE user_id = %s", [body["vehicle_type"], request.pb_user["id"]])
            except Exception:
                pass
        u = db.query_one(
            """
            SELECT id, name, email, role, phone, address, address AS area,
                   COALESCE(profile_photo, profile_picture) AS profile_photo,
                   CASE WHEN show_on_leaderboard = 0 THEN 1 ELSE 0 END AS leaderboard_opt_out
            FROM users WHERE id = %s
            """,
            [request.pb_user["id"]],
        )
        return ok(data={"user": u}, message="Profile updated successfully")
    return fail("Method not allowed", status=405)


@csrf_exempt
@require_auth
def change_password(request):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    body = parse_json_body(request)
    current = body.get("current_password") or ""
    new_pw = body.get("new_password") or ""
    if len(new_pw) < 6:
        return fail("New password must be at least 6 characters.", status=400)
    row = db.query_one("SELECT password FROM users WHERE id = %s", [request.pb_user["id"]])
    if not row or not verify_password(current, row["password"]):
        return fail("Current password is incorrect.", status=400)
    db.execute("UPDATE users SET password = %s WHERE id = %s", [hash_password(new_pw), request.pb_user["id"]])
    return ok(message="Password updated successfully")


@csrf_exempt
@require_auth
def notifications_list(request):
    uid = request.pb_user["id"]
    rows = db.query_all(
        "SELECT * FROM notifications WHERE user_id = %s ORDER BY created_at DESC LIMIT 50",
        [uid],
    )
    return ok(data=rows)


@require_auth
def notifications_unread_count(request):
    cnt = db.query_scalar(
        "SELECT COUNT(*) FROM notifications WHERE user_id = %s AND is_read = 0",
        [request.pb_user["id"]],
        0,
    )
    return ok(data={"count": int(cnt), "unreadCount": int(cnt)})


@csrf_exempt
@require_auth
def notification_mark_read(request, notification_id=None):
    uid = request.pb_user["id"]
    if notification_id:
        db.execute("UPDATE notifications SET is_read = 1 WHERE id = %s AND user_id = %s", [notification_id, uid])
    else:
        db.execute("UPDATE notifications SET is_read = 1 WHERE user_id = %s", [uid])
    return ok(message="Marked as read")


@require_auth
def chat_threads(request):
    uid = request.pb_user["id"]
    rows = db.query_all(
        """
        SELECT d.id AS donation_id, d.title, d.status, d.category,
               donor.name AS donor_name, vol.name AS volunteer_name,
               (SELECT message FROM chat_messages cm WHERE cm.donation_request_id = d.id ORDER BY cm.created_at DESC LIMIT 1) AS last_message,
               (SELECT created_at FROM chat_messages cm WHERE cm.donation_request_id = d.id ORDER BY cm.created_at DESC LIMIT 1) AS last_message_at,
               (SELECT COUNT(*) FROM chat_messages cm WHERE cm.donation_request_id = d.id AND cm.sender_id <> %s AND cm.is_read = 0) AS unread_count
        FROM donation_requests d
        JOIN users donor ON donor.id = d.donor_id
        LEFT JOIN users vol ON vol.id = d.volunteer_id
        WHERE (d.donor_id = %s OR d.volunteer_id = %s) AND d.volunteer_id IS NOT NULL AND d.is_deleted = 0
        ORDER BY COALESCE(last_message_at, d.updated_at) DESC
        """,
        [uid, uid, uid],
    )
    return ok(data=rows)


@require_auth
def chat_unread_count(request):
    uid = request.pb_user["id"]
    cnt = db.query_scalar(
        """
        SELECT COUNT(*) FROM chat_messages cm
        JOIN donation_requests d ON d.id = cm.donation_request_id
        WHERE cm.sender_id <> %s AND cm.is_read = 0 AND (d.donor_id = %s OR d.volunteer_id = %s)
        """,
        [uid, uid, uid],
        0,
    )
    return ok(data={"count": int(cnt), "unreadCount": int(cnt)})


@csrf_exempt
@require_auth
def chat_messages(request, donation_id):
    uid = request.pb_user["id"]
    if request.method == "POST":
        body = parse_json_body(request)
        text = (body.get("message") or "").strip()
        if not text:
            return fail("Message cannot be empty.", status=400)
        mid, _ = db.execute(
            "INSERT INTO chat_messages (donation_request_id, sender_id, message, is_read) VALUES (%s, %s, %s, 0)",
            [donation_id, uid, text],
        )
        saved = db.query_one(
            """
            SELECT cm.id, cm.donation_request_id AS donation_id, cm.sender_id, cm.message, cm.is_read, cm.created_at,
                   u.name AS sender_name, u.role AS sender_role,
                   COALESCE(u.profile_photo, u.profile_picture) AS sender_photo
            FROM chat_messages cm JOIN users u ON u.id = cm.sender_id
            WHERE cm.id = %s
            """,
            [mid],
        )
        push_donation_event(int(donation_id), "new_message", saved)
        return created(data=saved, message="Message sent")

    db.execute(
        "UPDATE chat_messages SET is_read = 1 WHERE donation_request_id = %s AND sender_id <> %s",
        [donation_id, uid],
    )
    rows = db.query_all(
        """
        SELECT cm.id, cm.donation_request_id AS donation_id, cm.sender_id, cm.message, cm.is_read, cm.created_at,
               u.name AS sender_name, u.role AS sender_role,
               COALESCE(u.profile_photo, u.profile_picture) AS sender_photo
        FROM chat_messages cm
        JOIN users u ON u.id = cm.sender_id
        WHERE cm.donation_request_id = %s
        ORDER BY cm.created_at ASC
        """,
        [donation_id],
    )
    return ok(data=rows)


@csrf_exempt
@require_auth
def teams_collection(request):
    uid = request.pb_user["id"]
    if request.method == "GET":
        rows = db.query_all(
            """
            SELECT t.*, t.base_address AS area, u.name AS leader_name,
                   (SELECT COUNT(*) FROM team_members tm WHERE tm.team_id = t.id) AS member_count
            FROM teams t
            LEFT JOIN users u ON u.id = t.leader_id
            ORDER BY t.created_at DESC
            """
        )
        return ok(data=rows)
    if request.method == "POST":
        body = parse_json_body(request)
        name = (body.get("name") or "").strip()
        if not name:
            return fail("Team name is required.", status=400)
        with db.atomic():
            tid, _ = db.execute(
                "INSERT INTO teams (name, description, base_address, leader_id) VALUES (%s, %s, %s, %s)",
                [name, body.get("description") or "", body.get("area") or "Dhaka", uid],
            )
            db.execute(
                "INSERT INTO team_members (team_id, user_id, role) VALUES (%s, %s, 'leader')",
                [tid, uid],
            )
        team = db.query_one("SELECT *, base_address AS area FROM teams WHERE id = %s", [tid])
        return created(data=team, message="Team created successfully")
    return fail("Method not allowed", status=405)


@require_auth
def my_team(request):
    uid = request.pb_user["id"]
    membership = db.query_one(
        """
        SELECT t.*, t.base_address AS area, tm.role AS my_role
        FROM team_members tm
        JOIN teams t ON t.id = tm.team_id
        WHERE tm.user_id = %s
        LIMIT 1
        """,
        [uid],
    )
    if not membership:
        return ok(data=None)
    members = db.query_all(
        """
        SELECT tm.id, tm.role, tm.joined_at, u.id AS user_id, u.name, u.email,
               u.address AS area, COALESCE(u.profile_photo, u.profile_picture) AS profile_photo
        FROM team_members tm JOIN users u ON u.id = tm.user_id
        WHERE tm.team_id = %s
        ORDER BY FIELD(tm.role, 'leader', 'member'), tm.joined_at ASC
        """,
        [membership["id"]],
    )
    membership["members"] = members
    return ok(data=membership)


@csrf_exempt
@require_auth
def team_join(request, team_id):
    uid = request.pb_user["id"]
    existing = db.query_one("SELECT id FROM team_members WHERE user_id = %s LIMIT 1", [uid])
    if existing:
        return fail("You are already a member of a team.", status=400)
    db.execute(
        "INSERT INTO team_join_requests (team_id, user_id, status) VALUES (%s, %s, 'pending')",
        [team_id, uid],
    )
    return created(message="Join request sent")


@csrf_exempt
@require_auth
def leave_team(request):
    uid = request.pb_user["id"]
    db.execute("DELETE FROM team_members WHERE user_id = %s", [uid])
    return ok(message="You left the team")


@require_auth
def leaderboard_view(request):
    from .common import public_leaderboard
    return public_leaderboard(request)


@require_auth
def achievements_view(request):
    uid = request.pb_user["id"]
    try:
        rows = db.query_all(
            """
            SELECT ad.*, ua.earned_at
            FROM achievement_definitions ad
            LEFT JOIN user_achievements ua ON ua.achievement_id = ad.id AND ua.user_id = %s
            ORDER BY ad.id ASC
            """,
            [uid],
        )
    except Exception:
        rows = []
    return ok(data=rows)


@csrf_exempt
@require_auth
def support_tickets(request):
    uid = request.pb_user["id"]
    if request.method == "GET":
        rows = db.query_all(
            "SELECT * FROM support_tickets WHERE user_id = %s ORDER BY created_at DESC",
            [uid],
        )
        return ok(data=rows)
    if request.method == "POST":
        body = parse_json_body(request)
        subject = (body.get("subject") or "").strip()
        message = (body.get("message") or "").strip()
        if not subject or not message:
            return fail("Subject and message are required.", status=400)
        cat = body.get("category") or "other"
        if cat not in ("account", "donation", "pickup", "technical", "safety", "feedback", "other"):
            cat = "other"
        with db.atomic():
            tid, _ = db.execute(
                """
                INSERT INTO support_tickets (user_id, subject, category, priority, status)
                VALUES (%s, %s, %s, 'normal', 'open')
                """,
                [uid, subject, cat],
            )
            db.execute(
                "INSERT INTO support_messages (ticket_id, sender_id, sender_role, message) VALUES (%s, %s, 'user', %s)",
                [tid, uid, message],
            )
        ticket = db.query_one("SELECT * FROM support_tickets WHERE id = %s", [tid])
        return created(data=ticket, message="Support ticket submitted")
    return fail("Method not allowed", status=405)


@csrf_exempt
@require_auth
def support_ticket_detail(request, ticket_id):
    uid = request.pb_user["id"]
    user = request.pb_user
    ticket = db.query_one("SELECT * FROM support_tickets WHERE id = %s LIMIT 1", [ticket_id])
    if not ticket:
        return fail("Ticket not found.", status=404)
    if ticket["user_id"] != uid and user["role"] != "admin":
        return fail("Access denied.", status=403)
    if request.method == "POST":
        body = parse_json_body(request)
        msg = (body.get("message") or "").strip()
        if not msg:
            return fail("Message cannot be empty.", status=400)
        srole = "admin" if user["role"] == "admin" else "user"
        db.execute(
            "INSERT INTO support_messages (ticket_id, sender_id, sender_role, message) VALUES (%s, %s, %s, %s)",
            [ticket_id, uid, srole, msg],
        )
        return created(message="Reply added")
    messages = db.query_all(
        """
        SELECT sm.*, u.name AS sender_name
        FROM support_messages sm JOIN users u ON u.id = sm.sender_id
        WHERE sm.ticket_id = %s ORDER BY sm.created_at ASC
        """,
        [ticket_id],
    )
    return ok(data={"ticket": ticket, "messages": messages})
