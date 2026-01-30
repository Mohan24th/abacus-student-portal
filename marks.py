from db import supabase



def marks_exists(student_id, week_date):
    response = (
        supabase.table("marks")
        .select("id")
        .eq("student_id", student_id)
        .eq("week_date", week_date.isoformat())
        .execute()
    )
    return len(response.data) > 0


def save_marks(student_id, week_date, abacus, visual, md, level):
    total = abacus + visual + md
    data = {
        "student_id": student_id,
        "week_date": week_date.isoformat(),
        "abacus": abacus,
        "visual": visual,
        "md": md,
        "total": total,
        "level": level
    }
    return supabase.table("marks").insert(data).execute()
