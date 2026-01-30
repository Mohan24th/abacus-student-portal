from db import supabase


def attendance_exists(student_id, class_date):
    response = (
        supabase.table("attendance")
        .select("id")
        .eq("student_id", student_id)
        .eq("class_date", class_date.isoformat())
        .execute()
    )
    return len(response.data) > 0


def save_attendance(student_id, class_date, status):
    data = {
        "student_id": student_id,
        "class_date": class_date.isoformat(),
        "status": status
    }
    return supabase.table("attendance").insert(data).execute()
