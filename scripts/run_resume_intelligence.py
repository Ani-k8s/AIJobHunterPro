"""Executable CLI script for running the Resume Intelligence feature.

Allows instant execution of Master Resume parsing, ATS scoring, AI tailoring,
document generation (.docx, .pdf), cover letter generation, and SQLite persistence.
"""

import argparse
import asyncio
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from app.config.settings import get_settings
from app.database.database import get_db_manager
from app.database.session import get_async_session_factory
from app.services.resume_intelligence_service import ResumeIntelligenceService

console = Console()

SAMPLE_RESUME_TEXT = """
Alex Mercer
Email: alex.mercer@devops.io | Phone: +1-555-019-2834 | Location: San Francisco, CA
LinkedIn: linkedin.com/in/alexmercer-devops | GitHub: github.com/alexmercer

PROFESSIONAL SUMMARY
Results-driven DevOps & Cloud Engineer with 6+ years of experience automating CI/CD pipelines, managing Kubernetes clusters, and architecting AWS infrastructure.

TECHNICAL SKILLS
Languages & Scripting: Python, Bash, Go, SQL
Cloud & Infrastructure: AWS, Terraform, Docker, Kubernetes, Ansible, CloudFormation
CI/CD & Observability: GitHub Actions, Jenkins, Prometheus, Grafana, ArgoCD, Linux

WORK EXPERIENCE
Senior DevOps Engineer - CloudScale Technologies (2021 - Present)
- Designed and maintained production Kubernetes clusters hosting 40+ microservices on AWS EKS.
- Built automated IaC deployments using Terraform and Ansible, reducing environment provisioning time by 65%.
- Implemented Prometheus and Grafana monitoring stacks to achieve 99.99% system availability.

Cloud Infrastructure Engineer - DataSphere Systems (2018 - 2021)
- Automated multiregion AWS infrastructure releases using Python scripts and GitHub Actions.
- Optimized Docker container builds and security scanning, cutting deployment failure rates by 40%.
"""

DEFAULT_JD_TEXT = """
We are seeking a Senior DevOps / Site Reliability Engineer (SRE) to lead our cloud platform team.
Key Requirements:
- Deep expertise in AWS, Terraform, Docker, Kubernetes, and Helm.
- Hands-on experience with Python, FastAPI, CI/CD pipelines (ArgoCD / GitLab CI), and PostgreSQL.
- Strong knowledge of microservices architecture, Prometheus, Grafana, and system security.
- Ability to analyze ATS requirements and optimize automated infrastructure delivery.
"""


def ensure_sample_resume() -> Path:
    """Create a sample master resume text file if no file is specified."""
    sample_path = Path("data/resumes/sample_master_resume.txt")
    sample_path.parent.mkdir(parents=True, exist_ok=True)
    if not sample_path.exists():
        sample_path.write_text(SAMPLE_RESUME_TEXT.strip(), encoding="utf-8")
    return sample_path


async def run_cli() -> None:
    """Run CLI execution flow for Resume Intelligence."""
    parser = argparse.ArgumentParser(description="AI Job Hunter Pro - Resume Intelligence CLI")
    parser.add_argument("--resume", type=str, default=None, help="Path to Master Resume file (.pdf, .docx, .txt)")
    parser.add_argument("--jd", type=str, default=None, help="Raw Job Description text or URL")
    parser.add_argument("--job-title", type=str, default="Senior DevOps / SRE Engineer")
    parser.add_argument("--company", type=str, default="TechCorp Inc.")
    parser.add_argument("--model", type=str, default="qwen2.5:3b", help="Ollama LLM model tag")

    args = parser.parse_args()

    resume_path = Path(args.resume) if args.resume else ensure_sample_resume()
    jd_text = args.jd or DEFAULT_JD_TEXT
    model_name = args.model

    console.print(Panel("[bold cyan]AI Job Hunter Pro — Resume Intelligence Engine[/bold cyan]", border_style="cyan"))

    settings = get_settings()
    db_manager = get_db_manager(settings)
    await db_manager.init_schema()

    session_factory = get_async_session_factory(settings)

    async with session_factory() as session:
        service = ResumeIntelligenceService(model_name=model_name)
        result = await service.execute_pipeline(
            master_resume_path=resume_path,
            job_description_input=jd_text,
            company_name=args.company,
            job_title=args.job_title,
            db_session=session,
        )

        # Render Rich Results Table
        table = Table(title="Resume Intelligence Analytics Summary", border_style="magenta")
        table.add_column("Metric / Output", style="cyan", no_wrap=True)
        table.add_column("Value / Status", style="green")

        table.add_row("ATS Match Score", f"{result.ats_score}%")
        table.add_row("Matched Keywords", ", ".join(result.matched_keywords[:6]))
        table.add_row("Missing Keywords", ", ".join(result.missing_keywords[:6]))
        table.add_row("Tailored DOCX File", str(result.tailored_docx_path))
        table.add_row("Tailored PDF File", str(result.tailored_pdf_path))
        table.add_row("Cover Letter File", str(result.cover_letter_path))
        table.add_row("Database Record ID", str(result.db_record_id))
        table.add_row("Version Tag", result.version)

        console.print("\n", table)

        console.print("\n[bold yellow]Tailored Professional Summary:[/bold yellow]")
        console.print(Panel(result.tailored_summary, border_style="yellow"))


if __name__ == "__main__":
    asyncio.run(run_cli())
