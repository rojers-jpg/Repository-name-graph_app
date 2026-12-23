import datetime as _dt
import os
import sqlite3
import smtplib
from datetime import datetime
from email.message import EmailMessage
import pandas as pd
import streamlit as st

DB_PATH = "data/visitors.db"

def init_db():
    os.makedirs("data", exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS visitors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                time TEXT NOT NULL,
                perangkat TEXT
            )
            """
        )
        conn.commit()

def save_visitor(name, email, user):
    init_db()
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO visitors (name, email, time, user) VALUES (?, ?, ?, ?)",
            (name, email, _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), user),
        )
        conn.commit()
    return waktu

def send_email_smtp(subject, body, to_email, attachment_bytes=None, attachment_name=None):
    try:
        sender = st.secrets["ALERT_EMAIL"].strip()
        app_password = st.secrets["ALERT_APP_PASSWORD"].replace(" ", "").strip()
    except Exception:
        return False

    if "xxxx" in app_password.lower() or len(app_password) < 16:
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_email
    msg.set_content(body)

    if attachment_bytes is not None and attachment_name:
        msg.add_attachment(
            attachment_bytes,
            maintype="application",
            subtype="octet-stream",
            filename=attachment_name,
        )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=12) as smtp:
            smtp.login(sender, app_password)
            smtp.send_message(msg)
        return True
    except Exception:
        return False

def send_file_to_visitor(file_bytes, filename):
    """Panggil fungsi ini saat pengunjung klik tombol unduh/kirim file."""
    email = st.session_state.get("user_email")
    nama = st.session_state.get("user_name", "Pengunjung")
    if not email:
        return False
    return send_email_smtp(
        subject=f"[LinearLab] File Unduhan: {filename}",
        body=f"Halo {nama},\n\nIni adalah file '{filename}' yang kamu unduh dari web LinearLab.\n",
        to_email=email,
        attachment_bytes=file_bytes,
        attachment_name=filename,
    )

def require_login():
    init_db()


    if st.session_state.get("logged_in", False):
        return True

    st.title("📐 Welcome to LinearLab")
    st.write("Please input your name and email to enter (no password required).")

    with st.form("visitor_entry_form"):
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

                receiver = st.secrets.get("ALERT_RECEIVER", "rojerdanuarta@gmail.com") if hasattr(st, "secrets") else "rojerdanuarta@gmail.com"
                send_email_smtp(
                    subject=f"[LinearLab] Pengunjung Masuk: {nama.strip()} ({waktu})",
                    body=(
                        f"Halo Rojer,\n\n"
                        f"Ada pengunjung baru masuk ke LinearLab:\n"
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
