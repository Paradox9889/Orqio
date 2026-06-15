import africastalking
import os
import ssl
import urllib3
urllib3.disable_warnings()

# Initialize Africa's Talking
africastalking.initialize(
    username=os.getenv("AT_USERNAME"),
    api_key=os.getenv("AT_API_KEY")
)

sms = africastalking.SMS

def format_phone_ke(phone):
    """Convert 07XX to +2547XX format."""
    phone = phone.strip().replace(" ", "")
    if phone.startswith("0"):
        phone = "+254" + phone[1:]
    elif phone.startswith("254"):
        phone = "+" + phone
    return phone

def send_welcome_sms(phone_number, org_name, group_link=None):
    """Send welcome SMS to a new member after registration."""
    
    if group_link:
        message = (
            f"Welcome to {org_name}! Your membership is confirmed. "
            f"Join your group here: {group_link}"
        )
    else:
        message = (
            f"Welcome to {org_name}! Your membership is confirmed. "
            f"Your admin will share group access details shortly."
        )

    try:
        formatted = format_phone_ke(phone_number)
        response = sms.send(message, [formatted], enqueue=False)
        print(f"SMS sent to {formatted}: {response}")
        return response
    except Exception as e:
        print(f"SMS failed for {phone_number}: {e}")
        return None