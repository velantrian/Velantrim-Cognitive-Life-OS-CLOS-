#!/usr/bin/env python3
"""CLOS diagnostic only: repeat Titan finalize on synthetic temporary SQLite.

NOT RUN. Execute only after owner approves the isolated environment.
No Titan changes, no provider calls, no Crystal imports.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    source = repo / "core" / "conversation_consolidation.py"
    if not source.is_file():
        parser.error("expected a clean, pinned Titan copy")
    sys.path.insert(0, str(repo))
    from core import conversation_consolidation as module

    if Path(module.__file__).resolve() != source:
        raise RuntimeError("Titan import did not resolve to the pinned copy")

    with tempfile.TemporaryDirectory(prefix="clos-finalize-risk-") as work:
        db = str(Path(work) / "synthetic.db")
        chat = "clos-synthetic-finalize"
        expected = "synthetic owner request"
        original_topic = "synthetic topic"
        first = module.ConversationConsolidator(db)
        if first.finalize(chat_id=chat, user_goal=expected, main_topic=original_topic) is None:
            raise RuntimeError("initial finalize failed")
        before = module.ConversationConsolidator(db).get_notebook(chat)
        if before is None or before.user_goal != expected or before.main_topic != original_topic:
            raise RuntimeError("initial persistence not established")
        second = module.ConversationConsolidator(db)
        if second.finalize(chat_id=chat, conclusion="synthetic second finalize") is None:
            raise RuntimeError("repeat finalize failed")
        after = module.ConversationConsolidator(db).get_notebook(chat)
        if after is None:
            raise RuntimeError("repeat persistence not established")
        # Positive control: an explicit new goal can be persisted and re-read.
        replacement = "synthetic replacement goal"
        if second.finalize(chat_id=chat, user_goal=replacement) is None:
            raise RuntimeError("explicit replacement failed")
        control = module.ConversationConsolidator(db).get_notebook(chat)
        if control is None or control.user_goal != replacement:
            raise RuntimeError("explicit replacement control failed")
        if after.user_goal == "" and after.main_topic == original_topic:
            observation = "RISK_REPRODUCED_ON_TESTED_PATH"
        elif after.user_goal == expected and after.main_topic == original_topic:
            observation = "RISK_NOT_REPRODUCED_ON_TESTED_PATH"
        else:
            observation = "UNEXPECTED_STATE"
        print(json.dumps({
            "diagnostic": "CLOS-finalize-risk-v1",
            "before": {"user_goal": before.user_goal, "main_topic": before.main_topic},
            "after": {"user_goal": after.user_goal, "main_topic": after.main_topic},
            "explicit_replacement_control": control.user_goal,
            "observation": observation,
            "scope": "synthetic SQLite path only; not production evidence or authorization",
        }, ensure_ascii=False))
        return 2 if observation == "UNEXPECTED_STATE" else 0


if __name__ == "__main__":
    sys.exit(main())
