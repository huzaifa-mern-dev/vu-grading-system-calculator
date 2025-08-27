import json

DATA_FILE = "vu_subjects.json"

# -------------------------
# VU grading (percentage -> GP, Grade)
# -------------------------
def get_gp_and_grade(percentage):
    if percentage >= 85: return 4.0, "A"
    elif percentage >= 80: return 3.7, "A-"
    elif percentage >= 75: return 3.3, "B+"
    elif percentage >= 71: return 3.0, "B"
    elif percentage >= 68: return 2.7, "B-"
    elif percentage >= 64: return 2.3, "C+"
    elif percentage >= 61: return 2.0, "C"
    elif percentage >= 58: return 1.7, "C-"
    elif percentage >= 55: return 1.3, "D+"
    elif percentage >= 50: return 1.0, "D"
    else: return 0.0, "F"

# -------------------------
# Storage helpers
# -------------------------
def load_subjects():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_subjects(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# -------------------------
# One subject calculation (activities -> final %)
# -------------------------
def calc_subject_interactive():
    subject = input("Subject Code/Name: ").strip()
    try:
        credit_hours = float(input("Credit Hours (e.g., 3): ").strip())
    except ValueError:
        credit_hours = 3.0

    try:
        n = int(input("Number of activities (Quiz/Assign/GDB/Mid/Final etc.): ").strip())
    except ValueError:
        n = 5

    activities = []
    total_weight = 0.0
    final_percentage = 0.0

    for i in range(n):
        print(f"\nActivity {i+1}")
        name = input("  Name (e.g., Quiz): ").strip() or f"Activity {i+1}"
        weight = float(input("  Weightage % (e.g., 4 for 4%): ").strip())
        total = float(input("  Total Marks (e.g., 40): ").strip())
        obtained = float(input("  Obtained Marks (e.g., 25): ").strip())
        percent = (obtained / total) * 100 if total > 0 else 0.0
        score = (percent * weight) / 100.0

        activities.append({
            "name": name,
            "weightage": weight,
            "total": total,
            "obtained": obtained,
            "percentage": round(percent, 4),
            "score": round(score, 4)
        })

        total_weight += weight
        final_percentage += score

    # Optional sanity check
    if abs(total_weight - 100.0) > 1e-6:
        print(f"\n⚠️ Warning: Total weightage = {total_weight}%, ideally 100%.")

    gp, grade = get_gp_and_grade(final_percentage)

    subject_record = {
        "subject": subject,
        "credit_hours": credit_hours,
        "final_percentage": round(final_percentage, 2),
        "grade": grade,
        "grade_point": gp,
        "activities": activities
    }

    return subject_record

# -------------------------
# Print helpers
# -------------------------
def print_subject(record):
    print(f"\n===== {record['subject']} =====")
    print("Activity\tObtained/Total\t%\tWeight\tScore")
    for a in record["activities"]:
        print(f"{a['name']}\t{a['obtained']}/{a['total']}\t{a['percentage']}%\t{a['weightage']}%\t{a['score']}")
    print(f"\nFinal %: {record['final_percentage']}% | Grade: {record['grade']} | GP: {record['grade_point']} | CH: {record['credit_hours']}")

def print_all_subjects(subjects):
    if not subjects:
        print("\nNo saved subjects yet.")
        return
    print("\n==== Saved Subjects ====")
    for r in subjects:
        print(f"- {r['subject']}: {r['final_percentage']}% | {r['grade']} (GP {r['grade_point']}) | CH {r['credit_hours']}")

# -------------------------
# Overall GPA (credit-hour weighted)
# -------------------------
def overall_gpa(subjects):
    if not subjects:
        return 0.0
    total_points = 0.0
    total_ch = 0.0
    for s in subjects:
        total_points += s["grade_point"] * s["credit_hours"]
        total_ch += s["credit_hours"]
    return round(total_points / total_ch, 2) if total_ch > 0 else 0.0

# -------------------------
# Menu
# -------------------------
def main():
    print("=== VU Result Calculator (per-subject save, overall GPA) ===")
    subjects = load_subjects()

    while True:
        print("\nMenu:")
        print("1) Add/Calculate ONE subject (and save)")
        print("2) List saved subjects")
        print("3) Show overall GPA")
        print("4) Exit")

        choice = input("Choose: ").strip()
        if choice == "1":
            rec = calc_subject_interactive()
            print_subject(rec)
            subjects.append(rec)
            save_subjects(subjects)
            print("\n✅ Saved to file:", DATA_FILE)

        elif choice == "2":
            print_all_subjects(subjects)

        elif choice == "3":
            gpa = overall_gpa(subjects)
            print_all_subjects(subjects)
            print(f"\n🎓 Overall GPA (weighted by CH): {gpa}")

        elif choice == "4":
            print("\nBye! 👋")
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    main()
