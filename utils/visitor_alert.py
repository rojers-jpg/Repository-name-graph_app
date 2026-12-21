import smtplib
from datetime import datetime
from email.message import EmailMessage
import streamlit as st

def send_visitor_email():
    if st.session_state.get("_visitor_alert_sent", False):
        return

    try:
        sender = st.secrets["ALERT_EMAIL"]
        app_password = st.secrets["ALERT_APP_PASSWORD"]
        receiver = st.secrets.get("ALERT_RECEIVER", "rojerdanuarta@gmail.com")
    except Exception:
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    page = st.session_state.get("page", "Home")

    try:
        ua = st.context.headers.get("User-Agent", "Tidak diketahui")
    except Exception:
        ua = "Tidak diketahui"

    msg = EmailMessage()
    msg["Subject"] = f"[LinearLab] Pengunjung Baru - {now}"
    msg["From"] = sender
    msg["To"] = receiver
    msg.set_content(
        f"Halo,\n\n"
        f"Ada pengunjung baru membuka web LinearLab / graph_app kamu.\n\n"
        f"Waktu      : {now}\n"
        f"Halaman    : {page}\n"
        f"Perangkat  : {ua}\n"
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as smtp:
            smtp.login(sender, app_password)
            smtp.send_message(msg)
        st.session_state["_visitor_alert_sent"] = True
    except Exception:
        pass
