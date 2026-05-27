import json
import sys

file_path = "data/jobs.json"

# Load jobs
with open(file_path, "r") as f:
    jobs = json.load(f)

# Check command
if len(sys.argv) < 2:
    print("Usage:")
    print("  python tracker.py apply <job_id>")
    print("  python tracker.py list")
    exit()

command = sys.argv[1]

# ----------------------
# APPLY JOB
# ----------------------
if command == "apply":
    if len(sys.argv) < 3:
        print("❌ Provide job_id")
        exit()

    job_id = sys.argv[2]
    found = False

    for job in jobs:
        if job["id"] == job_id:
            job["applied"] = True
            found = True
            print(f"✅ Marked as applied: {job['title']}")
            break

    if not found:
        print("❌ Job not found")

# ----------------------
# LIST UNAPPLIED JOBS
# ----------------------
elif command == "list":
    print("\n📋 Unapplied Jobs:\n")

    count = 0
    for job in jobs:
        if not job["applied"]:
            print(f"🔥 {job['title']} | {job['company']} | Score: {job['score']}")
            count += 1

    if count == 0:
        print("✅ All jobs applied!")

# ----------------------
# SAVE DATA
# ----------------------
with open(file_path, "w") as f:
    json.dump(jobs, f, indent=4)