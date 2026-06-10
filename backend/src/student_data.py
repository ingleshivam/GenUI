from typing import TypedDict

STUDENTS = [
    {"id": 1,  "name": "Aarav Shah",     "math": 88, "science": 92, "english": 75, "history": 80, "attendance": 95, "status": "Pass"},
    {"id": 2,  "name": "Priya Mehta",    "math": 45, "science": 50, "english": 60, "history": 55, "attendance": 72, "status": "Fail"},
    {"id": 3,  "name": "Rohan Verma",    "math": 78, "science": 65, "english": 82, "history": 70, "attendance": 88, "status": "Pass"},
    {"id": 4,  "name": "Sneha Patil",    "math": 92, "science": 95, "english": 90, "history": 88, "attendance": 98, "status": "Pass"},
    {"id": 5,  "name": "Karan Joshi",    "math": 38, "science": 42, "english": 55, "history": 40, "attendance": 60, "status": "Fail"},
    {"id": 6,  "name": "Ananya Iyer",    "math": 70, "science": 78, "english": 85, "history": 72, "attendance": 91, "status": "Pass"},
    {"id": 7,  "name": "Vikram Nair",    "math": 55, "science": 48, "english": 52, "history": 58, "attendance": 65, "status": "Fail"},
    {"id": 8,  "name": "Divya Sharma",   "math": 84, "science": 80, "english": 76, "history": 88, "attendance": 93, "status": "Pass"},
    {"id": 9,  "name": "Arjun Gupta",    "math": 60, "science": 62, "english": 58, "history": 65, "attendance": 78, "status": "Pass"},
    {"id": 10, "name": "Meera Reddy",    "math": 42, "science": 38, "english": 45, "history": 50, "attendance": 55, "status": "Fail"},
    {"id": 11, "name": "Siddharth Rao",  "math": 95, "science": 90, "english": 88, "history": 92, "attendance": 97, "status": "Pass"},
    {"id": 12, "name": "Kavya Nambiar",  "math": 72, "science": 68, "english": 79, "history": 74, "attendance": 85, "status": "Pass"},
    {"id": 13, "name": "Rahul Desai",    "math": 48, "science": 52, "english": 40, "history": 45, "attendance": 62, "status": "Fail"},
    {"id": 14, "name": "Pooja Singh",    "math": 81, "science": 76, "english": 83, "history": 79, "attendance": 90, "status": "Pass"},
    {"id": 15, "name": "Aditya Kumar",   "math": 67, "science": 71, "english": 65, "history": 69, "attendance": 82, "status": "Pass"},
]


def get_pass_fail_data() -> dict:
    pass_count = sum(1 for s in STUDENTS if s["status"] == "Pass")
    fail_count = sum(1 for s in STUDENTS if s["status"] == "Fail")
    return {
        "data": [
            {"name": "Pass", "value": pass_count},
            {"name": "Fail", "value": fail_count},
        ]
    }


def get_subject_averages() -> dict:
    subjects = ["math", "science", "english", "history"]
    return {
        "data": [
            {
                "subject": sub.capitalize(),
                "average": round(sum(s[sub] for s in STUDENTS) / len(STUDENTS)),
            }
            for sub in subjects
        ]
    }


def get_attendance_distribution() -> dict:
    bands = [
        ("90-100%", lambda a: a >= 90),
        ("75-89%",  lambda a: 75 <= a < 90),
        ("60-74%",  lambda a: 60 <= a < 75),
        ("Below 60%", lambda a: a < 60),
    ]
    return {
        "data": [
            {"range": label, "count": sum(1 for s in STUDENTS if fn(s["attendance"]))}
            for label, fn in bands
        ]
    }


def get_top_students(n: int = 5) -> dict:
    ranked = sorted(
        STUDENTS,
        key=lambda s: (s["math"] + s["science"] + s["english"] + s["history"]) / 4,
        reverse=True,
    )[:n]
    return {
        "rows": [
            {
                "name": s["name"],
                "average": round((s["math"] + s["science"] + s["english"] + s["history"]) / 4),
                "status": s["status"],
            }
            for s in ranked
        ],
        "columns": ["Name", "Average", "Status"],
    }


def get_summary_stats() -> dict:
    pass_count = sum(1 for s in STUDENTS if s["status"] == "Pass")
    fail_count = len(STUDENTS) - pass_count
    avg_attendance = round(sum(s["attendance"] for s in STUDENTS) / len(STUDENTS))
    subjects = ["math", "science", "english", "history"]
    overall_avg = round(
        sum(s[sub] for s in STUDENTS for sub in subjects) / (len(STUDENTS) * len(subjects))
    )
    return {
        "stats": [
            {"label": "Total Students", "value": str(len(STUDENTS)), "color": "blue"},
            {"label": "Passed",         "value": str(pass_count),    "color": "green"},
            {"label": "Failed",         "value": str(fail_count),    "color": "red"},
            {"label": "Avg Attendance", "value": f"{avg_attendance}%", "color": "yellow"},
            {"label": "Overall Avg",    "value": str(overall_avg),   "color": "blue"},
        ]
    }


INTENT_DATA_MAP = {
    "pie_chart":   get_pass_fail_data,
    "bar_chart":   get_subject_averages,
    "attendance":  get_attendance_distribution,
    "leaderboard": get_top_students,
    "stat_cards":  get_summary_stats,
}
