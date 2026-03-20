import os
from datetime import datetime, timedelta
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

TITLE_MASTER_DATA = {
    "Software Engineer":        {"department": "Engineering",      "level": "IC"},
    "Senior Software Engineer": {"department": "Engineering",      "level": "IC"},
    "Staff Engineer":           {"department": "Engineering",      "level": "IC"},
    "Engineering Manager":      {"department": "Engineering",      "level": "Manager"},
    "VP of Engineering":        {"department": "Engineering",      "level": "Executive"},
    "Product Manager":          {"department": "Product",          "level": "IC"},
    "Senior Product Manager":   {"department": "Product",          "level": "IC"},
    "Director of Product":      {"department": "Product",          "level": "Manager"},
    "Data Analyst":             {"department": "Analytics",        "level": "IC"},
    "Senior Data Analyst":      {"department": "Analytics",        "level": "IC"},
    "HR Coordinator":           {"department": "Human Resources",  "level": "IC"},
    "HR Manager":               {"department": "Human Resources",  "level": "Manager"},
    "Financial Analyst":        {"department": "Finance",          "level": "IC"},
    "Controller":               {"department": "Finance",          "level": "Manager"},
    "Marketing Specialist":     {"department": "Marketing",        "level": "IC"},
    "Sales Representative":     {"department": "Sales",            "level": "IC"},
    "Sales Manager":            {"department": "Sales",            "level": "Manager"},
}

EMPLOYEES = [
    {"id": "EMP001", "name": "Alice Chen",      "title": "Software Engineer",      "department": "Engineering",      "status": "Active",     "hire_date": "2021-03-15"},
    {"id": "EMP002", "name": "Bob Martinez",     "title": "Senior Product Manager", "department": "Product",          "status": "Active",     "hire_date": "2019-08-22"},
    {"id": "EMP003", "name": "Carol Williams",   "title": "HR Manager",             "department": "Human Resources",  "status": "Active",     "hire_date": "2018-01-10"},
    {"id": "EMP004", "name": "David Kim",        "title": "Financial Analyst",       "department": "Finance",          "status": "Active",     "hire_date": "2022-06-01"},
    {"id": "EMP005", "name": "Eva Johnson",      "title": "Data Analyst",            "department": "Analytics",        "status": "Active",     "hire_date": "2020-11-18"},
    # ERROR: Software Engineer in Marketing (should be Engineering)
    {"id": "EMP006", "name": "Frank Lee",        "title": "Software Engineer",       "department": "Marketing",        "status": "Active",     "hire_date": "2023-02-14"},
    # ERROR: HR Coordinator in Finance (should be Human Resources)
    {"id": "EMP007", "name": "Grace Patel",      "title": "HR Coordinator",          "department": "Finance",          "status": "Active",     "hire_date": "2021-09-30"},
    # ERROR: "Cloud Architect" is not in the master data table at all
    {"id": "EMP008", "name": "Henry Nguyen",     "title": "Cloud Architect",         "department": "Engineering",      "status": "Active",     "hire_date": "2020-04-05"},
    {"id": "EMP009", "name": "Irene Davis",      "title": "Marketing Specialist",    "department": "Marketing",        "status": "Terminated", "hire_date": "2017-07-20"},
    {"id": "EMP010", "name": "James Brown",      "title": "Sales Representative",    "department": "Sales",            "status": "On Leave",   "hire_date": "2022-01-12"},
    {"id": "EMP011", "name": "Karen White",      "title": "Engineering Manager",     "department": "Engineering",      "status": "Active",     "hire_date": "2019-05-06"},
    {"id": "EMP012", "name": "Leo Garcia",       "title": "Controller",              "department": "Finance",          "status": "Active",     "hire_date": "2016-12-01"},
    # ERROR: Sales Manager in Engineering (should be Sales)
    {"id": "EMP013", "name": "Mia Robinson",     "title": "Sales Manager",           "department": "Engineering",      "status": "Active",     "hire_date": "2023-08-15"},
    # ERROR: VP of Engineering in Product (should be Engineering)
    {"id": "EMP014", "name": "Noah Clark",       "title": "VP of Engineering",       "department": "Product",          "status": "Active",     "hire_date": "2015-03-22"},
    {"id": "EMP015", "name": "Olivia Taylor",    "title": "Senior Data Analyst",     "department": "Analytics",        "status": "Active",     "hire_date": "2020-10-08"},
]



