import argparse
from pathlib import Path
from src.crew import run_content_pipeline


def save_report(report_markdown: str, output_path: str = "output/final_report.md") -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report_markdown, encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the 5-agent CrewAI Content Research & Generation Platform."
    )
    parser.add_argument(
        "--topic",
        type=str,
        default="Impact of Artificial Intelligence in Healthcare",
        help="Topic to research and write about.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/final_report.md",
        help="File path to save the final Markdown report.",
    )
    args = parser.parse_args()

    results = run_content_pipeline(args.topic)
    saved_path = save_report(results["final_output"], args.output)
    print(f"\nReport saved to: {saved_path}")


if __name__ == "__main__":
    main()