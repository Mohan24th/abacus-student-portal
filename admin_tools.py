from db import supabase


def clear_attendance(start_date=None, end_date=None):
    query = supabase.table("attendance").delete()

    if start_date and end_date:
        query = (
            query
            .gte("class_date", start_date)
            .lte("class_date", end_date)
        )

    return query.execute()


def clear_marks(start_date=None, end_date=None):
    query = supabase.table("marks").delete()

    if start_date and end_date:
        query = (
            query
            .gte("week_date", start_date)
            .lte("week_date", end_date)
        )

    return query.execute()
