import os
import smtplib
import sqlite3
from datetime import datetime
from email.message import EmailMessage

import streamlit as st

DB_PATH = os.path.join("data", "visitors.db")


def _secret(key, default=None):
    try:
        return st.secrets[key]
    except Exception:
        return default


def save_visitor(name, email, user_agent):
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS visitors_log ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "name TEXT, email TEXT, time TEXT, user TEXT)"
            )
            conn.execute(
                "INSERT INTO visitors_log (name, email, time, user) VALUES (?, ?, ?, ?)",
                (name, email, waktu, user_agent),
            )
    except Exception:
        pass
    return waktu


def send_email_smtp(subject, body, to_email):
    sender = _secret("ALERT_EMAIL")
    password = _secret("ALERT_APP_PASSWORD")
    if not sender or not password or not to_email:
        return False
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = sender
        msg["To"] = to_email
        msg.set_content(body)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
            smtp.login(sender, str(password).replace(" ", ""))
            smtp.send_message(msg)
        return True
    except Exception:
        return False


def require_login():
    if st.session_state.get("logged_in"):
        return

    st.title("📐 Welcome to LinearLab")
    st.caption("Please input your name and email to enter (no password required).")

    with st.form("login_form"):
        nama = st.text_input("Full Name", placeholder="e.g. Budi")
        email_user = st.text_input("Active Email", placeholder="e.g. budi@gmail.com")
        submit = st.form_submit_button("Enter", type="primary", use_container_width=True)

    if submit:
        if not nama.strip() or "@" not in email_user:
            st.warning("Please fill in your name and a valid email address.")
        else:
            try:
                ua = st.context.headers.get("User-Agent", "Unknown")
            except Exception:
                ua = "Unknown"

            waktu = save_visitor(nama.strip(), email_user.strip(), ua)
            receiver = _secret("ALERT_RECEIVER", "rojerdanuarta@gmail.com")
            send_email_smtp(
                subject=f"[LinearLab] Pengunjung Masuk: {nama.strip()} ({waktu})",
                body=(
                    "Halo Rojer,\n\n"
                    "Ada pengunjung baru masuk ke LinearLab:\n"
                    f"Nama      : {nama.strip()}\n"
                    f"Email     : {email_user.strip()}\n"
                    f"Waktu     : {waktu}\n"
                    f"Perangkat : {ua}\n"
                ),
                to_email=receiver,
            )

            st.session_state["logged_in"] = True
            st.session_state["user_name"] = nama.strip()
            st.session_state["user_email"] = email_user.strip()
            st.rerun()

    st.stop()