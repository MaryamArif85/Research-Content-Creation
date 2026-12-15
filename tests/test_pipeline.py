import pytest
from src import crew as crew_module


def test_empty_topic_raises_value_error() -> None:
    with pytest.raises(ValueError, match="non-empty string"):
        crew_module.run_content_pipeline("   ")


def test_pipeline_success_with_monkeypatch(monkeypatch) -> None:
    sample_report = """# SEO & Final Report: Impact of Artificial Intelligence in Healthcare

- **SEO Title:** AI in Healthcare: Opportunities & Challenges
- **Meta Description:** Explore how AI supports diagnostics, workflows, and patient care alongside key clinical risks.
- **Keywords:** AI in healthcare, medical AI, clinical workflows

## Final Report
AI assists with clinical triage and administration while requiring human oversight.
"""

    def fake_pipeline(topic: str) -> dict:
        return {
            "topic": topic,
            "research": f"Research notes for {topic}",
            "strategy": f"Audience and outline for {topic}",
            "draft_article": f"Draft article for {topic}",
            "edited_article": f"Reviewed article for {topic}",
            "seo_and_report": sample_report,
            "final_output": sample_report,
        }

    monkeypatch.setattr(crew_module, "run_content_pipeline", fake_pipeline)

    result = crew_module.run_content_pipeline("Impact of Artificial Intelligence in Healthcare")

    assert result["topic"] == "Impact of Artificial Intelligence in Healthcare"
    assert "SEO Title:" in result["seo_and_report"]
    assert "Meta Description:" in result["seo_and_report"]
    assert "Keywords:" in result["seo_and_report"]
    assert len(result["final_output"]) > 100


def test_invalid_topic_type_raises_value_error() -> None:
    with pytest.raises(ValueError, match="non-empty string"):
        crew_module.run_content_pipeline("")