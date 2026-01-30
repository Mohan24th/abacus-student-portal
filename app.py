import streamlit as st
from auth import login, logout
from students import (
    add_student,
    get_active_students,
    update_student,
    deactivate_student,
)

st.set_page_config(page_title="Abacus Portal", layout="centered")

# Session init
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

st.title("🧮 Abacus Student Management Portal")

# Login gate
if not st.session_state.logged_in:
    login()
    st.stop()

# Sidebar
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Students","Attendance", "Marks", "Reports","Admin Tools"]
)

logout()

# ---------------- STUDENTS PAGE ---------------- #
if menu == "Students":
    st.header("👦 Student Management")

    # --- Add Student ---
    with st.form("add_student_form"):
        st.subheader("➕ Add Student")
        roll_no = st.text_input("Roll No")
        name = st.text_input("Student Name")
        submitted = st.form_submit_button("Add Student")

        if submitted:
            if roll_no and name:
                add_student(roll_no, name)
                st.success("Student added successfully ✅")
                st.rerun()
            else:
                st.error("All fields are required ❌")

    st.divider()

    # --- View Students ---
    st.subheader("📋 Active Students")
    response = get_active_students()
    students = response.data

    if not students:
        st.info("No students found")
    else:
        for student in students:
            with st.expander(f"{student['roll_no']} - {student['name']}"):
                new_roll = st.text_input(
                    "Roll No",
                    student["roll_no"],
                    key=f"roll_{student['id']}"
                )
                new_name = st.text_input(
                    "Name",
                    student["name"],
                    key=f"name_{student['id']}"
                )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("Update", key=f"update_{student['id']}"):
                        update_student(student["id"], new_roll, new_name)
                        st.success("Updated successfully ✅")
                        st.rerun()

                with col2:
                    if st.button("Deactivate", key=f"del_{student['id']}"):
                        deactivate_student(student["id"])
                        st.warning("Student deactivated ⚠️")
                        st.rerun()

# ---------------- ATTENDANCE PAGE ---------------- #
if menu == "Attendance":
    st.header("📅 Weekly Attendance")

    class_date = st.date_input("Select Class Date")

    response = get_active_students()
    students = response.data

    if not students:
        st.info("No active students found")
    else:
        attendance_data = {}

        st.subheader("Mark Attendance")

        for student in students:
            status = st.radio(
                f"{student['roll_no']} - {student['name']}",
                ["Present", "Absent"],
                horizontal=True,
                key=f"att_{student['id']}"
            )
            attendance_data[student["id"]] = status

        if st.button("Save Attendance"):
            for student_id, status in attendance_data.items():
                from attendance import attendance_exists, save_attendance

                if not attendance_exists(student_id, class_date):
                    save_attendance(student_id, class_date, status)

            st.success("Attendance saved successfully ✅")
            st.rerun()

# ---------------- MARKS PAGE ---------------- #
if menu == "Marks":
    st.header("🧮 Weekly Marks Entry")

    week_date = st.date_input("Select Week Date")
    level = st.selectbox(
        "Select Level",
        ["Level 1", "Level 2", "Level 3"]
    )

    response = get_active_students()
    students = response.data

    if not students:
        st.info("No active students found")
    else:
        marks_data = {}

        st.subheader("Enter Marks (Each out of 10)")

        for student in students:
            st.markdown(f"**{student['roll_no']} - {student['name']}**")

            col1, col2, col3 = st.columns(3)

            with col1:
                abacus = st.number_input(
                    "Abacus",
                    0, 10, 0,
                    key=f"ab_{student['id']}"
                )
            with col2:
                visual = st.number_input(
                    "Visual",
                    0, 10, 0,
                    key=f"vi_{student['id']}"
                )
            with col3:
                md = st.number_input(
                    "MD",
                    0, 10, 0,
                    key=f"md_{student['id']}"
                )

            total = abacus + visual + md
            st.caption(f"Total: {total} / 30")

            marks_data[student["id"]] = (abacus, visual, md)

            st.divider()

        if st.button("Save Marks"):
            from marks import marks_exists, save_marks

            for student_id, values in marks_data.items():
                ab, vi, md = values

                if not marks_exists(student_id, week_date):
                    save_marks(student_id, week_date, ab, vi, md, level)

            st.success("Marks saved successfully ✅")
            st.rerun()
# ---------------- REPORTS PAGE ---------------- #
if menu == "Reports":
    import pandas as pd
    from datetime import date
    from reports import get_monthly_attendance, get_monthly_marks

    st.header("📊 Monthly Reports")

    month = st.selectbox(
        "Select Month",
        list(range(1, 13)),
        format_func=lambda x: date(1900, x, 1).strftime("%B")
    )

    year = st.number_input("Year", value=date.today().year)

    month_start = date(year, month, 1)
    if month == 12:
        month_end = date(year, 12, 31)
    else:
        month_end = date(year, month + 1, 1)

    students = get_active_students().data
    attendance = get_monthly_attendance(month_start, month_end)
    marks = get_monthly_marks(month_start, month_end)

    if not students:
        st.info("No students found")
        st.stop()

    report = []

    for student in students:
        sid = student["id"]

        total_classes = sum(1 for a in attendance if a["student_id"] == sid)
        present_count = sum(
            1 for a in attendance
            if a["student_id"] == sid and a["status"] == "Present"
        )

        attendance_pct = (
            (present_count / total_classes) * 100
            if total_classes > 0 else 0
        )

        student_marks = [m["total"] for m in marks if m["student_id"] == sid]
        avg_marks = (
            sum(student_marks) / len(student_marks)
            if student_marks else 0
        )

        report.append({
            "Roll No": student["roll_no"],
            "Name": student["name"],
            "Classes Attended": f"{present_count}/{total_classes}",
            "Attendance %": round(attendance_pct, 2),
            "Avg Marks (30)": round(avg_marks, 2)
        })

    df = pd.DataFrame(report)

    st.subheader("📋 Monthly Summary")
    st.dataframe(df, use_container_width=True)
# ---------------- ADMIN TOOLS ---------------- #
if menu == "Admin Tools":
    from datetime import date
    from admin_tools import clear_attendance, clear_marks

    st.header("🧹 Admin Tools")
    st.warning("⚠️ These actions permanently delete data.")

    data_type = st.radio(
        "Select Data Type",
        ["Attendance", "Marks"]
    )

    scope = st.radio(
        "Delete Scope",
        ["Entire Data", "Specific Month"]
    )

    start_date = end_date = None

    if scope == "Specific Month":
        month = st.selectbox(
            "Month",
            list(range(1, 13)),
            format_func=lambda x: date(1900, x, 1).strftime("%B")
        )
        year = st.number_input("Year", value=date.today().year)

        start_date = date(year, month, 1)
        end_date = (
            date(year, month + 1, 1)
            if month < 12 else date(year, 12, 31)
        )

    st.divider()

    confirm = st.checkbox("I understand this action is irreversible")

    if st.button("🗑️ Clear Selected Data"):
        if not confirm:
            st.error("Please confirm before proceeding")
        else:
            if data_type == "Attendance":
                clear_attendance(
                    start_date.isoformat() if start_date else None,
                    end_date.isoformat() if end_date else None
                )
                st.success("Attendance data cleared successfully ✅")

            if data_type == "Marks":
                clear_marks(
                    start_date.isoformat() if start_date else None,
                    end_date.isoformat() if end_date else None
                )
                st.success("Marks data cleared successfully ✅")

            st.rerun()
