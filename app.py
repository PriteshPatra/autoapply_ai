from openai import OpenAI
from flask import Flask, render_template, redirect, request
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from flask import send_file
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import io
import json


app = Flask(__name__)

client = OpenAI(api_key="")

file_path = "data/jobs.json"

@app.route("/")
def home():
    with open(file_path, "r") as f:
        jobs = json.load(f)

    search_query = request.args.get("search", "").lower()
    filter_type = request.args.get("filter", "all")

    # 🔍 Search filter
    if search_query:
        jobs = [
            job for job in jobs
            if search_query in job["title"].lower()
            or search_query in job["company"].lower()
        ]

    # 🎯 Status filter
    if filter_type == "applied":
        jobs = [job for job in jobs if job["applied"]]
    elif filter_type == "unapplied":
        jobs = [job for job in jobs if not job["applied"]]

    # Sort
    jobs.sort(key=lambda x: x["score"], reverse=True)

    total = len(jobs)
    applied = sum(1 for job in jobs if job["applied"])
    pending = total - applied

    return render_template(
        "index.html",
        jobs=jobs,
        total=total,
        applied=applied,
        pending=pending,
        search_query=search_query,
        filter_type=filter_type
    )

@app.route("/applied")
def applied():
    with open(file_path, "r") as f:
        jobs = json.load(f)

    applied_jobs = [job for job in jobs if job["applied"]]

    return render_template("index.html", jobs=applied_jobs)

@app.route("/unapplied")
def unapplied():
    with open(file_path, "r") as f:
        jobs = json.load(f)

    unapplied_jobs = [job for job in jobs if not job["applied"]]

    return render_template("index.html", jobs=unapplied_jobs)

@app.route("/apply/<job_id>")
def apply(job_id):
    with open(file_path, "r") as f:
        jobs = json.load(f)

    for job in jobs:
        if job["id"] == job_id:
            job["applied"] = True
            break

    with open(file_path, "w") as f:
        json.dump(jobs, f, indent=4)

    return redirect("/")


@app.route("/auto_apply/<job_id>")
def auto_apply(job_id):
    driver = webdriver.Chrome()

    # 🔥 Open demo form
    driver.get("https://www.selenium.dev/selenium/web/web-form.html")

    time.sleep(2)

    # 🔥 Autofill step-by-step (visible for demo)
    driver.find_element(By.NAME, "my-text").send_keys("Pritesh Patra")
    time.sleep(1)

    driver.find_element(By.NAME, "my-password").send_keys("StrongPassword123")
    time.sleep(1)

    driver.find_element(By.NAME, "my-textarea").send_keys("I am applying for this role.")
    time.sleep(1)

    driver.find_element(By.NAME, "my-check").click()
    time.sleep(1)

    # Optional submit
    driver.find_element(By.CSS_SELECTOR, "button").click()

    return "✅ Auto Apply Demo Completed"

@app.route("/generate/<job_id>")
def generate(job_id):
    with open(file_path, "r") as f:
        jobs = json.load(f)

    selected_job = None

    for job in jobs:
        if job["id"] == job_id:
            selected_job = job
            break

    if not selected_job:
        return "Job not found"

    # 🔥 Smart template logic
    if "django" in selected_job["title"].lower():
        extra = "I have hands-on experience building Django-based web applications."
    else:
        extra = "I have strong backend development experience."

    cover_letter = f"""
Dear Hiring Manager,

I am excited to apply for the position of {selected_job['title']} at {selected_job['company']}.

With a strong foundation in Python, Django, and backend development, I have built projects that focus on automation, data processing, and real-world problem solving.

{extra}

I am particularly interested in this role because it aligns with my passion for building scalable and efficient systems.

I would love the opportunity to contribute to your team and further develop my skills.

Thank you for your time and consideration.

Sincerely,  
Pritesh Patra
"""

    return f"<pre>{cover_letter}</pre>"

@app.route("/download/<job_id>")
def download(job_id):
    with open(file_path, "r") as f:
        jobs = json.load(f)

    selected_job = None

    for job in jobs:
        if job["id"] == job_id:
            selected_job = job
            break

    if not selected_job:
        return "Job not found"

    # Same logic as generator
    if "django" in selected_job["title"].lower():
        extra = "I have hands-on experience building Django-based web applications."
    else:
        extra = "I have strong backend development experience."

    cover_letter = f"""
Dear Hiring Manager,

I am excited to apply for the position of {selected_job['title']} at {selected_job['company']}.

With a strong foundation in Python, Django, and backend development, I have built projects that focus on automation and real-world problem solving.

{extra}

I am eager to contribute and grow within your organization.

Sincerely,  
Pritesh Patra
"""

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()

    story = [Paragraph(cover_letter, styles["Normal"])]
    doc.build(story)

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="cover_letter.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)
