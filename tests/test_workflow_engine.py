"""Unit tests for Workflow Engine."""

import asyncio
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.jobs.pipeline import register_standard_pipeline
from app.workflow.engine import WorkflowEngine
from app.workflow.state import WorkflowState


class TestWorkflowEngine(unittest.TestCase):
    """Test suite for Workflow Engine pipeline execution."""

    def setUp(self):
        register_standard_pipeline()

    def test_workflow_pipeline_execution_and_pause(self):
        """Test running a workflow and ensuring it pauses for human review as expected."""
        tmp_dir = Path("data/cache/test_tmp")
        tmp_dir.mkdir(parents=True, exist_ok=True)
        resume_file = tmp_dir / "test_resume.txt"
        resume_file.write_text("John Doe\nPython, Docker, AWS\nCloud Engineer", encoding="utf-8")

        async def run_test():
            engine = WorkflowEngine()
            result = await engine.run_workflow(
                job_url="https://example.com/job/123",
                company_name="TestCorp",
                job_title="DevOps Engineer",
                master_resume_path=resume_file,
                portal_name="linkedin",
            )

            self.assertEqual(result.state, WorkflowState.PAUSED_FOR_REVIEW)
            self.assertEqual(result.job_title, "DevOps Engineer")
            self.assertEqual(result.company_name, "TestCorp")

        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
