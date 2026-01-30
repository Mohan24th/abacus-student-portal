import streamlit as st

# Hardcoded admin credentials (MVP)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "abacus123"


def login():
    st.subheader("🔐 Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            st.session_state.logged_in = True
            st.success("Login successful ✅")
            st.rerun()
        else:
            st.error("Invalid username or password ❌")


def logout():
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
