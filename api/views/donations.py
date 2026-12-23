"""
Donations lifecycle, atomic locking (SELECT ... FOR UPDATE), history,
saved addresses, recurring donations, ratings, and reports.
Matched to the exact live XAMPP MySQL `portionbridge` schema.
"""
import datetime
from django.views.decorators.csrf import csrf_exempt
from api import db
from api.response import ok, created, fail, parse_json_body, get_pagination
from api.auth_utils import require_auth, require_roles
from realtime.emitter import push_notification, push_donation_event, push_public_stats
from .common import _compute_public_stats

VALID_UNITS = {"plate", "box", "packet", "piece", "kg", "gram", "liter"}


def _norm_unit(unit, category):
    u = str(unit or "").strip().lower()
    if u in ("meals", "meal"):
        return "plate"
    if u in ("items", "item"):
        return "piece"
    if u in VALID_UNITS:
        return u
    return "box" if category == "food" else "piece"


def _notify(user_id, title, message, notif_type="status_updated", related_id=None):
    try:
        nid, _ = db.execute(
            """
            INSERT INTO notifications (user_id, title, message, type, related_id, is_read)
            VALUES (%s, %s, %s, %s, %s, 0)
            """,
            [user_id, title, message, notif_type, related_id],
        )
        push_notification(
            user_id,
            {"id": nid, "title": title, "message": message, "type": notif_type, "related_id": related_id, "is_read": False},
        )
    except Exception:
        pass


def _record_status_history(donation_id, old_status, new_status, actor_id):
    try:
        db.execute(
            """
            INSERT INTO donation_status_history (donation_request_id, old_status, new_status, changed_by)
            VALUES (%s, %s, %s, %s)
            """,
            [donation_id, old_status, new_status, actor_id],
        )
    except Exception:
        pass


@csrf_exempt
@require_auth
def donations_collection(request):
    user = request.pb_user
    if request.method == "GET":
        page, limit, offset = get_pagination(request, default_limit=20)
        status = request.GET.get("status")
        category = request.GET.get("category")
        area = request.GET.get("area") or request.GET.get("location")
        search = (request.GET.get("search") or "").strip()

        where = ["d.is_deleted = 0"]
        params = []
        if status:
            where.append("d.status = %s")
            params.append(status)
        elif user["role"] == "volunteer" and request.GET.get("all") != "1":
            where.append("d.status = 'pending'")
        if category:
            where.append("d.category = %s")
            params.append(category)
        if area:
            where.append("d.pickup_location LIKE %s")
            params.append(f"%{area}%")
        if search:
            where.append("(d.title LIKE %s OR d.description LIKE %s OR d.pickup_location LIKE %s)")
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

        where_sql = " AND ".join(where)
        total = db.query_scalar(f"SELECT COUNT(*) FROM donation_requests d WHERE {where_sql}", params, 0)
        rows = db.query_all(
            f"""
            SELECT d.id, d.title, d.donor_id, d.volunteer_id, d.team_id, d.category,
                   d.quantity, d.quantity_unit AS unit, d.description,
                   d.pickup_location AS area, d.pickup_location AS pickup_address,
                   d.photo AS image_url, d.pickup_time, d.pickup_date, d.expiry_date AS expiry_time,
                   d.scheduled_at, d.accepted_at, d.completed_at, d.status, d.created_at, d.updated_at,
                   u.name AS donor_name, u.phone AS donor_phone,
                   COALESCE(u.profile_photo, u.profile_picture) AS donor_photo,
                   v.name AS volunteer_name
            FROM donation_requests d
            JOIN users u ON u.id = d.donor_id
            LEFT JOIN users v ON v.id = d.volunteer_id
            WHERE {where_sql}
            ORDER BY d.created_at DESC
            LIMIT %s OFFSET %s
            """,
            params + [limit, offset],
        )
        return ok(data=rows, meta={"page": page, "limit": limit, "total": int(total)})

    if request.method == "POST":
        if user["role"] != "donor":
            return fail("Only donors can create donation requests.", status=403)
        body = parse_json_body(request)
        title = (body.get("title") or "").strip()
        category = (body.get("category") or "food").strip().lower()
        if category not in ("food", "clothes"):
            category = "food"
        quantity = body.get("quantity")
        unit = _norm_unit(body.get("unit"), category)
        location = (body.get("pickup_address") or body.get("area") or body.get("zone") or "").strip()
        description = (body.get("description") or "").strip()
        photo = body.get("image_url") or body.get("photo") or None
        expiry = body.get("expiry_time") or None
        phone = (body.get("contact_phone") or user.get("phone") or "01700000000").strip()

        if not title or not location:
            return fail("Title and pickup area are required.", status=400)
        try:
            quantity = max(1, int(float(quantity or 1)))
        except (ValueError, TypeError):
            quantity = 1

        now = datetime.datetime.now()
        pickup_dt = now + datetime.timedelta(hours=2)

        did, _ = db.execute(
            """
            INSERT INTO donation_requests
              (donor_id, title, description, category, quantity, quantity_unit,
               pickup_location, photo, pickup_time, pickup_date, pickup_time_slot,
               expiry_date, contact_phone, status, is_deleted)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'afternoon', %s, %s, 'pending', 0)
            """,
            [user["id"], title, description, category, quantity, unit, location, photo, pickup_dt, pickup_dt.date(), expiry, phone],
        )
        _record_status_history(did, None, "pending", user["id"])
        push_public_stats(_compute_public_stats())
        row = db.query_one(
            "SELECT *, pickup_location AS area, quantity_unit AS unit, photo AS image_url FROM donation_requests WHERE id = %s",
            [did],
        )
        return created(data=row, message="Donation created successfully")

    return fail("Method not allowed", status=405)


