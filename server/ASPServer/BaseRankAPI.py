import clingo
from pathlib import Path

class BaseRankASPApi:
    def __init__(self):
        root = Path(__file__).parent
        asp_file_base_rank = root / "ASPFiles" / "base_rank.lp"
        with open(asp_file_base_rank) as f:
            self.base_rank_encoding = f.read()
        self.models = []

    def run_base_rank(self, instance: str):
        """Run Clingo with a given ASP instance."""
        self.models = []  # reset models
        ctl = clingo.Control()
        ctl.add("base", [], instance)
        ctl.add("base", [], self.base_rank_encoding)
        ctl.ground([("base", [])])

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                self.models.append(
                    ". ".join(str(atom) for atom in model.symbols(shown=True))
                )

    def get_base_rank_models(self, instance: str):
        """Return the last model for the given instance."""
        self.run_base_rank(instance)
        last_model = self.models[-1] if self.models else ""
        return last_model if last_model.endswith(". ") else last_model + "."
