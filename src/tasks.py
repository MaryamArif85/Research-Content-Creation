from crewai import Agent, Task


def create_tasks(agents: dict[str, Agent]) -> list[Task]:
    """Create the sequential tasks for all 5 agents."""

    research_task = Task(
        description=(
            "Research the topic '{topic}'. Produce a structured Research Brief containing:\n"
            "1. Core Overview & Definitions\n"
            "2. Key Trends & Applications (at least 4 concrete points)\n"
            "3. Challenges, Risks, or Limitations (at least 3 points)\n"
            "4. Key Takeaways & Fact Notes (explicitly note assumptions or limits)"
        ),
        expected_output=(
            "A well-organized Markdown Research Brief covering core overview, key trends/applications, "
            "challenges/limitations, and key takeaways."
        ),
        agent=agents["researcher"],
    )

    strategy_task = Task(
        description=(
            "Using the Research Brief on '{topic}', create a Content Strategy & Outline that includes:\n"
            "1. Target Audience (primary readers, background, and what they need)\n"
            "2. Core Angle / Thesis\n"
            "3. Section-by-Section Outline (Introduction, body sections, Conclusion) mapped to research points"
        ),
        expected_output=(
            "A structured Markdown Content Strategy document with Target Audience, Core Angle, "
            "and a numbered Section Outline."
        ),
        agent=agents["strategist"],
        context=[research_task],
    )

    writing_task = Task(
        description=(
            "Write a complete, structured article on '{topic}' following the Content Strategy outline "
            "and grounded in the Research Brief. Use clear Markdown headings, concise paragraphs, "
            "and practical examples. Do not introduce fabricated statistics."
        ),
        expected_output=(
            "A complete Markdown article draft with title, introduction, structured sections, "
            "and conclusion."
        ),
        agent=agents["writer"],
        context=[research_task, strategy_task],
    )

    editing_task = Task(
        description=(
            "Review and fact-check the drafted article on '{topic}' against the Research Brief.\n"
            "Provide:\n"
            "1. 'Fact-Check & Editorial Audit' (list any corrected or flagged claims and grammar/clarity improvements)\n"
            "2. 'Polished Article' (the clean, revised Markdown article)"
        ),
        expected_output=(
            "A Markdown document containing a 'Fact-Check & Editorial Audit' section and a "
            "'Polished Article' section."
        ),
        agent=agents["editor"],
        context=[research_task, writing_task],
    )

    seo_task = Task(
        description=(
            "Based on '{topic}' and the edited/fact-checked output, produce an SEO & Final Report Package "
            "containing:\n"
            "1. SEO Title (under 65 characters)\n"
            "2. Meta Description (140-160 characters)\n"
            "3. Primary & Secondary Keywords (bulleted list)\n"
            "4. Suggested Headings (H1, H2, H3 hierarchy)\n"
            "5. Final Publish-Ready Report combining the SEO metadata, final article, and editorial summary"
        ),
        expected_output=(
            "A complete Markdown report containing SEO Title, Meta Description, Keywords, "
            "Suggested Headings, and the Final Report."
        ),
        agent=agents["seo"],
        context=[strategy_task, editing_task],
    )

    return [
        research_task,
        strategy_task,
        writing_task,
        editing_task,
        seo_task,
    ]