@require_roles("donor")
def donor_history(request):
    user = request.pb_user
    page, limit, offset = get_pagination(request, default_limit=20)
    status = request.GET.get("status")
    where = ["d.donor_id = %s", "d.is_deleted = 0"]
    params = [user["id"]]
    if status:
        where.append("d.status = %s")
        params.append(status)
    where_sql = " AND ".join(where)
    total = db.query_scalar(f"SELECT COUNT(*) FROM donation_requests d WHERE {where_sql}", params, 0)
    rows = db.query_all(
        f"""
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, d.created_at, d.scheduled_at,
               d.volunteer_id, d.team_id, v.name AS volunteer_name, v.phone AS volunteer_phone
        FROM donation_requests d
        LEFT JOIN users v ON v.id = d.volunteer_id
        WHERE {where_sql}
        ORDER BY d.created_at DESC
        LIMIT %s OFFSET %s
        """,
        params + [limit, offset],
    )
    return ok(data=rows, meta={"page": page, "limit": limit, "total": int(total)})


@require_roles("donor")
def donor_history_summary(request):
    uid = request.pb_user["id"]
    summary = db.query_one(
        """
        SELECT
          COUNT(*) AS total,
          SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) AS pending,
          SUM(CASE WHEN status IN ('accepted','scheduled','on_the_way','picked_up') THEN 1 ELSE 0 END) AS active,
          SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed,
          SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
          COALESCE(SUM(CASE WHEN category = 'food' AND status = 'completed' THEN quantity ELSE 0 END), 0) AS meals_donated,
          COALESCE(SUM(CASE WHEN category = 'clothes' AND status = 'completed' THEN quantity ELSE 0 END), 0) AS clothes_donated
        FROM donation_requests
        WHERE donor_id = %s AND is_deleted = 0
        """,
        [uid],
    ) or {}
    return ok(data=summary)


@require_roles("volunteer")
def volunteer_history(request):
    uid = request.pb_user["id"]
    page, limit, offset = get_pagination(request, default_limit=20)
    status = request.GET.get("status")
    where = ["d.volunteer_id = %s", "d.is_deleted = 0"]
    params = [uid]
    if status:
        where.append("d.status = %s")
        params.append(status)
    where_sql = " AND ".join(where)
    total = db.query_scalar(f"SELECT COUNT(*) FROM donation_requests d WHERE {where_sql}", params, 0)
    rows = db.query_all(
        f"""
        SELECT d.id, d.title, d.category, d.quantity, d.quantity_unit AS unit,
               d.pickup_location AS area, d.status, d.scheduled_at, d.accepted_at, d.completed_at,
               u.name AS donor_name, u.phone AS donor_phone
        FROM donation_requests d
        JOIN users u ON u.id = d.donor_id
        WHERE {where_sql}
        ORDER BY d.updated_at DESC
        LIMIT %s OFFSET %s
        """,
        params + [limit, offset],
    )
    return ok(data=rows, meta={"page": page, "limit": limit, "total": int(total)})


