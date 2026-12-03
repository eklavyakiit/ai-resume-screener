import time
from .schemas import JobD, Resume, MatchResult
from .prompts import job_prompt, resume_prompt, match_prompt
from .readers import read_resume

def parse_job(client, text):
    return client.extract(JobD, job_prompt(text))

def parse_resume(client, text):
    return client.extract(Resume, resume_prompt(text))

def final_score(client, job, resume):
    return client.extract(MatchResult, match_prompt(job, resume))

def screen_folder(client, job_text, folder, delay=5):
    job = parse_job(client, job_text)
    results, errors = [], []
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.suffix.lower() not in {".pdf", ".docx"}:
            continue
        try:
            text = read_resume(path)
            time.sleep(delay)
            resume = parse_resume(client, text)
            time.sleep(delay)
            result = final_score(client, job, resume)
            results.append({"file": path.name, **result.model_dump()})
        except Exception as exc:
            errors.append({"file": path.name, "error_type": type(exc).__name__})
    results.sort(key=lambda item: item["score"], reverse=True)
    return {"job": job.model_dump(), "results": results, "errors": errors}