SCHEDULING_RULES = {
    "max_daily_hours": 10,
    "min_daily_hours": 4,
    "valid_project_codes": ["PRJ-001", "PRJ-002", "PRJ-003", "PRJ-004", "PRJ-005", "PRJ-INT", "PRJ-OVH"],
    "overtime_threshold": 8,
    "approval_required_above": 8,
}

today = datetime.now().date()

TIMESHEETS = [
    {"id": "TS001", "employee_id": "EMP001", "date": str(today - timedelta(days=1)), "hours": 8.0,  "project_code": "PRJ-001", "approval_status": "Approved", "notes": "Feature development"},
    {"id": "TS002", "employee_id": "EMP002", "date": str(today - timedelta(days=1)), "hours": 7.5,  "project_code": "PRJ-002", "approval_status": "Approved", "notes": "Sprint planning"},
    {"id": "TS003", "employee_id": "EMP004", "date": str(today - timedelta(days=1)), "hours": 8.0,  "project_code": "PRJ-003", "approval_status": "Approved", "notes": "Q3 close activities"},
    {"id": "TS004", "employee_id": "EMP005", "date": str(today - timedelta(days=2)), "hours": 8.0,  "project_code": "PRJ-004", "approval_status": "Approved", "notes": "Dashboard updates"},
    {"id": "TS005", "employee_id": "EMP011", "date": str(today - timedelta(days=1)), "hours": 6.0,  "project_code": "PRJ-001", "approval_status": "Approved", "notes": "Code reviews"},
    # ERROR: 14 hours exceeds daily max of 10
    {"id": "TS006", "employee_id": "EMP001", "date": str(today - timedelta(days=2)), "hours": 14.0, "project_code": "PRJ-001", "approval_status": "Pending",  "notes": "Deadline push"},
    # ERROR: 2.5 hours below daily min of 4
    {"id": "TS007", "employee_id": "EMP006", "date": str(today - timedelta(days=1)), "hours": 2.5,  "project_code": "PRJ-002", "approval_status": "Pending",  "notes": "Partial day"},
    # ERROR: Invalid project code PRJ-999
    {"id": "TS008", "employee_id": "EMP003", "date": str(today - timedelta(days=1)), "hours": 8.0,  "project_code": "PRJ-999", "approval_status": "Pending",  "notes": "Special project"},
    # ERROR: Invalid project code INVALID
    {"id": "TS009", "employee_id": "EMP012", "date": str(today - timedelta(days=3)), "hours": 7.0,  "project_code": "INVALID", "approval_status": "Pending",  "notes": "Misc work"},
    # ERROR: Overtime (9.5h) not approved
    {"id": "TS010", "employee_id": "EMP002", "date": str(today - timedelta(days=2)), "hours": 9.5,  "project_code": "PRJ-002", "approval_status": "Pending",  "notes": "Overtime - not approved"},
    {"id": "TS011", "employee_id": "EMP005", "date": str(today - timedelta(days=1)), "hours": 10.0, "project_code": "PRJ-004", "approval_status": "Approved", "notes": "Extended shift"},
    # ERROR: Terminated employee has a timesheet
    {"id": "TS012", "employee_id": "EMP009", "date": str(today - timedelta(days=1)), "hours": 8.0,  "project_code": "PRJ-005", "approval_status": "Pending",  "notes": "Regular shift"},
    {"id": "TS013", "employee_id": "EMP013", "date": str(today - timedelta(days=1)), "hours": 7.0,  "project_code": "PRJ-001", "approval_status": "Pending",  "notes": "Team meetings"},
    {"id": "TS014", "employee_id": "EMP014", "date": str(today - timedelta(days=1)), "hours": 8.0,  "project_code": "PRJ-OVH", "approval_status": "Pending",  "notes": "Overhead"},
    {"id": "TS015", "employee_id": "EMP015", "date": str(today - timedelta(days=2)), "hours": 8.5,  "project_code": "PRJ-004", "approval_status": "Pending",  "notes": "Report generation"},
]

