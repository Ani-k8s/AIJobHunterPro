"""Workflow Engine Main Orchestrator Facade Module."""

from datetime import datetime, timezone
from pathlib import Path

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.workflow.context import WorkflowContext
from app.workflow.executor import WorkflowExecutor
from app.workflow.history import WorkflowHistoryRecord
from app.workflow.result import WorkflowResult
from app.workflow.state import WorkflowState


class WorkflowEngine:
    """Facade for running, pausing, resuming, and persisting application workflows."""

    async def run_workflow(
        self,
        job_url: str,
        company_name: str,
        job_title: str,
        master_resume_path: Path,
        portal_name: str = "linkedin",
        job_description: str = "",
        db_session: AsyncSession | None = None,
    ) -> WorkflowResult:
        context = WorkflowContext(
            job_url=job_url,
            company_name=company_name,
            job_title=job_title,
            portal_name=portal_name,
            master_resume_path=master_resume_path,
            job_description=job_description,
        )

        executor = WorkflowExecutor(context)
        final_ctx = await executor.execute_all()

        result = WorkflowResult(
            workflow_id=final_ctx.workflow_id,
            state=final_ctx.state,
            job_title=final_ctx.job_title,
            company_name=final_ctx.company_name,
            ats_score=final_ctx.ats_score,
            tailored_resume_path=final_ctx.tailored_resume_path,
            cover_letter_path=final_ctx.cover_letter_path,
            screenshot_path=final_ctx.screenshot_path,
            completed_at=datetime.now(timezone.utc),
            error_message="; ".join(final_ctx.errors) if final_ctx.errors else None,
        )

        if db_session is not None:
            try:
                record = WorkflowHistoryRecord(
                    workflow_id=result.workflow_id,
                    job_title=result.job_title,
                    company_name=result.company_name,
                    job_url=final_ctx.job_url,
                    portal_name=final_ctx.portal_name,
                    state=result.state.value,
                    ats_score=result.ats_score,
                    tailored_resume_path=str(result.tailored_resume_path) if result.tailored_resume_path else None,
                    cover_letter_path=str(result.cover_letter_path) if result.cover_letter_path else None,
                    screenshot_path=str(result.screenshot_path) if result.screenshot_path else None,
                    completed_at=result.completed_at,
                    error_message=result.error_message,
                )
                db_session.add(record)
                await db_session.commit()
                logger.info(f"Persisted workflow history record: {result.workflow_id}")
            except Exception as err:
                logger.warning(f"Failed to persist workflow history to DB: {err}")

        return result
