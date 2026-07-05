"""
Real RAG pipeline validator.

Calls answer_using_retrieval and answer_using_ranking_retrieval for every role
against a live Qdrant instance and a real GROQ LLM — no mocks.

Usage (from backend/):
    uv run python scripts/pipeline_validator.py
    uv run python scripts/pipeline_validator.py --question "What are the leave policies?"

Exit code 0 = all probes passed, 1 = one or more failures.
"""

import argparse
import sys
import time
from pathlib import Path

# ── env must be loaded before any app import ──────────────────────────────────
from dotenv import load_dotenv
load_dotenv(Path(__file__).parents[1] / ".env")

from app.mbot.rag.pipeline import answer_using_retrieval, answer_using_ranking_retrieval  # noqa: E402

# ── constants ──────────────────────────────────────────────────────────────────

_ROLES = ["doctor", "nurse", "billing_executive", "technician", "admin"]

_DEFAULT_QUESTIONS = {
    "doctor":            "What is the treatment protocol for hypertension?",
    "nurse":             "What are the steps for post-operative wound care?",
    "billing_executive": "What is the process for submitting an insurance claim?",
    "technician":        "What are the scheduled maintenance procedures for MRI equipment?",
    "admin":             "What is the employee leave and attendance policy?",
    "admin":             "How many pending maintenance requests are there right now?",
}

_GREEN  = "\033[92m"
_RED    = "\033[91m"
_YELLOW = "\033[93m"
_CYAN   = "\033[96m"
_BOLD   = "\033[1m"
_RESET  = "\033[0m"

_NO_INFO_PHRASE = "i don't have that information"

# ── helpers ───────────────────────────────────────────────────────────────────

def _status_line(ok, label):
    icon  = f"{_GREEN}PASS{_RESET}" if ok else f"{_RED}FAIL{_RESET}"
    return f"  [{icon}] {label}"


def _answer_preview(answer, width=120):
    preview = answer.replace("\n", " ").strip()
    return preview[:width] + "…" if len(preview) > width else preview


def _probe(role, question, fn, fn_label):
    start = time.perf_counter()
    try:
        answer = fn(question, role)
        elapsed = time.perf_counter() - start
        no_docs = _NO_INFO_PHRASE in answer.lower()
        return {
            "ok":      True,
            "answer":  answer,
            "elapsed": elapsed,
            "no_docs": no_docs,
        }
    except Exception as exc:
        elapsed = time.perf_counter() - start
        return {
            "ok":      False,
            "error":   str(exc),
            "elapsed": elapsed,
            "no_docs": False,
        }


def _print_probe_result(result, fn_label, question):
    elapsed_str = f"{result['elapsed']:.2f}s"
    if result["ok"]:
        preview = _answer_preview(result["answer"])
        doc_warn = (
            f"  {_YELLOW}⚠  No documents indexed for this role — "
            f"answer is the fallback response.{_RESET}\n"
            if result["no_docs"] else ""
        )
        print(_status_line(True, f"{fn_label:<28} ({elapsed_str})"))
        print(f"     Q: {question}")
        print(f"     A: {preview}")
        if doc_warn:
            print(doc_warn, end="")
    else:
        print(_status_line(False, f"{fn_label:<28} ({elapsed_str})"))
        print(f"     Q: {question}")
        print(f"     {_RED}Error: {result['error']}{_RESET}")


# ── main ──────────────────────────────────────────────────────────────────────

def run(override_question=None):
    print(f"\n{_BOLD}{_CYAN}{'═' * 70}{_RESET}")
    print(f"{_BOLD}{_CYAN}  MediBot RAG Pipeline Validator{_RESET}")
    print(f"{_BOLD}{_CYAN}{'═' * 70}{_RESET}\n")

    probes = [
        ("answer_using_retrieval",        answer_using_retrieval),
        ("answer_using_ranking_retrieval", answer_using_ranking_retrieval),
    ]

    total   = 0
    passed  = 0
    results = []

    for role in _ROLES:
        question = override_question or _DEFAULT_QUESTIONS[role]
        print(f"{_BOLD}Role: {role}{_RESET}")
        role_pass = True

        for fn_label, fn in probes:
            result = _probe(role, question, fn, fn_label)
            _print_probe_result(result, fn_label, question)
            total += 1
            if result["ok"]:
                passed += 1
            else:
                role_pass = False
            results.append((role, fn_label, result))

        print()

    # ── summary ───────────────────────────────────────────────────────────────
    failed = total - passed
    print(f"{_BOLD}{'─' * 70}{_RESET}")
    print(f"{_BOLD}Summary: {passed}/{total} probes passed", end="")
    if failed:
        print(f"  {_RED}({failed} failed){_RESET}")
    else:
        print(f"  {_GREEN}(all passed){_RESET}")

    if failed:
        print(f"\n{_RED}Failed probes:{_RESET}")
        for role, fn_label, r in results:
            if not r["ok"]:
                print(f"  • {role} / {fn_label}: {r['error']}")

    print()
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate the real MediBot RAG pipeline.")
    parser.add_argument(
        "--question", "-q",
        default=None,
        help="Override the default question for every role.",
    )
    args = parser.parse_args()
    sys.exit(run(override_question=args.question))
