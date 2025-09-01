import clingo
from pathlib import Path

class RationalClosureASPApi:
    def __init__(self):
        root = Path(__file__).parent
        asp_file_rational_closure_encoding = root / "ASPFiles" / "rational_closure.lp"
        with open(asp_file_rational_closure_encoding) as f:
            self.encoding = f.read()        
        self.models = []

    def run_rational_closure(self):
        self.models.clear()
        ctl = clingo.Control()
        ctl.add("base", [], self.instance)
        ctl.add("base", [], self.encoding)
        ctl.ground([("base", [])])
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                self.models.append(
                    ". ".join(str(atom) for atom in model.symbols(shown=True))
                )

    def get_rational_closure_models(self, instanceFile: str):
        root = Path(__file__).parent
        instance_path = root / instanceFile  
        print("Loading instance from:", instance_path)
        if not instance_path.exists():
            raise FileNotFoundError(f"Instance file not found: {instance_path}")

        with open(instance_path) as f:
            self.instance = f.read()

        print("ASP Instance:\n", self.instance)
        self.run_rational_closure()
        print("All Models:", self.models)
        last_model = self.models[-1] if self.models else ""
        return last_model if last_model.endswith(". ") else last_model + "."


if __name__ == "__main__":
    api = RationalClosureASPApi()
    result = api.get_rational_closure_models("ASPInstances/rational_closure_instance.lp")
    
    print("\nFinal Rational Closure Model:")
    print(result)
