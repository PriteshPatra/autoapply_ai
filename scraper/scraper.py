import json
import os
import requests
from bs4 import BeautifulSoup
import re
import datetime

# ----------------------
# Helper Functions
# ----------------------

def clean_text(text):
    return re.findall(r'\b\w+\b', text.lower())

skills = {
    "python": 2,
    "django": 3,
    "backend": 2,
    "api": 1
}

def score_job(title):
    words = clean_text(title)
    score = 0
    
    for skill, weight in skills.items():
        if skill in words:
            score += weight
            
    return score

# ----------------------
# SCRAPE DATA (REAL SITE)
# ----------------------

url = "https://weworkremotely.com/remote-jobs/search?term=python"

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

jobs = soup.find_all("li", class_="feature")  # 🔥 correct selector

print("Jobs found:", len(jobs))

# ----------------------
# LOAD EXISTING DATA
# ----------------------

file_path = "data/jobs.json"

try:
    with open(file_path, "r") as f:
        saved_jobs = json.load(f)
except (json.JSONDecodeError, FileNotFoundError):
    saved_jobs = []

# Create set of existing job IDs
existing_ids = set(job["id"] for job in saved_jobs)

# ----------------------
# PROCESS JOBS
# ----------------------

matched_jobs = []
seen_jobs = set()

for job in jobs:
    title_tag = job.find("span", class_="title")
    company_tag = job.find("span", class_="company")
    link_tag = job.find("a", href=True)

    if title_tag and company_tag and link_tag:
        title_text = title_tag.text.strip()
        company_text = company_tag.text.strip()

        apply_link = "https://weworkremotely.com" + link_tag["href"]

        print("DEBUG:", title_text)  # 🔥 debug

        score = score_job(title_text)
        job_id = f"{title_text}-{company_text}"

        if job_id not in seen_jobs and job_id not in existing_ids and score > 0:
            seen_jobs.add(job_id)

            matched_jobs.append({
                "id": job_id,
                "title": title_text,
                "company": company_text,
                "score": score,
                "apply_link": apply_link,
                "applied": False,
                "created_at": datetime.datetime.now().isoformat()
            })

# ----------------------
# SAVE DATA
# ----------------------

saved_jobs.extend(matched_jobs)

with open(file_path, "w") as f:
    json.dump(saved_jobs, f, indent=4)

# ----------------------
# PRINT OUTPUT
# ----------------------

matched_jobs.sort(key=lambda x: x["score"], reverse=True)

for job in matched_jobs[:10]:
    print(f"🔥 {job['title']} | {job['company']} | Score: {job['score']}")