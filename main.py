import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Educational resume evidence comparison")
    parser.add_argument("--job", type=Path, default=Path("examples/job_description.txt"))
    parser.add_argument("--resumes", type=Path, default=Path("resumes"))
    parser.add_argument("--output", type=Path, default=Path("outputs/results.json"))
    parser.add_argument("--delay", type=float, default=5)
    parser.add_argument("--demo", action="store_true", help="Show synthetic output without API calls")
    args = parser.parse_args()
    if args.demo:
        report = json.loads(Path("examples/demo_result.json").read_text(encoding="utf-8"))
    else:
        if args.delay < 0:
            parser.error("--delay must be non-negative")
        if not args.resumes.is_dir():
            parser.error("Resume folder does not exist")
        from screening.llm import GroqJSON
        from screening.pipeline import screen_folder
        report = screen_folder(GroqJSON(), args.job.read_text(encoding="utf-8"), args.resumes, args.delay)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(report['results'])} comparisons to {args.output}")
    for item in report["results"]:
        print(f"{item['file']}: {item['score']}% documented fit")
    if report["errors"]:
        print(f"{len(report['errors'])} documents could not be processed.")

if __name__ == "__main__":
    main()
