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
        """Run Clingo with a given ASP instance.
        
        The input expected: defeasible(X,Y) and classical(X,Y) facts.
        """
        self.models = [] 
        ctl = clingo.Control()
        ctl.add("base", [], instance)
        ctl.add("base", [], self.base_rank_encoding)
        ctl.ground([("base", [])])

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                self.models.append(
                    ". ".join(str(atom) for atom in model.symbols(shown=True))
                )

    def get_base_rank_models(self, instance: str, filename:str):
        """Return the last model for the given instance."""
        self.run_base_rank(instance)
        last_model = self.models[-1] if self.models else ""
        #last_model = last_model if last_model.endswith(". ") else last_model + "."
        root = Path(__file__).parent
        out_file = root / filename
        out_file.parent.mkdir(parents=True, exist_ok=True)  
        with open(out_file, 'w+') as f:
            f.write(last_model + "\n")
        return last_model

if __name__ == "__main__":
    instance = """
    defeasible(bird,fly).
    classical(penguin,bird).
    classical(penguin,-fly).
    """

    api = BaseRankASPApi()
    result = api.get_base_rank_models(instance, "ASPInstances/rational_closure_instance.lp")

    print("ASP Input Instance:")
    print(instance)
    print("\nResulting Model:")
    print(result)
