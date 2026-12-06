"""Every board adapter skill covers every operation of the board port."""

import json
import re
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins/xp-team"
SKILLS = PLUGIN / "skills"


def operations(skill: Path) -> list[str]:
    """The first column of the skill's operations table."""
    return re.findall(r"^\| ([a-z ]+) \| ", skill.read_text(), re.M)


class BoardAdapterTest(unittest.TestCase):
    def test_every_adapter_covers_the_port(self) -> None:
        port = [op for op in operations(SKILLS / "board-protocol/SKILL.md") if op != "operation"]
        self.assertEqual(len(port), 8, port)
        adapters = sorted(SKILLS.glob("board-*/SKILL.md"))
        adapters = [a for a in adapters if a.parent.name != "board-protocol"]
        self.assertGreaterEqual(len(adapters), 2)
        for adapter in adapters:
            with self.subTest(adapter=adapter.parent.name):
                self.assertEqual([op for op in operations(adapter) if op != "operation"], port)

    def test_custom_adapter_template_covers_the_port(self) -> None:
        port = [op for op in operations(SKILLS / "board-protocol/SKILL.md") if op != "operation"]
        self.assertEqual([op for op in operations(PLUGIN / "templates/board-adapter.md") if op != "operation"], port)

    def test_template_names_an_adapter_that_exists(self) -> None:
        config = json.loads((PLUGIN / "templates/team-config.json").read_text())
        self.assertTrue((SKILLS / f"board-{config['board']['adapter']}/SKILL.md").exists())


if __name__ == "__main__":
    unittest.main()
