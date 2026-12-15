from typing import Optional
from crewai import Crew, LLM, Process
from src.agents import create_agents
from src.config import RotatingLLMManager, get_llm_manager, run_with_rotation_fallback
from src.tasks import create_tasks


def build_content_crew(
    llm_source: Optional[LLM | RotatingLLMManager] = None,
    max_rpm: int = 12,
) -> Crew:
    """Assemble and return the 5-agent sequential CrewAI workflow."""
    source = llm_source if llm_source is not None else get_llm_manager()
    agents = create_agents(source)
    tasks = create_tasks(agents)

    return Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,
        max_rpm=max_rpm,
        verbose=True,
    )


def run_content_pipeline(topic: str) -> dict:
    """Execute the content pipeline with multi-key and multi-model rotation/fallback."""
    if not topic or not topic.strip():
        raise ValueError("Topic must be a non-empty string.")

    clean_topic = topic.strip()

    def _execute(mgr: RotatingLLMManager, _slot, fallback_llm: LLM):
        # First attempt uses rotated per-agent slots from `mgr`;
        # subsequent fallback attempts use a single `fallback_llm` across all agents.
        source = mgr if _slot is None else fallback_llm
        crew = build_content_crew(llm_source=source)
        crew_output = crew.kickoff(inputs={"topic": clean_topic})

        tasks = crew.tasks
        return {
            "topic": clean_topic,
            "research": tasks[0].output.raw if tasks[0].output else "",
            "strategy": tasks[1].output.raw if tasks[1].output else "",
            "draft_article": tasks[2].output.raw if tasks[2].output else "",
            "edited_article": tasks[3].output.raw if tasks[3].output else "",
            "seo_and_report": tasks[4].output.raw if tasks[4].output else "",
            "final_output": crew_output.raw,
        }

    mgr = get_llm_manager()
    # Start with manager-driven per-agent rotation first, then fallback slots
    try:
        crew = build_content_crew(llm_source=mgr)
        crew_output = crew.kickoff(inputs={"topic": clean_topic})
        tasks = crew.tasks
        return {
            "topic": clean_topic,
            "research": tasks[0].output.raw if tasks[0].output else "",
            "strategy": tasks[1].output.raw if tasks[1].output else "",
            "draft_article": tasks[2].output.raw if tasks[2].output else "",
            "edited_article": tasks[3].output.raw if tasks[3].output else "",
            "seo_and_report": tasks[4].output.raw if tasks[4].output else "",
            "final_output": crew_output.raw,
        }
    except Exception:
        return run_with_rotation_fallback(
            lambda _m, _s, llm: _execute(_m, _s, llm),
            manager=mgr,
        )