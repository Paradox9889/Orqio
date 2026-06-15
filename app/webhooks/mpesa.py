from flask import Blueprint, request, jsonify
from app import supabase
import os

mpesa_bp = Blueprint("mpesa", __name__)

@mpesa_bp.route("/webhooks/mpesa/<org_id>", methods=["POST"])
def mpesa_webhook(org_id):
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data received"}), 400

    # Extract payment details from Daraja callback
    try:
        callback = data["Body"]["stkCallback"]
        result_code = callback["ResultCode"]

        # Only process successful payments
        if result_code != 0:
            return jsonify({"message": "Payment not successful, ignoring"}), 200

        items = callback["CallbackMetadata"]["Item"]

        # Pull out the values we need
        amount = None
        phone_number = None
        reference = None

        for item in items:
            if item["Name"] == "Amount":
                amount = int(item["Value"])
            elif item["Name"] == "PhoneNumber":
                phone_number = str(item["Value"])
            elif item["Name"] == "MpesaReceiptNumber":
                reference = item["Value"]

        if not amount or not phone_number:
            return jsonify({"error": "Missing payment details"}), 400

        # Check if amount matches any plan for this org
        plans = supabase.table("plans")\
            .select("*")\
            .eq("org_id", org_id)\
            .execute()

        matched_plan = None
        for plan in plans.data:
            if plan["registration_fee"] == amount:
                matched_plan = plan
                break

        # Log the payment event
        status = "matched" if matched_plan else "unmatched"
        event = supabase.table("payment_events").insert({
            "org_id": org_id,
            "phone_number": phone_number,
            "amount": amount,
            "payment_method": "mpesa_paybill",
            "reference": reference,
            "matched_plan_id": matched_plan["id"] if matched_plan else None,
            "status": status
        }).execute()

        if not matched_plan:
            # Flag to admin — we'll add SMS alert later
            return jsonify({"message": "Payment received but amount unrecognized"}), 200

        # Get org settings to find delivery method
        settings = supabase.table("org_settings")\
            .select("*")\
            .eq("org_id", org_id)\
            .execute()

        base_url = os.getenv("BASE_URL")
        payment_event_id = event.data[0]["id"]
        registration_link = f"{base_url}/register/{org_id}/{payment_event_id}"

        # Send registration link via SMS (Africa's Talking — Phase 4)
        # For now just log it
        print(f"📱 Send to {phone_number}: {registration_link}")

        return jsonify({"message": "Payment processed successfully"}), 200

    except KeyError as e:
        return jsonify({"error": f"Unexpected payload format: {str(e)}"}), 400