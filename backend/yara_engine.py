import yara
from pathlib import Path

RULES_PATH = Path(__file__).resolve().parent.parent / "rules" / "rules.yar"


class YaraEngine:
    def __init__(self, rules_path=RULES_PATH):
        self.rules = yara.compile(filepath=str(rules_path))

    def scan_file(self, file_path):
        file_path = Path(file_path)

        try:
            matches = self.rules.match(str(file_path))

            return {
                "file": str(file_path),
                "status": "MATCH" if matches else "NO MATCH",
                "matched_rules": [match.rule for match in matches],
                "error": None
            }

        except (OSError, yara.Error) as error:
            return {
                "file": str(file_path),
                "status": "ERROR",
                "matched_rules": [],
                "error": str(error)
            }
