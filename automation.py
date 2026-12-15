from gmail_integration import (
    get_gmail_service,
    get_message_ids,
    get_email_details
)

from engine import (
    build_prompt,
    analyze_email,
    validate_analysis,
    determine_action
)

from database import (
    initialize_database,
    email_exists,
    save_email
)


# ====================================
# EMAIL PROCESSING
# ====================================

def process_email(email):

    if email_exists(email["gmail_message_id"]):
        return "Skipped"

    if not email["body"].strip():
        return "Failed"

    ai_prompt = build_prompt(email)

    ai_analysis = analyze_email(ai_prompt)

    if ai_analysis is None:
        return "Failed"

    if not validate_analysis(ai_analysis):
        return "Failed"

    recommended_action = determine_action(ai_analysis)

    email_record = {
        "gmail_message_id": email["gmail_message_id"],
        "sender": email["sender"],
        "subject": email["subject"],
        "category": ai_analysis["category"],
        "priority": ai_analysis["priority"],
        "summary": ai_analysis["summary"],
        "suggested_response": ai_analysis["suggested_response"],
        "action": recommended_action,
        "review_status": "Pending Review",
        "final_response": ""
    }

    save_email(email_record)

    return "Processed"


# ====================================
# INBOX AUTOMATION CONTROLLER
# ====================================

def sync_inbox():

    initialize_database()

    service = get_gmail_service()

    messages = get_message_ids(service)

    results = {
        "processed": 0,
        "skipped": 0,
        "failed": 0
    }

    for message in messages:

        try:

            message_id = message["id"]

            if email_exists(message_id):
                results["skipped"] += 1
                continue

            email = get_email_details(
                service,
                message_id
            )

            status = process_email(email)

            if status == "Processed":
                results["processed"] += 1

            elif status == "Skipped":
                results["skipped"] += 1

            else:
                results["failed"] += 1

        except Exception as error:

            results["failed"] += 1

            print("Processing error:", type(error).__name__)

    return results


# ====================================
# RUN AUTOMATION
# ====================================

if __name__ == "__main__":

    results = sync_inbox()

    print("\nInboxIQ Sync Complete")
    print("---------------------")
    print(f"Processed: {results['processed']}")
    print(f"Skipped: {results['skipped']}")
    print(f"Failed: {results['failed']}")