ACCESS_ROLES = [
    {"id": "ACR001", "employee_id": "EMP001", "role": "Developer",      "permissions": "Read,Write,Deploy-Dev",                           "review_status": "Current",        "last_review": str(today - timedelta(days=30)),  "expiry_date": str(today + timedelta(days=335)), "system": "GitLab"},
    {"id": "ACR002", "employee_id": "EMP002", "role": "Product Owner",   "permissions": "Read,Write,Admin-Jira",                           "review_status": "Current",        "last_review": str(today - timedelta(days=60)),  "expiry_date": str(today + timedelta(days=305)), "system": "Jira"},
    {"id": "ACR003", "employee_id": "EMP004", "role": "Finance User",    "permissions": "Read,Write,Approve-Finance",                      "review_status": "Current",        "last_review": str(today - timedelta(days=15)),  "expiry_date": str(today + timedelta(days=350)), "system": "SAP"},
    {"id": "ACR004", "employee_id": "EMP011", "role": "Team Lead",       "permissions": "Read,Write,Approve-Code",                         "review_status": "Current",        "last_review": str(today - timedelta(days=45)),  "expiry_date": str(today + timedelta(days=320)), "system": "GitLab"},
    {"id": "ACR005", "employee_id": "EMP012", "role": "Finance Admin",   "permissions": "Read,Write,Admin-Finance,Approve-All",             "review_status": "Current",        "last_review": str(today - timedelta(days=20)),  "expiry_date": str(today + timedelta(days=345)), "system": "SAP"},
    # ERROR: Expired — last review 400 days ago, expiry in the past
    {"id": "ACR006", "employee_id": "EMP003", "role": "HR Admin",        "permissions": "Read,Write,Admin-HR,PII-Access",                   "review_status": "Expired",        "last_review": str(today - timedelta(days=400)), "expiry_date": str(today - timedelta(days=35)),  "system": "Workday"},
    {"id": "ACR007", "employee_id": "EMP005", "role": "Analyst",         "permissions": "Read,Write,Export-Data",                           "review_status": "Expired",        "last_review": str(today - timedelta(days=380)), "expiry_date": str(today - timedelta(days=15)),  "system": "Tableau"},
    {"id": "ACR008", "employee_id": "EMP006", "role": "Developer",       "permissions": "Read,Write,Deploy-Prod",                           "review_status": "Expired",        "last_review": str(today - timedelta(days=395)), "expiry_date": str(today - timedelta(days=30)),  "system": "AWS"},
    # ERROR: Pending review — overdue
    {"id": "ACR009", "employee_id": "EMP007", "role": "HR User",         "permissions": "Read,Write,PII-Access",                            "review_status": "Pending Review",  "last_review": str(today - timedelta(days=350)), "expiry_date": str(today - timedelta(days=5)),   "system": "Workday"},
    {"id": "ACR010", "employee_id": "EMP013", "role": "Sales User",      "permissions": "Read,Write,CRM-Admin",                             "review_status": "Pending Review",  "last_review": str(today - timedelta(days=300)), "expiry_date": str(today + timedelta(days=65)),  "system": "Salesforce"},
    {"id": "ACR011", "employee_id": "EMP014", "role": "Super Admin",     "permissions": "Read,Write,Admin-All,Deploy-Prod,PII-Access",      "review_status": "Pending Review",  "last_review": str(today - timedelta(days=200)), "expiry_date": str(today + timedelta(days=165)), "system": "AWS"},
    # ERROR: Terminated employee still has active access
    {"id": "ACR012", "employee_id": "EMP009", "role": "Marketing User",  "permissions": "Read,Write,Publish",                               "review_status": "Current",        "last_review": str(today - timedelta(days=90)),  "expiry_date": str(today + timedelta(days=275)), "system": "HubSpot"},
    # ERROR: On-leave employee with PII access
    {"id": "ACR013", "employee_id": "EMP010", "role": "Sales Rep",       "permissions": "Read,Write,CRM-Export,Client-PII",                 "review_status": "Current",        "last_review": str(today - timedelta(days=100)), "expiry_date": str(today + timedelta(days=265)), "system": "Salesforce"},
    # ERROR: Excessive permissions (6 permissions, threshold is 4)
    {"id": "ACR014", "employee_id": "EMP015", "role": "Analyst",         "permissions": "Read,Write,Admin-All,Deploy-Prod,PII-Access,Finance-Approve", "review_status": "Current", "last_review": str(today - timedelta(days=50)), "expiry_date": str(today + timedelta(days=315)), "system": "SAP"},
]

