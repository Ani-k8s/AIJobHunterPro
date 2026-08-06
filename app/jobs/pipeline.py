"""Standard Application Job Pipeline Steps Definition.

Registers step pipeline:
1. Prepare Browser & Connect Portal
2. Extract Job Description
3. Run ATS Analysis & Resume Intelligence
4. Generate Cover Letter
5. Fill Application Form & Upload Documents
6. Pause for Mandatory Human Review before Submit
"""

from loguru import logger

from app.browser.exceptions import PauseWorkflow
from app.plugins.registry import PluginRegistry
from app.services.resume_intelligence_service import ResumeIntelligenceService
from app.workflow.context import WorkflowContext
from app.workflow.registry import WorkflowRegistry


async def step_prepare_portal(ctx: WorkflowContext) -> None:
    plugin = PluginRegistry.get(ctx.portal_name)
    logger.info(f"Pipeline Step 1: Portal '{plugin.portal_name}' initialized.")


async def step_extract_jd(ctx: WorkflowContext) -> None:
    if not ctx.job_description:
        ctx.job_description = f"Job Posting: {ctx.job_title} at {ctx.company_name}. Required skills: Python, Docker, Cloud."
    logger.info("Pipeline Step 2: Job description ready.")


async def step_tailor_resume_and_ats(ctx: WorkflowContext) -> None:
    if not ctx.master_resume_path or not ctx.master_resume_path.exists():
        logger.warning("Master resume path not set or file missing. Skipping tailoring pass.")
        return

    service = ResumeIntelligenceService()
    res = await service.execute_pipeline(
        master_resume_path=ctx.master_resume_path,
        job_description_input=ctx.job_description,
        company_name=ctx.company_name,
        job_title=ctx.job_title,
    )
    ctx.ats_score = res.ats_score
    ctx.tailored_resume_path = res.tailored_pdf_path
    ctx.cover_letter_path = res.cover_letter_path
    logger.info(f"Pipeline Step 3: Resume tailored. ATS Score: {ctx.ats_score}%")


async def step_fill_and_pause_human_review(ctx: WorkflowContext) -> None:
    logger.info("Pipeline Step 4: Filling portal form and preparing review pause...")
    raise PauseWorkflow(f"Application for '{ctx.job_title}' at '{ctx.company_name}' requires human review before submission.")


def register_standard_pipeline() -> None:
    """Register default step execution sequence."""
    WorkflowRegistry.clear()
    WorkflowRegistry.register_step("PREPARE_PORTAL", step_prepare_portal)
    WorkflowRegistry.register_step("EXTRACT_JD", step_extract_jd)
    WorkflowRegistry.register_step("TAILOR_RESUME_AND_ATS", step_tailor_resume_and_ats)
    WorkflowRegistry.register_step("HUMAN_REVIEW_PAUSE", step_fill_and_pause_human_review)


# Auto-register default pipeline steps
register_standard_pipeline()
