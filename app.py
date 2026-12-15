# ====================================
# INBOXIQ - FRONTEND DASHBOARD
# ====================================

import streamlit as st

import pandas as pd
import plotly.express as px

from automation import sync_inbox

from engine import (
    build_prompt,
    analyze_email,
    validate_analysis,
    determine_action
)

from database import (
    initialize_database,
    save_email,
    get_emails,
    update_review
)

from gmail_integration import (
    get_gmail_service,
    get_label_id,
    build_email_reply,
    send_email_reply
)

from database import (
    reserve_email_for_sending,
    mark_email_sent,
    mark_send_uncertain
)

from email import policy
from email.parser import BytesParser
import base64

# Page configuration
st.set_page_config(
    page_title="InboxIQ",
    page_icon="📥",
    layout="wide"
)

# ====================================
# CUSTOM STYLING
# ====================================

def load_css(file_name):

    with open(file_name, encoding="utf-8") as file:

        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


load_css("style.css")

# ====================================
# DATABASE AND SESSION STATE
# ====================================

initialize_database()

st.session_state.email_history = get_emails()

if "latest_analysis" not in st.session_state:

    if st.session_state.email_history:

        st.session_state.latest_analysis = (
            st.session_state.email_history[-1]
        )

    else:

        st.session_state.latest_analysis = None
# ====================================
# SIDEBAR NAVIGATION
# ====================================