PROCESSING_LOG = []

#HR Validation Logic:
def find_hr_mismatches():
    results = []
    for emp in EMPLOYEES:
        master = TITLE_MASTER_DATA.get(emp["title"])
        if not master:
            results.append({
                "employee_id": emp["id"],
                "name": emp["name"],
                "title": emp["title"],
                "department": emp["department"],
                "issue": "TITLE_NOT_IN_MASTER",
                "expected_department": "N/A"
            })
        elif master["department"] != emp["department"]:
            results.append({
                "employee_id": emp["id"],
                "name": emp["name"],
                "title": emp["title"],
                "department": emp["department"],
                "issue": "DEPARTMENT_MISMATCH",
                "expected_department": master["department"]
            })
    return results

# Time Management Validation Function
def find_time_exceptions():
    emp_lookup = {e["id"]: e for e in EMPLOYEES}
    results = []
    for ts in TIMESHEETS:
        issues = []
        emp = emp_lookup.get(ts["employee_id"])

        if ts["hours"] > SCHEDULING_RULES["max_daily_hours"]:
            issues.append("MAX_HOURS_EXCEEDED")
        if ts["hours"] < SCHEDULING_RULES["min_daily_hours"]:
            issues.append("MIN_HOURS_NOT_MET")
        if ts["project_code"] not in SCHEDULING_RULES["valid_project_codes"]:
            issues.append("INVALID_PROJECT_CODE")
        if ts["hours"] > SCHEDULING_RULES["approval_required_above"] and ts["approval_status"] != "Approved":
            issues.append("OVERTIME_NOT_APPROVED")
        if emp and emp["status"] == "Terminated":
            issues.append("TERMINATED_EMPLOYEE")

        if issues:
            results.append({
                "timesheet_id": ts["id"],
                "employee_id": ts["employee_id"],
                "employee_name": emp["name"] if emp else "Unknown",
                "hours": ts["hours"],
                "project_code": ts["project_code"],
                "issues": issues
            })
    return results

#Access Control Validation Function
def find_access_issues():
    emp_lookup = {e["id"]: e for e in EMPLOYEES}
    results = []
    for role in ACCESS_ROLES:
        flags = []
        emp = emp_lookup.get(role["employee_id"])

        if role["review_status"] == "Expired":
            flags.append("ACCESS_EXPIRED")
        if role["review_status"] == "Pending Review":
            flags.append("REVIEW_OVERDUE")
        if emp and emp["status"] == "Terminated":
            flags.append("TERMINATED_EMPLOYEE_HAS_ACCESS")
        if emp and emp["status"] == "On Leave" and "PII" in role["permissions"]:
            flags.append("ON_LEAVE_WITH_PII_ACCESS")
        if len(role["permissions"].split(",")) > 4:
            flags.append("EXCESSIVE_PERMISSIONS")

        if flags:
            priority = "HIGH" if any(f in flags for f in [
                "TERMINATED_EMPLOYEE_HAS_ACCESS",
                "ACCESS_EXPIRED"
            ]) else "MEDIUM"
            results.append({
                "role_id": role["id"],
                "employee_id": role["employee_id"],
                "employee_name": emp["name"] if emp else "Unknown",
                "role": role["role"],
                "system": role["system"],
                "flags": flags,
                "priority": priority
            })
    return results

@app.route("/api/hr/mismatches")
def api_hr_mismatches():
    results = find_hr_mismatches()
    return jsonify({"count": len(results), "mismatches": results})


@app.route("/api/time/exceptions")
def api_time_exceptions():
    results = find_time_exceptions()
    return jsonify({"count": len(results), "exceptions": results})


@app.route("/api/access/review-queue")
def api_access_review():
    results = find_access_issues()
    return jsonify({"count": len(results), "review_items": results})

