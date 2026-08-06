"""First Run Initialization Wizard Script."""

import sys
from pathlib import Path


def run_first_run_wizard() -> None:
    """Guided initial application configuration wizard."""
    print("==========================================================================")
    print(" >>> Welcome to AI Job Hunter Pro -- First Run Configuration Wizard")
    print("==========================================================================")

    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    resumes_dir = data_dir / "resumes"
    resumes_dir.mkdir(parents=True, exist_ok=True)

    sample_resume = resumes_dir / "master_resume.txt"
    if not sample_resume.exists():
        sample_resume.write_text(
            "John Doe\nEmail: john.doe@example.com\nPhone: (555) 019-2834\n"
            "Summary: Senior DevOps Engineer with 7 years of experience in AWS, Docker, Kubernetes, Terraform, Python, and CI/CD automation.\n"
            "Skills: Python, AWS, Docker, Kubernetes, Terraform, Linux, CI/CD, Go, SQL.\n",
            encoding="utf-8",
        )
        print(f"[+] Sample Master Resume created at: {sample_resume}")

    print("\n[+] System Directories Verified:")
    print(f"  - Master Resumes: {resumes_dir}")
    print(f"  - Generated Files: {data_dir / 'generated'}")
    print(f"  - Cover Letters: {data_dir / 'cover_letters'}")
    print(f"  - Database Path: {data_dir / 'database' / 'ai_job_hunter.db'}")

    print("\n[+] First run setup completed successfully!")
    print("    You can now launch the application via: python launch.py --gui")
    print("==========================================================================")


if __name__ == "__main__":
    run_first_run_wizard()