with st.sidebar:

    st.title("InboxIQ")

    st.caption("Intelligent Email Operations")

    st.divider()

    st.caption("WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Analyze Email",
            "Review Queue",
            "Approved Responses",
            "Analytics",
            "Email History"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("InboxIQ | Version 1.0")


# ====================================
# ANALYZE EMAIL PAGE
# ====================================

def show_analyzer():

    st.title("Email Analyzer")

    st.caption(
        "Transform customer communications "
        "into actionable insights."
    )

    st.divider()

    input_col, result_col = st.columns(2)

    with input_col:

        with st.container(border=True):

            st.subheader("Incoming Email")

            email_sender = st.text_input("Sender email")

            email_subject = st.text_input("Email subject")

            email_body = st.text_area(
                "Email message",
                height=250
            )

            if st.button("Analyze Email"):

                if (
                    email_sender.strip()
                    and email_subject.strip()
                    and email_body.strip()
                ):

                    st.session_state.latest_analysis = None

                    email = {
                        "sender": email_sender,
                        "subject": email_subject,
                        "body": email_body
                    }

                    with st.spinner("Analyzing email..."):

                        ai_prompt = build_prompt(email)

                        ai_analysis = analyze_email(ai_prompt)

                    if ai_analysis is None:

                        st.error("Analysis failed.")

                    elif not validate_analysis(ai_analysis):

                        st.error("Invalid AI analysis.")

                    else:

                        recommended_action = determine_action(
                            ai_analysis
                        )

                        email_record = {
                            "sender": email_sender,
                            "subject": email_subject,
                            "category": ai_analysis["category"],
                            "priority": ai_analysis["priority"],
                            "summary": ai_analysis["summary"],
                            "suggested_response": ai_analysis["suggested_response"],
                            "action": recommended_action,
                            "review_status": "Pending Review",
                            "final_response": ""
                        }
                        

                        email_id = save_email(email_record)

                        email_record["id"] = email_id

                        st.session_state.email_history = get_emails()

                        st.session_state.latest_analysis = (
                            email_record
                        )

                        st.success("Email analyzed successfully.")

                else:

                    st.warning("Please complete all fields.")

    with result_col:

        with st.container(border=True):

            st.subheader("AI Analysis")

            result = st.session_state.latest_analysis

            if result is not None:

                st.caption("Analyzed email")

                st.text(result["subject"])

                st.caption("Category")

                st.text(result["category"])

                st.caption("Priority")

                if result["priority"] == "High":

                    st.error("High Priority")

                elif result["priority"] == "Medium":

                    st.warning("Medium Priority")

                else:

                    st.success("Low Priority")

                st.divider()

                st.divider()

                st.subheader("Response Review")

                review_status = result["review_status"]

                st.caption(f"Status: {review_status}")

                if review_status == "Pending Review":

                    edited_response = st.text_area(
                        "Review and edit AI response",
                        value=result["suggested_response"],
                        height=250,
                        key=f"response_{result['id']}"
                    )

                    approve_col, reject_col = st.columns(2)

                    if approve_col.button("Approve Response"):

                        if edited_response.strip():

                            update_review(
                                result["id"],
                                "Approved",
                                edited_response
                            )

                            result["final_response"] = edited_response
                            result["review_status"] = "Approved"

                            st.rerun()

                        else:

                            st.warning("Response cannot be empty.")

                    if reject_col.button("Reject Response"):

                        update_review(
                            result["id"],
                            "Rejected",
                            ""
                        )

                        result["review_status"] = "Rejected"
                        result["final_response"] = ""

                        st.rerun()
                elif review_status == "Approved":

                    st.success("Response approved.")

                    st.text_area(
                        "Approved response",
                        value=result["final_response"],
                        height=250,
                        disabled=True
                    )

                elif review_status == "Rejected":

                    st.error(
                        "Response rejected. Manual handling required."
                    )

                st.caption("No email is sent automatically.")

            else:

                st.info(
                    "Submit an email to generate AI insights."
                )
# ====================================
# OVERVIEW PAGE
# ====================================

def show_overview():

    st.title("Operations Overview")

    st.caption(
        "Monitor your customer email operations."
    )

    st.divider()

        # ====================================
    # GMAIL AUTOMATION
    # ====================================

    with st.container(border=True):

        st.subheader("Gmail Integration")

        st.caption(
            "Retrieve and analyze fictional test emails "
            "from your connected Gmail inbox."
        )

        if st.button("Sync Inbox", type="primary"):

            try:

                with st.spinner("Synchronizing inbox..."):

                    results = sync_inbox()

                st.session_state.email_history = get_emails()

                st.session_state.sync_results = results

            except Exception as error:

                st.session_state.sync_results = None

                st.error(
                    f"Inbox synchronization failed: "
                    f"{type(error).__name__}"
                )

        results = st.session_state.get("sync_results")

        if results is not None:

            col1, col2, col3 = st.columns(3)

            col1.metric("Processed", results["processed"])
            col2.metric("Skipped", results["skipped"])
            col3.metric("Failed", results["failed"])

            if results["failed"] > 0:
                st.warning("Some emails could not be processed.")

            elif results["processed"] > 0:
                st.success("Inbox synchronized successfully.")

            else:
                st.info("No new emails to process in this batch.")

    st.divider()
    

    

    total_emails = len(st.session_state.email_history)

    high_priority = 0
    medium_priority = 0
    low_priority = 0

    for record in st.session_state.email_history:

        if record["priority"] == "High":
            high_priority += 1

        elif record["priority"] == "Medium":
            medium_priority += 1

        elif record["priority"] == "Low":
            low_priority += 1

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Emails", total_emails)

    col2.metric("High Priority", high_priority)

    col3.metric("Medium Priority", medium_priority)

    col4.metric("Low Priority", low_priority)

        # WORKLOAD INSIGHTS

    st.divider()

    st.subheader("Workload Insights")

    if total_emails > 0:

        urgent_percentage = (high_priority / total_emails) * 100

        st.metric(
            "Urgent Email Percentage",
            f"{urgent_percentage:.1f}%"
        )

        st.progress(high_priority / total_emails)

        st.caption(
            "Percentage of analyzed emails requiring "
            "urgent attention."
        )

    else:

        st.info("Analyze emails to generate workload insights.")

        # RECENT ACTIVITY

    st.divider()

    st.subheader("Recent Activity")

    st.caption("Your five most recently analyzed emails.")

    if st.session_state.email_history:

        recent_emails = st.session_state.email_history[-5:][::-1]

        for record in recent_emails:

            with st.container(border=True):

                left, right = st.columns([3, 1])

                with left:

                    st.text(record["subject"])

                    st.caption(record["category"])

                with right:

                    if record["priority"] == "High":

                        st.error("High Priority")

                    elif record["priority"] == "Medium":

                        st.warning("Medium Priority")

                    else:

                        st.success("Low Priority")

    else:

        st.info("No recent activity.")
# ====================================
# ANALYTICS PAGE
# ====================================

def show_analytics():

    st.title("Email Analytics")

    st.caption(
        "Discover patterns in customer communications."
    )

    st.divider()

    if st.session_state.email_history:

        df = pd.DataFrame(st.session_state.email_history)

        chart1, chart2 = st.columns(2)

        priority_chart = px.pie(
            df,
            names="priority",
            title="Priority Distribution",
            hole=0.5,
            color="priority",
            color_discrete_map={
                "High": "#EF4444",
                "Medium": "#F59E0B",
                "Low": "#22C55E"
            }
        )

        category_counts = df["category"].value_counts().reset_index()

        category_counts.columns = ["category", "count"]

        category_chart = px.bar(
            category_counts,
            x="category",
            y="count",
            title="Email Categories",
            color_discrete_sequence=["#2563FF"]
        )

        chart1.plotly_chart(priority_chart)

        chart2.plotly_chart(category_chart)

    else:

        st.info("Analyze emails to generate analytics.")


# ====================================
# REVIEW QUEUE
# ====================================

def show_review_queue():

    st.title("Review Queue")

    st.caption(
        "Review AI-generated responses before approval."
    )

    st.divider()

    pending_emails = []

    for record in st.session_state.email_history:

        if record["review_status"] == "Pending Review":

            pending_emails.append(record)

    st.metric("Pending Reviews", len(pending_emails))

    st.divider()

    if not pending_emails:

        st.success("All emails have been reviewed.")

        return

    email_options = {}

    for record in pending_emails:

        label = f"#{record['id']} - {record['subject']}"

        email_options[label] = record

    selected_email = st.selectbox(
        "Select an email to review",
        list(email_options.keys())
    )

    result = email_options[selected_email]

    st.subheader(result["subject"])

    st.caption(result["sender"])

    st.write("Category:", result["category"])

    st.write("Priority:", result["priority"])

    st.subheader("Summary")

    st.text(result["summary"])

    st.subheader("Recommended Action")

    st.info(result["action"])

    st.divider()

    st.subheader("Response Review")

    edited_response = st.text_area(
        "Review and edit response",
        value=result["suggested_response"],
        height=250,
        key=f"queue_response_{result['id']}"
    )

    approve_col, reject_col = st.columns(2)

    if approve_col.button("Approve Response"):

        if edited_response.strip():

            update_review(
                result["id"],
                "Approved",
                edited_response
            )

            st.session_state.latest_analysis = (
                get_emails()[-1]
            )

            st.rerun()

        else:

            st.warning("Response cannot be empty.")

    if reject_col.button("Reject Response"):

        update_review(
            result["id"],
            "Rejected",
            ""
        )

        st.session_state.latest_analysis = (
            get_emails()[-1]
        )

        st.rerun()

    st.caption("No email is sent automatically.")

# ====================================
# APPROVED RESPONSES
# ====================================

def show_approved_responses():

    st.title("Approved Responses")

    st.caption(
        "Manage and send approved customer responses."
    )

    st.divider()

    approved_emails = []

    for record in st.session_state.email_history:

        if (
            record["review_status"] == "Approved"
            and record["gmail_message_id"]
        ):

            approved_emails.append(record)

    ready_count = 0
    sent_count = 0

    for record in approved_emails:

        if record["send_status"] == "Not Sent":
            ready_count += 1

        elif record["send_status"] == "Sent":
            sent_count += 1

    col1, col2 = st.columns(2)

    col1.metric("Ready to Send", ready_count)
    col2.metric("Sent", sent_count)

    st.divider()

    if not approved_emails:

        st.info("No approved Gmail responses available.")

        return

    email_options = {}

    for record in approved_emails:

        label = f"#{record['id']} - {record['subject']}"

        email_options[label] = record

    selected_email = st.selectbox(
        "Select approved response",
        list(email_options.keys())
    )

    result = email_options[selected_email]

    st.subheader(result["subject"])

    st.caption(f"Original sender: {result['sender']}")

    st.write("Sending status:", result["send_status"])

    st.subheader("Approved Response")

    st.text_area(
        "Response content",
        value=result["final_response"],
        height=250,
        disabled=True,
        key=f"approved_{result['id']}"
    )

    if result["send_status"] == "Sent":

        st.success("Response accepted by Gmail.")

        st.caption(f"Sent at (UTC): {result['sent_at']}")

        return

    if result["send_status"] != "Not Sent":

        st.warning(
            "Verify the sending status manually "
            "before attempting another delivery."
        )

        return

    show_send_controls(result)


# ====================================
# RESPONSE SENDING CONTROLS
# ====================================

def show_send_controls(result):

    if st.button(
        "Prepare Response",
        key=f"prepare_{result['id']}"
    ):

        try:

            service = get_gmail_service()

            label_id = get_label_id(
                service,
                "InboxIQ-Test"
            )

            original = service.users().messages().get(
                userId="me",
                id=result["gmail_message_id"],
                format="metadata"
            ).execute()

            if (
                not label_id
                or label_id not in original.get("labelIds", [])
            ):
                raise ValueError("Email is outside the test label.")

            reply = build_email_reply(
                service,
                result["gmail_message_id"],
                result["final_response"]
            )

            decoded = base64.urlsafe_b64decode(reply["raw"])

            message = BytesParser(
                policy=policy.default
            ).parsebytes(decoded)

            st.session_state.prepared_reply = {
                "email_id": result["id"],
                "recipient": str(message["To"]),
                "response": result["final_response"],
                "reply": reply
            }

        except Exception as error:

            st.session_state.prepared_reply = None

            st.error(
                f"Unable to prepare response: "
                f"{type(error).__name__}"
            )

    prepared = st.session_state.get("prepared_reply")

    if not prepared:
        return

    if prepared["email_id"] != result["id"]:
        return

    if prepared["response"] != result["final_response"]:
        return

    st.write("Confirmed recipient:", prepared["recipient"])

    confirmed = st.checkbox(
        "I confirm this approved test response is ready to send.",
        key=f"confirm_{result['id']}"
    )

    if st.button(
        "Send Response",
        type="primary",
        disabled=not confirmed,
        key=f"send_{result['id']}"
    ):

        deliver_approved_response(result, prepared)


# ====================================
# APPROVED RESPONSE DELIVERY
# ====================================

def deliver_approved_response(result, prepared):

    email_id = result["id"]

    reserved = False

    try:

        service = get_gmail_service()

        reserved = reserve_email_for_sending(email_id)

        if not reserved:

            st.warning(
                "This response is no longer eligible for sending."
            )

            return

        with st.spinner("Sending approved response..."):

            sent_message_id = send_email_reply(
                service,
                prepared["reply"]
            )

            if not mark_email_sent(
                email_id,
                sent_message_id
            ):
                raise RuntimeError("Unable to record sending status.")

        st.session_state.prepared_reply = None

        st.session_state.latest_analysis = get_emails()[-1]

        st.rerun()

    except Exception as error:

        if reserved:

            mark_send_uncertain(email_id)

        st.session_state.prepared_reply = None

        st.error(
            f"Sending operation failed: "
            f"{type(error).__name__}. "
            "Check Gmail Sent before attempting another delivery."
        )




# ====================================
# EMAIL HISTORY PAGE
# ====================================

def show_history():

    st.title("Email History")

    st.caption(
        "Review previously analyzed customer emails."
    )

    st.divider()

    if st.session_state.email_history:

        st.dataframe(st.session_state.email_history)

    else:

        st.info("No emails have been analyzed yet.")




# ====================================
# PAGE ROUTING
# ====================================

if page == "Overview":
    show_overview()

elif page == "Analyze Email":
    show_analyzer()

elif page == "Review Queue":
    show_review_queue()

elif page == "Approved Responses":
    show_approved_responses()

elif page == "Analytics":
    show_analytics()

elif page == "Email History":
    show_history()