@require_roles("volunteer")
def volunteer_history_summary(request):
    uid = request.pb_user["id"]
    summary = db.query_one(
        """
        SELECT
          COUNT(*) AS total,
          SUM(CASE WHEN status IN ('accepted','scheduled','on_the_way','picked_up') THEN 1 ELSE 0 END) AS active,
          SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed,
          COALESCE(SUM(CASE WHEN category = 'food' AND status = 'completed' THEN quantity ELSE 0 END), 0) AS meals_delivered,
          COALESCE(SUM(CASE WHEN category = 'clothes' AND status = 'completed' THEN quantity ELSE 0 END), 0) AS clothes_delivered
        FROM donation_requests
        WHERE volunteer_id = %s AND is_deleted = 0
        """,
        [uid],
    ) or {}
    return ok(data=summary)


@csrf_exempt
@require_auth
def donation_detail(request, donation_id):
    user = request.pb_user
    if request.method == "GET":
        row = db.query_one(
            """
            SELECT d.id, d.title, d.donor_id, d.volunteer_id, d.team_id, d.category,
                   d.quantity, d.quantity_unit AS unit, d.description,
                   d.pickup_location AS area, d.pickup_location AS pickup_address,
                   d.photo AS image_url, d.pickup_time, d.pickup_date, d.expiry_date AS expiry_time,
                   d.contact_phone, d.scheduled_at, d.accepted_at, d.completed_at,
                   d.status, d.created_at, d.updated_at,
                   u.name AS donor_name, u.email AS donor_email, u.phone AS donor_phone,
                   COALESCE(u.profile_photo, u.profile_picture) AS donor_photo,
                   v.name AS volunteer_name, v.phone AS volunteer_phone,
                   COALESCE(v.profile_photo, v.profile_picture) AS volunteer_photo
            FROM donation_requests d
            JOIN users u ON u.id = d.donor_id
            LEFT JOIN users v ON v.id = d.volunteer_id
            WHERE d.id = %s AND d.is_deleted = 0
            LIMIT 1
            """,
            [donation_id],
        )
        if not row:
            return fail("Donation not found.", status=404)
        return ok(data=row)

    if request.method == "PATCH":
        existing = db.query_one("SELECT * FROM donation_requests WHERE id = %s", [donation_id])
        if not existing:
            return fail("Donation not found.", status=404)
        if existing["donor_id"] != user["id"] and user["role"] != "admin":
            return fail("You can only edit your own donations.", status=403)
        body = parse_json_body(request)
        fields, params = [], []
        mapping = {"title": "title", "description": "description", "category": "category", "quantity": "quantity", "area": "pickup_location", "pickup_address": "pickup_location", "image_url": "photo"}
        for k, col in mapping.items():
            if k in body:
                fields.append(f"{col} = %s")
                params.append(body[k])
        if fields:
            params.append(donation_id)
            db.execute(f"UPDATE donation_requests SET {', '.join(fields)} WHERE id = %s", params)
        updated = db.query_one("SELECT *, pickup_location AS area, quantity_unit AS unit, photo AS image_url FROM donation_requests WHERE id = %s", [donation_id])
        return ok(data=updated, message="Donation updated")

    if request.method == "DELETE":
        existing = db.query_one("SELECT * FROM donation_requests WHERE id = %s", [donation_id])
        if not existing:
            return fail("Donation not found.", status=404)
        if existing["donor_id"] != user["id"] and user["role"] != "admin":
            return fail("You can only cancel your own donations.", status=403)
        old_status = existing["status"]
        db.execute("UPDATE donation_requests SET status = 'cancelled' WHERE id = %s", [donation_id])
        _record_status_history(donation_id, old_status, "cancelled", user["id"])
        push_donation_event(donation_id, "status_updated", {"donationId": donation_id, "status": "cancelled"})
        return ok(message="Donation cancelled")

    return fail("Method not allowed", status=405)


