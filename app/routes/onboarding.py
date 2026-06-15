from app.services import send_welcome_sms
from flask import Blueprint, render_template, request, jsonify
from app import supabase

onboarding_bp = Blueprint("onboarding", __name__)

@onboarding_bp.route("/register/<org_id>/<token>", methods=["GET"])
def show_form(org_id, token):
    # Verify token matches a valid payment event
    payment = supabase.table("payment_events")\
        .select("*")\
        .eq("id", token)\
        .eq("org_id", org_id)\
        .eq("status", "matched")\
        .execute()

    if not payment.data:
        return "Invalid or expired registration link.", 403

    # Get form fields for this org
    fields = supabase.table("form_fields")\
        .select("*")\
        .eq("org_id", org_id)\
        .order("display_order")\
        .execute()

    print("FIELDS:", fields.data)

    return render_template("register.html", 
        fields=fields.data, 
        org_id=org_id, 
        token=token
    )

@onboarding_bp.route("/register/<org_id>/<token>", methods=["POST"])
def submit_form(org_id, token):
    # Verify token again
    payment = supabase.table("payment_events")\
        .select("*")\
        .eq("id", token)\
        .eq("org_id", org_id)\
        .eq("status", "matched")\
        .execute()

    if not payment.data:
        return jsonify({"error": "Invalid or expired link"}), 403

    payment_event = payment.data[0]
    form_data = request.form.to_dict()

    # Save member to database
    member = supabase.table("members").insert({
        "org_id": org_id,
        "phone_number": payment_event["phone_number"],
        "full_name": form_data.get("Full Name", ""),
        "email": form_data.get("Email Address", ""),
        "profile_data": form_data,
        "payment_event_id": token
    }).execute()

    # Mark payment event as used
    supabase.table("payment_events")\
        .update({"status": "used"})\
        .eq("id", token)\
        .execute()

    send_welcome_sms(
    phone_number=payment_event["phone_number"],
    org_name="SAWEET",
    group_link=None
)

    return render_template("success.html")