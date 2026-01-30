from db import supabase


def add_student(roll_no, name):
    data = {
        "roll_no": roll_no,
        "name": name
    }
    return supabase.table("students").insert(data).execute()


def get_active_students():
    return supabase.table("students").select("*").eq("active", True).execute()


def update_student(student_id, roll_no, name):
    return (
        supabase.table("students")
        .update({"roll_no": roll_no, "name": name})
        .eq("id", student_id)
        .execute()
    )


def deactivate_student(student_id):
    return (
        supabase.table("students")
        .update({"active": False})
        .eq("id", student_id)
        .execute()
    )
