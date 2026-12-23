"""
Disaster Relief & Emergency Aid API:
- Disaster incidents (GIS coords, severity, district filtering, reporting, verification)
- Multi-item relief requests
- Donor pledges
- Volunteer relief pickup/delivery tasks & proof reports
- Admin verification queue & disaster alerts
"""
from django.views.decorators.csrf import csrf_exempt
from api import db
from api.response import ok, created, fail, parse_json_body
from api.auth_utils import require_auth, optional_auth, require_roles


@csrf_exempt
@optional_auth
def incidents_collection(request):
    if request.method == "GET":
        if not db.table_exists("disaster_incidents"):
            return ok(data=[])
        district = (request.GET.get("district") or "").strip()
        severity = (request.GET.get("severity") or "").strip()
        where = ["1=1"]
        params = []
        if district:
            where.append("district = %s")
            params.append(district)
        if severity:
            where.append("severity = %s")
            params.append(severity)
        rows = db.query_all(
            f"""
            SELECT di.*,
                   (SELECT COUNT(*) FROM relief_requests rr WHERE rr.incident_id = di.id) AS request_count
            FROM disaster_incidents di
            WHERE {' AND '.join(where)}
            ORDER BY FIELD(di.severity, 'critical', 'high', 'medium', 'low'), di.created_at DESC
            """,
            params,
        )
        return ok(data=rows)

    if request.method == "POST":
        if not request.pb_user:
            return fail("Authentication required.", status=401)
        body = parse_json_body(request)
        title = (body.get("title") or "").strip()
        district = (body.get("district") or "").strip()
        if not title or not district:
            return fail("Incident title and district are required.", status=400)
        iid, _ = db.execute(
            """
            INSERT INTO disaster_incidents
              (title, description, incident_type, severity, district, area, latitude, longitude, status, reported_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'reported', %s)
            """,
            [
                title,
                body.get("description") or "",
                body.get("incident_type") or "flood",
                body.get("severity") or "medium",
                district,
                body.get("area") or district,
                body.get("latitude") or 23.8103,
                body.get("longitude") or 90.4125,
                request.pb_user["id"],
            ],
        )
        row = db.query_one("SELECT * FROM disaster_incidents WHERE id = %s", [iid])
        return created(data=row, message="Disaster incident reported")
    return fail("Method not allowed", status=405)


@csrf_exempt
@optional_auth
def incident_detail(request, incident_id):
    if not db.table_exists("disaster_incidents"):
        return fail("Disaster relief tables not installed yet.", status=404)
    if request.method == "GET":
        inc = db.query_one("SELECT * FROM disaster_incidents WHERE id = %s LIMIT 1", [incident_id])
        if not inc:
            return fail("Incident not found.", status=404)
        reqs = db.query_all("SELECT * FROM relief_requests WHERE incident_id = %s ORDER BY created_at DESC", [incident_id])
        inc["requests"] = reqs
        return ok(data=inc)
    if request.method == "PATCH":
        if not request.pb_user or request.pb_user["role"] != "admin":
            return fail("Admin access required.", status=403)
        body = parse_json_body(request)
        if "status" in body:
            db.execute("UPDATE disaster_incidents SET status = %s WHERE id = %s", [body["status"], incident_id])
        inc = db.query_one("SELECT * FROM disaster_incidents WHERE id = %s", [incident_id])
        return ok(data=inc, message="Incident updated")
    return fail("Method not allowed", status=405)


@optional_auth
def relief_requests(request, incident_id=None):
    if not db.table_exists("relief_requests"):
        return ok(data=[])
    if incident_id:
        rows = db.query_all(
            "SELECT * FROM relief_requests WHERE incident_id = %s ORDER BY created_at DESC",
            [incident_id],
        )
    else:
        rows = db.query_all(
            """
            SELECT rr.*, di.title AS incident_title, di.district, di.severity
            FROM relief_requests rr
            JOIN disaster_incidents di ON di.id = rr.incident_id
            ORDER BY rr.created_at DESC
            """
        )
    for r in rows:
        try:
            r["items"] = db.query_all("SELECT * FROM relief_request_items WHERE request_id = %s", [r["id"]])
        except Exception:
            r["items"] = []
    return ok(data=rows)


@csrf_exempt
@require_roles("donor")
def create_pledge(request, item_id):
    if not db.table_exists("relief_pledges"):
        return fail("Relief tables not initialized.", status=400)
    body = parse_json_body(request)
    qty = float(body.get("quantity") or 0)
    if qty <= 0:
        return fail("Quantity must be greater than zero.", status=400)
    pid, _ = db.execute(
        """
        INSERT INTO relief_pledges (request_item_id, donor_id, pledged_quantity, status, notes)
        VALUES (%s, %s, %s, 'pledged', %s)
        """,
        [item_id, request.pb_user["id"], qty, body.get("notes") or ""],
    )
    return created(data={"id": pid}, message="Relief pledge submitted")


@require_roles("donor")
def my_pledges(request):
    if not db.table_exists("relief_pledges"):
        return ok(data=[])
    rows = db.query_all(
        """
        SELECT rp.*, rri.item_name, rri.unit, rr.title AS request_title, di.title AS incident_title, di.district
        FROM relief_pledges rp
        JOIN relief_request_items rri ON rri.id = rp.request_item_id
        JOIN relief_requests rr ON rr.id = rri.request_id
        JOIN disaster_incidents di ON di.id = rr.incident_id
        WHERE rp.donor_id = %s
        ORDER BY rp.created_at DESC
        """,
        [request.pb_user["id"]],
    )
    return ok(data=rows)


@require_auth
def relief_tasks(request):
    if not db.table_exists("relief_pledges"):
        return ok(data=[])
    rows = db.query_all(
        """
        SELECT rp.*, rri.item_name, rri.unit, rr.title AS request_title, di.district
        FROM relief_pledges rp
        JOIN relief_request_items rri ON rri.id = rp.request_item_id
        JOIN relief_requests rr ON rr.id = rri.request_id
        JOIN disaster_incidents di ON di.id = rr.incident_id
        ORDER BY rp.created_at DESC
        LIMIT 50
        """
    )
    return ok(data=rows)


@csrf_exempt
@optional_auth
def alerts_collection(request):
    if not db.table_exists("disaster_alerts"):
        return ok(data=[])
    if request.method == "GET":
        rows = db.query_all("SELECT * FROM disaster_alerts ORDER BY created_at DESC LIMIT 50")
        return ok(data=rows)
    if request.method == "POST":
        if not request.pb_user or request.pb_user["role"] != "admin":
            return fail("Admin access required.", status=403)
        body = parse_json_body(request)
        aid, _ = db.execute(
            """
            INSERT INTO disaster_alerts (title, message, severity, status, created_by)
            VALUES (%s, %s, %s, 'active', %s)
            """,
            [body.get("title"), body.get("message"), body.get("severity") or "high", request.pb_user["id"]],
        )
        return created(data={"id": aid}, message="Disaster alert broadcast created")
    return fail("Method not allowed", status=405)