@require_auth
def donation_history_trail(request, donation_id):
    rows = db.query_all(
        """
        SELECT h.id, h.old_status, h.new_status, h.changed_at AS created_at,
               u.name AS actor_name, u.role AS actor_role
        FROM donation_status_history h
        LEFT JOIN users u ON u.id = h.changed_by
        WHERE h.donation_request_id = %s
        ORDER BY h.changed_at ASC
        """,
        [donation_id],
    )
    return ok(data=rows)


@csrf_exempt
@require_roles("volunteer")
def accept_donation(request, donation_id):
    """Atomic row-locked acceptance (SELECT ... FOR UPDATE) prevents race conditions."""
    user = request.pb_user
    with db.atomic():
        row = db.query_one("SELECT * FROM donation_requests WHERE id = %s FOR UPDATE", [donation_id])
        if not row:
            return fail("Donation not found.", status=404)
        if row["status"] != "pending":
            return fail("This donation has already been claimed by another volunteer.", status=409)
        db.execute(
            "UPDATE donation_requests SET status = 'accepted', volunteer_id = %s, accepted_at = NOW() WHERE id = %s",
            [user["id"], donation_id],
        )
        _record_status_history(donation_id, "pending", "accepted", user["id"])

    _notify(row["donor_id"], "Volunteer Accepted!", f"{user['name']} accepted your donation: {row['title']}", "donation_accepted", donation_id)
    push_donation_event(donation_id, "status_updated", {"donationId": donation_id, "status": "accepted", "volunteerName": user["name"]})
    return ok(data={"id": donation_id, "status": "accepted"}, message="Donation accepted successfully")


@csrf_exempt
@require_roles("volunteer")
def transition_donation(request, donation_id, new_status):
    user = request.pb_user
    body = parse_json_body(request)
    valid_transitions = {
        "scheduled": ("accepted", "scheduled"),
        "on_the_way": ("accepted", "scheduled"),
        "picked_up": ("accepted", "scheduled", "on_the_way"),
        "completed": ("accepted", "scheduled", "on_the_way", "picked_up"),
    }
    allowed_prev = valid_transitions.get(new_status)
    if not allowed_prev:
        return fail("Invalid status transition.", status=400)

    with db.atomic():
        row = db.query_one("SELECT * FROM donation_requests WHERE id = %s FOR UPDATE", [donation_id])
        if not row:
            return fail("Donation not found.", status=404)
        if row["status"] not in allowed_prev:
            return fail(f"Cannot transition from {row['status']} to {new_status}.", status=400)
        old_status = row["status"]
        if new_status == "scheduled" and body.get("scheduled_at"):
            db.execute("UPDATE donation_requests SET status = %s, scheduled_at = %s WHERE id = %s", [new_status, body["scheduled_at"], donation_id])
        elif new_status == "completed":
            db.execute("UPDATE donation_requests SET status = %s, completed_at = NOW() WHERE id = %s", [new_status, donation_id])
        else:
            db.execute("UPDATE donation_requests SET status = %s WHERE id = %s", [new_status, donation_id])
        _record_status_history(donation_id, old_status, new_status, user["id"])

    ntype = {
        "scheduled": "pickup_scheduled",
        "on_the_way": "volunteer_on_the_way",
        "completed": "pickup_completed",
    }.get(new_status, "status_updated")
    _notify(row["donor_id"], f"Status: {new_status.replace('_', ' ').title()}", f"{row['title']} is now {new_status.replace('_', ' ')}.", ntype, donation_id)
    push_donation_event(donation_id, "status_updated", {"donationId": donation_id, "status": new_status})
    if new_status == "completed":
        push_public_stats(_compute_public_stats())
    return ok(data={"id": donation_id, "status": new_status}, message=f"Donation marked as {new_status}")


