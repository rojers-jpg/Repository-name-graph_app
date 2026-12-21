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
                nama TEXT NOT NULL,
                email TEXT NOT NULL,
                waktu TEXT NOT NULL,
                perangkat TEXT
            )
            """
        )
        conn.commit()

def save_visitor(nama, email, perangkat):
    init_db()
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO visitors (nama, email, waktu, perangkat) VALUES (?, ?, ?, ?)",
            (nama, email, waktu, perangkat),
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

    # Jika pengunjung sudah isi nama & email, langsung izinkan masuk
    if st.session_state.get("logged_in", False):
        return True

    st.title("📐 Selamat Datang di LinearLab")
    st.write("Masukkan nama dan email kamu untuk langsung masuk (tanpa password).")

    with st.form("visitor_entry_form"):
        nama = st.text_input("Nama Lengkap", placeholder="Contoh: Budi")
        email_user = st.text_input("Email Aktif", placeholder="Contoh: budi@gmail.com")
        submit = st.form_submit_button("Masuk", type="primary", use_container_width=True)

        if submit:
            if not nama.strip() or "@" not in email_user:
                st.warning("Isi nama dan format email yang benar.")
            else:
                try:
                    ua = st.context.headers.get("User-Agent", "Tidak diketahui")
                except Exception:
                    ua = "Tidak diketahui"

                # 1. Simpan data pengunjung ke SQLite agar aman
                waktu = save_visitor(nama.strip(), email_user.strip(), ua)

                # 2. Kirim notifikasi ke email admin (tidak memblokir pengunjung jika gagal)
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

                # 3. Pengunjung tetap bebas langsung masuk
                st.session_state["logged_in"] = True
                st.session_state["user_name"] = nama.strip()
                st.session_state["user_email"] = email_user.strip()
                st.rerun()

    # Panel Admin tersembunyi (dilindungi password di Streamlit Secrets: ADMIN_PASSWORD)
    with st.expander("🔒 Panel Admin (Hanya Pemilik)"):
        admin_pw = st.text_input("Password Admin", type="password")
        if st.button("Buka Data Pengunjung"):
            expected_pw = st.secrets.get("ADMIN_PASSWORD", "rojer123")
            if admin_pw == expected_pw:
                with sqlite3.connect(DB_PATH) as conn:
                    df = pd.read_sql_query("SELECT * FROM visitors ORDER BY id DESC", conn)
                st.dataframe(df, use_container_width=True)
                st.download_button(
                    "📥 Download CSV Data Pengunjung",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name="data_pengunjung_linearlab.csv",
                    mime="text/csv",
                )
            else:
                st.error("Password admin salah.")

    st.stop()
