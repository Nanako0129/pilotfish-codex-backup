from __future__ import annotations

import re
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AGENTS_DIR = ROOT / "templates" / "agents"
ROUTING = {
    "Explore": ("gpt-5.6-luna", "low", "read-only"),
    "scout": ("gpt-5.6-luna", "low", "read-only"),
    "plan-verifier": ("gpt-5.6-sol", "medium", "read-only"),
    "security-reviewer": ("gpt-5.6-sol", "high", "read-only"),
    "mech-executor": ("gpt-5.6-luna", "medium", None),
    "executor": ("gpt-5.6-luna", "max", None),
    "verifier": ("gpt-5.6-sol", "high", "workspace-write"),
    "security-executor": ("gpt-5.6-sol", "max", None),
}


def load_toml(path: Path) -> dict:
    with path.open("rb") as handle:
        return tomllib.load(handle)


class TemplateContractTests(unittest.TestCase):
    def test_complete_remora_routing_map(self) -> None:
        files = {path.stem: path for path in AGENTS_DIR.glob("*.toml")}
        self.assertEqual(set(files), set(ROUTING))

        for role, (model, effort, sandbox) in ROUTING.items():
            agent = load_toml(files[role])
            self.assertEqual(agent["name"], role)
            self.assertEqual(agent["model"], model)
            self.assertEqual(agent["model_reasoning_effort"], effort)
            self.assertEqual(agent.get("sandbox_mode"), sandbox)
            self.assertIn("cannot delegate", agent["developer_instructions"])

    def test_review_and_execution_boundaries_stay_separate(self) -> None:
        plan = load_toml(AGENTS_DIR / "plan-verifier.toml")
        outcome = load_toml(AGENTS_DIR / "verifier.toml")
        security_review = load_toml(AGENTS_DIR / "security-reviewer.toml")
        security_execute = load_toml(AGENTS_DIR / "security-executor.toml")

        self.assertIn("READY", plan["developer_instructions"])
        self.assertIn("REVISE", plan["developer_instructions"])
        self.assertNotIn("CONFIRMED", plan["developer_instructions"])
        self.assertNotIn("REFUTED", plan["developer_instructions"])

        self.assertIn("CONFIRMED", outcome["developer_instructions"])
        self.assertIn("REFUTED", outcome["developer_instructions"])
        self.assertNotIn("READY", outcome["developer_instructions"])
        self.assertNotIn("REVISE", outcome["developer_instructions"])

        self.assertEqual(security_review["web_search"], "live")
        self.assertIn("approved implementation", security_review["developer_instructions"])
        self.assertIn("pre-approval evidence", security_execute["developer_instructions"])

    def test_config_keeps_main_effort_user_controlled(self) -> None:
        config = load_toml(ROOT / "templates" / "config.snippet.toml")
        self.assertEqual(config["model"], "gpt-5.6-sol")
        self.assertNotIn("model_reasoning_effort", config)
        self.assertTrue(config["features"]["multi_agent"])
        self.assertEqual(config["agents"]["max_threads"], 4)
        self.assertEqual(config["agents"]["max_depth"], 1)

    def test_policy_version_and_roster(self) -> None:
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        policy = (ROOT / "templates" / "agents-md.orchestration.md").read_text(
            encoding="utf-8"
        )
        self.assertIn(f"<!-- pilotfish-codex v{version} -->", policy)
        self.assertEqual(policy.count("pilotfish-codex:begin"), 1)
        self.assertEqual(policy.count("pilotfish-codex:end"), 1)

        for role, (model, effort, _) in ROUTING.items():
            row = rf"\| `{re.escape(role)}` \| `{re.escape(model)}` \| `{re.escape(effort)}` \|"
            self.assertRegex(policy, row)

        self.assertIn("Discovery", policy)
        self.assertIn("Plan", policy)
        self.assertIn("Approval", policy)
        self.assertIn("Execution", policy)
        self.assertIn("Verification", policy)
        self.assertIn("Never swap `plan-verifier` and `verifier`", policy)

    def test_installer_covers_strict_global_install(self) -> None:
        installer = (ROOT / "install" / "AGENT-INSTALL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Codex CLI 0.144.1 or newer", installer)
        self.assertIn("codex --strict-config doctor --summary", installer)
        self.assertIn("~/.codex/AGENTS.override.md", installer)
        self.assertIn("model_reasoning_effort", installer)
        self.assertIn("Never add, remove, or change it", installer)
        self.assertIn("config.toml.pilotfish-codex-*", installer)
        self.assertIn("Legacy v1.0.x `explore.toml`", installer)

        for role in ROUTING:
            self.assertRegex(installer, rf"`{re.escape(role)}`")

    def test_readme_matches_eight_role_contract(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("The eight roles", readme)
        self.assertIn("main-session effort remains user-controlled", readme)
        self.assertIn("parent-session permission override", readme)

        for role in ROUTING:
            self.assertIn(f"`{role}`", readme)


if __name__ == "__main__":
    unittest.main()