@csrf_exempt
@require_auth
def saved_addresses(request, address_id=None):
    user = request.pb_user
    uid = user["id"]
    if request.method == "GET":
        rows = db.query_all(
            """
            SELECT id, label, custom_label, full_address AS address, area, district, division, is_default, created_at
            FROM saved_addresses WHERE user_id = %s ORDER BY is_default DESC, created_at DESC
            """,
            [uid],
        )
        return ok(data=rows)
    if request.method == "POST":
        body = parse_json_body(request)
        raw_label = (body.get("label") or "home").strip().lower()
        label = raw_label if raw_label in ("home", "office", "other", "custom") else "custom"
        custom_label = body.get("label") if label == "custom" else None
        address = (body.get("address") or body.get("full_address") or "").strip()
        area = (body.get("area") or "Dhaka").strip()
        if not address:
            return fail("Address is required.", status=400)
        is_default = 1 if body.get("is_default") else 0
        if is_default:
            db.execute("UPDATE saved_addresses SET is_default = 0 WHERE user_id = %s", [uid])
        aid, _ = db.execute(
            """
            INSERT INTO saved_addresses
              (user_id, label, custom_label, full_address, division, district, area,
               contact_person_name, contact_phone, is_default)
            VALUES (%s, %s, %s, %s, 'Dhaka', 'Dhaka', %s, %s, %s, %s)
            """,
            [uid, label, custom_label, address, area, user.get("name") or "Donor", user.get("phone") or "01700000000", is_default],
        )
        row = db.query_one("SELECT id, label, full_address AS address, area, is_default FROM saved_addresses WHERE id = %s", [aid])
        return created(data=row, message="Address saved")
    if request.method == "DELETE" and address_id:
        db.execute("DELETE FROM saved_addresses WHERE id = %s AND user_id = %s", [address_id, uid])
        return ok(message="Address removed")
    if request.method == "PATCH" and address_id:
        body = parse_json_body(request)
        if body.get("is_default"):
            db.execute("UPDATE saved_addresses SET is_default = 0 WHERE user_id = %s", [uid])
            db.execute("UPDATE saved_addresses SET is_default = 1 WHERE id = %s AND user_id = %s", [address_id, uid])
        return ok(message="Address updated")
    return fail("Method not allowed", status=405)


@csrf_exempt
@require_auth
def ratings_collection(request):
    uid = request.pb_user["id"]
    if request.method == "POST":
        body = parse_json_body(request)
        stars = int(body.get("rating") or body.get("stars") or 5)
        if not (1 <= stars <= 5):
            return fail("Rating must be between 1 and 5.", status=400)
        rid, _ = db.execute(
            """
            INSERT INTO ratings (donation_request_id, rated_by, rated_user, stars, comment)
            VALUES (%s, %s, %s, %s, %s)
            """,
            [body.get("donation_id"), uid, body.get("rated_user_id"), stars, (body.get("comment") or "").strip()],
        )
        return created(data={"id": rid}, message="Rating submitted")
    rows = db.query_all(
        """
        SELECT r.id, r.stars AS rating, r.comment, r.created_at, u.name AS rater_name
        FROM ratings r JOIN users u ON u.id = r.rated_by
        WHERE r.rated_user = %s ORDER BY r.created_at DESC
        """,
        [request.GET.get("user_id") or uid],
    )
    return ok(data=rows)


@csrf_exempt
@require_auth
def reports_collection(request):
    uid = request.pb_user["id"]
    if request.method == "POST":
        body = parse_json_body(request)
        rid, _ = db.execute(
            """
            INSERT INTO reports (reporter_id, reported_user_id, reported_donation_id, reason, details, status)
            VALUES (%s, %s, %s, %s, %s, 'pending')
            """,
            [uid, body.get("reported_user_id"), body.get("donation_id"), body.get("reason") or "other", body.get("description") or ""],
        )
        return created(data={"id": rid}, message="Report submitted for admin review")
    rows = db.query_all("SELECT * FROM reports WHERE reporter_id = %s ORDER BY created_at DESC", [uid])
    return ok(data=rows)


@csrf_exempt
@require_auth
def recurring_donations_collection(request, rec_id=None):
    uid = request.pb_user["id"]
    if request.method == "GET":
        rows = db.query_all("SELECT * FROM recurring_donations WHERE donor_id = %s ORDER BY created_at DESC", [uid])
        return ok(data=rows)
    if request.method == "DELETE" and rec_id:
        db.execute("DELETE FROM recurring_donations WHERE id = %s AND donor_id = %s", [rec_id, uid])
        return ok(message="Recurring donation removed")
    return ok(data=[], message="Recurring donations loaded")
