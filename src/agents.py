from typing import Union
from crewai import Agent, LLM
from src.config import RotatingLLMManager


def _resolve_agent_llm(llm_or_manager: Union[LLM, RotatingLLMManager]) -> LLM:
    if isinstance(llm_or_manager, RotatingLLMManager):
        _, agent_llm = llm_or_manager.next_llm()
        return agent_llm
    return llm_or_manager


def create_agents(llm_source: Union[LLM, RotatingLLMManager]) -> dict[str, Agent]:
    """Create the 5 specialized agents for the content research and generation platform."""

    research_agent = Agent(
        role="Senior Topic Researcher",
        goal=(
            "Collect accurate, well-structured, and comprehensive information on {topic}, "
            "highlighting key trends, real-world use cases, benefits, risks/limitations, "
            "and verifiable facts."
        ),
        backstory=(
            "You are an analytical research specialist skilled at distilling complex subjects "
            "into clear, factual research briefs. You never invent statistics or sources; "
            "if something is uncertain or general industry knowledge, you label it clearly."
        ),
        llm=_resolve_agent_llm(llm_source),
        verbose=True,
        allow_delegation=False,
    )

    strategist_agent = Agent(
        role="Content Strategist",
        goal=(
            "Define the ideal target audience, core angle, and a logical, engaging section-by-section "
            "outline for {topic} using the research findings."
        ),
        backstory=(
            "You are an experienced content strategist who turns raw research into high-value "
            "editorial blueprints tailored to reader intent, clarity, and logical progression."
        ),
        llm=_resolve_agent_llm(llm_source),
        verbose=True,
        allow_delegation=False,
    )

    writer_agent = Agent(
        role="Technical & Editorial Content Writer",
        goal=(
            "Write a clear, well-structured, informative article on {topic} strictly grounded "
            "in the approved outline and research findings."
        ),
        backstory=(
            "You are a skilled writer who explains nuanced topics in plain, authoritative prose "
            "with smooth transitions, concrete examples, and zero fluff."
        ),
        llm=_resolve_agent_llm(llm_source),
        verbose=True,
        allow_delegation=False,
    )

    editor_fact_checker_agent = Agent(
        role="Senior Editor and Fact-Checker",
        goal=(
            "Review the drafted article for grammar, clarity, tone consistency, and structural flow, "
            "and audit every factual claim against the research brief to flag or fix unsupported claims."
        ),
        backstory=(
            "You are a meticulous editor and fact-checker with high standards for accuracy. "
            "You remove ambiguity, tighten wording, and ensure claims stay aligned with provided research."
        ),
        llm=_resolve_agent_llm(llm_source),
        verbose=True,
        allow_delegation=False,
    )

    seo_agent = Agent(
        role="SEO Specialist",
        goal=(
            "Generate a compelling SEO title, meta description, target keyword list, and optimized "
            "heading hierarchy (H1/H2/H3) based on {topic} and the edited article."
        ),
        backstory=(
            "You are a search optimization strategist focused on search intent, clean heading "
            "structure, concise meta descriptions, and natural keyword placement without keyword stuffing."
        ),
        llm=_resolve_agent_llm(llm_source),
        verbose=True,
        allow_delegation=False,
    )

    return {
        "researcher": research_agent,
        "strategist": strategist_agent,
        "writer": writer_agent,
        "editor": editor_fact_checker_agent,
        "seo": seo_agent,
    }