@app.route("/api/hr/pending-items")
def api_hr_pending():
    items = []
    for m in find_hr_mismatches():
        items.append({
            "type": "title_validation",
            "reference_id": m["employee_id"],
            "description": m["name"] + " - " + m["title"] + " in " + m["department"],
            "data": m
        })
    return jsonify({"count": len(items), "items": items})


@app.route("/api/time/pending-items")
def api_time_pending():
    items = []
    for e in find_time_exceptions():
        items.append({
            "type": "timesheet_exception",
            "reference_id": e["timesheet_id"],
            "description": e["timesheet_id"] + " - " + ", ".join(e["issues"]),
            "data": e
        })
    return jsonify({"count": len(items), "items": items})


@app.route("/api/access/pending-items")
def api_access_pending():
    items = []
    for r in find_access_issues():
        items.append({
            "type": "access_review",
            "reference_id": r["role_id"],
            "description": r["employee_name"] + " - " + ", ".join(r["flags"]),
            "data": r
        })
    return jsonify({"count": len(items), "items": items})

@app.route("/api/health")
def api_health():
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })


@app.route("/api/log", methods=["GET", "POST"])
def api_log():
    if request.method == "POST":
        data = request.get_json()
        entry = {
            "timestamp": datetime.now().isoformat(),
            "tower": data.get("tower", ""),
            "transaction_id": data.get("transaction_id", ""),
            "status": data.get("status", ""),
            "message": data.get("message", ""),
            "bot_name": data.get("bot_name", "")
        }
        PROCESSING_LOG.append(entry)
        return jsonify({"success": True, "entry": entry})
    return jsonify({"count": len(PROCESSING_LOG), "entries": PROCESSING_LOG})

@app.route("/")
def index():
    return render_template("index.html",
        hr_count=len(find_hr_mismatches()),
        time_count=len(find_time_exceptions()),
        access_count=len(find_access_issues()))
    
@app.route("/hr/employees")
def hr_employees():
    return render_template("hr_employees.html", employees=EMPLOYEES)

@app.route("/hr/title-validation")
def hr_title_validation():
    mismatches = {m["employee_id"]: m for m in find_hr_mismatches()}
    validations = []
    for emp in EMPLOYEES:
        if emp["id"] in mismatches:
            m = mismatches[emp["id"]]
            validations.append({
                "employee_id": emp["id"],
                "name": emp["name"],
                "title": emp["title"],
                "department": emp["department"],
                "expected_department": m["expected_department"],
                "status": m["issue"]
            })
        else:
            master = TITLE_MASTER_DATA.get(emp["title"])
            validations.append({
                "employee_id": emp["id"],
                "name": emp["name"],
                "title": emp["title"],
                "department": emp["department"],
                "expected_department": master["department"] if master else "N/A",
                "status": "VALID"
            })
    return render_template("hr_title_validation.html",
        validations=validations,
        master_data=TITLE_MASTER_DATA)

@app.route("/time/timesheets")
def time_timesheets():
    emp_lookup = {e["id"]: e["name"] for e in EMPLOYEES}
    enriched = []
    for ts in TIMESHEETS:
        enriched.append({
            **ts,
            "employee_name": emp_lookup.get(ts["employee_id"], "Unknown")
        })
    return render_template("time_timesheets.html",
        timesheets=enriched,
        rules=SCHEDULING_RULES)

@app.route("/time/exceptions")
def time_exceptions():
    return render_template("time_exceptions.html",
        exceptions=find_time_exceptions())

@app.route("/access/roles")
def access_roles():
    emp_lookup = {e["id"]: e["name"] for e in EMPLOYEES}
    enriched = []
    for role in ACCESS_ROLES:
        enriched.append({
            **role,
            "employee_name": emp_lookup.get(role["employee_id"], "Unknown")
        })
    return render_template("access_roles.html", roles=enriched)

@app.route("/access/review-queue")
def access_review_queue():
    role_lookup = {r["id"]: r for r in ACCESS_ROLES}
    items = find_access_issues()
    for item in items:
        item["permissions"] = role_lookup[item["role_id"]]["permissions"]
    return render_template("access_review_queue.html", review_items=items)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)