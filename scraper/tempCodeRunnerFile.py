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
