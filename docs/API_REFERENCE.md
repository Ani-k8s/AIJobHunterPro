# 📚 AI Job Hunter Pro — API Reference

## ⚙️ Core Modules

### `app.workflow.engine.WorkflowEngine`
Central orchestrator for job searching, ATS scoring, document generation, form filling, and human review staging.

```python
class WorkflowEngine:
    async def run_workflow(
        self,
        job_url: str,
        company_name: str,
        job_title: str,
        master_resume_path: Path,
        portal_name: str = "linkedin",
        location: str = "Remote",
    ) -> WorkflowResult: ...
```

---

### `app.services.resume_intelligence_service.ResumeIntelligenceService`
Service encapsulating parsing, ATS match scoring, Ollama AI resume tailoring, DOCX/PDF rendering, and SQLite persistence.

```python
class ResumeIntelligenceService:
    async def execute_pipeline(
        self,
        master_resume_path: Path,
        job_description_input: str | Path,
        company_name: str,
        job_title: str,
        db_session: AsyncSession | None = None,
    ) -> ResumeIntelligenceResult: ...
```

---

### `app.plugins.registry.PluginRegistry`
Central registry for portal adapter plugins.

```python
class PluginRegistry:
    @classmethod
    def register(cls, plugin_cls: type[BasePlugin]) -> None: ...
    @classmethod
    def get(cls, portal_name: str) -> BasePlugin: ...
```
