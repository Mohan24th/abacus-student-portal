from db import supabase
import pandas as pd


def get_monthly_attendance(month_start, month_end):
    response = (
        supabase.table("attendance")
        .select("student_id, status")
        .gte("class_date", month_start)
        .lte("class_date", month_end)
        .execute()
    )
    return response.data


def get_monthly_marks(month_start, month_end):
    response = (
        supabase.table("marks")
        .select("student_id, total")
        .gte("week_date", month_start)
        .lte("week_date", month_end)
        .execute()
    )
    return response.data
