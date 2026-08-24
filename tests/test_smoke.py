"""Minimal CrewAI environment smoke test. Does not run the full analysis crew."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import patch

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

load_dotenv(ROOT / ".env")


def test_python_and_crewai_import() -> None:
    import crewai

    assert sys.version_info >= (3, 10)
    assert sys.version_info < (3, 14)
    assert crewai.__version__


def test_env_file_exists_and_is_ignored() -> None:
    env_path = ROOT / ".env"
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert env_path.exists()
    assert ".env" in gitignore.splitlines()
    contents = env_path.read_text(encoding="utf-8")
    assert "sk-" not in contents


def test_minimal_crew_construction() -> None:
    import crewai.memory.storage.kickoff_task_outputs_storage as kickoff_storage
    from crewai import LLM, Agent, Crew, Process, Task

    # Keep kickoff SQLite storage inside the repo (.crewai/ is gitignored).
    local_storage = ROOT / ".crewai"
    local_storage.mkdir(parents=True, exist_ok=True)

    llm = LLM(
        model=os.getenv("MODEL_NAME", "gpt-4o-mini"),
        api_key=os.getenv("OPENAI_API_KEY") or "sk-phase0-placeholder",
    )
    agent = Agent(
        role="Smoke Tester",
        goal="Verify that CrewAI objects can be constructed",
        backstory="Used only to validate the Phase 0 environment.",
        llm=llm,
        verbose=False,
    )
    task = Task(
        description="Reply with the word PASS.",
        expected_output="The word PASS.",
        agent=agent,
    )

    with patch.object(kickoff_storage, "db_storage_path", return_value=str(local_storage)):
        crew = Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=False,
        )

    assert agent.role == "Smoke Tester"
    assert crew.tasks[0] is task


if __name__ == "__main__":
    test_python_and_crewai_import()
    test_env_file_exists_and_is_ignored()
    test_minimal_crew_construction()
    print("Phase 0 smoke test passed.")
