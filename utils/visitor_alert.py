import smtplib
from datetime import datetime
from email.message import EmailMessage
import streamlit as st

def send_login_email(nama, email_pengunjung):
    try:
        sender = st.secrets["ALERT_EMAIL"].strip()
        app_password = st.secrets["ALERT_APP_PASSWORD"].replace(" ", "").strip()
        receiver = st.secrets.get("ALERT_RECEIVER", "rojerdanuarta@gmail.com").strip()
    except Exception as e:
        return False, f"Secrets belum terbaca: {e}"

    if "xxxx" in app_password.lower() or len(app_password) < 16:
        return False, "ALERT_APP_PASSWORD masih contoh/salah. Ganti dengan 16 huruf App Password dari Google."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        ua = st.context.headers.get("User-Agent", "Tidak diketahui")
    except Exception:
        ua = "Tidak diketahui"

    msg = EmailMessage()
    msg["Subject"] = f"[LinearLab] Pengunjung Login: {nama} ({now})"
    msg["From"] = sender
    msg["To"] = receiver
    msg.set_content(
        f"Halo,\n\n"
        f"Ada pengunjung baru yang login ke web LinearLab / graph_app kamu.\n\n"
        f"Nama       : {nama}\n"
        f"Email      : {email_pengunjung}\n"
        f"Waktu      : {now}\n"
        f"Perangkat  : {ua}\n"
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
            smtp.login(sender, app_password)
            smtp.send_message(msg)
        return True, "OK"
    except Exception as e:
        return False, f"Gagal kirim SMTP: {e}"

def require_login():
    if st.session_state.get("logged_in", False):
        return True

    st.title("🔐 Masuk ke LinearLab")
    st.write("Silakan isi nama dan email kamu dulu untuk mengakses fitur web.")

    with st.form("login_gate_form"):
        nama = st.text_input("Nama Lengkap", placeholder="Contoh: Budi")
        email_user = st.text_input("Email Aktif", placeholder="Contoh: budi@gmail.com")
        submit = st.form_submit_button("Masuk", type="primary", use_container_width=True)

        if submit:
            if not nama.strip() or "@" not in email_user:
                st.warning("Isi nama dan format email yang benar.")
            else:
                ok, info = send_login_email(nama.strip(), email_user.strip())
                if ok:
                    st.session_state["logged_in"] = True
                    st.session_state["user_name"] = nama.strip()
                    st.session_state["user_email"] = email_user.strip()
                    st.rerun()
                else:
                    st.error(f"Notifikasi email gagal: {info}")

    st.stop()
