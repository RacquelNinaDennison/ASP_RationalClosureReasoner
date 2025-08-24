import clingo 
from pathlib import Path

class RationalClosureASPApi:
       def __init__(self):
        root = Path(__file__).parent
        asp_file_rational_closure_encoding = root / "ASPFiles" / "rational_closure.lp"
        asp_file_rational_closure_instances= root / "ASPFiles" / "rational_closure.lp"
        with open(asp_file_rational_closure_encoding) as f:
            self.encoding = f.read()
        with open(asp_file_rational_closure_instances) as f:
            self.instance = f.read()
        self.models = []

        def run_rational_closure(self):
            self.models.clear()
            ctl = clingo.Control()
            # may need to load in the encoding here
            ctl.add("base",[],self.instance)
            ctl.add("base",[],self.encoding)
            ctl.ground([("base", [])])
            with ctl.solve(yield_=True) as handle:
                for model in handle:
                   self. models.append(". ".join(str(atom) for atom in model.symbols(shown=True))) 
                    

        def get_rational_closure_models(self):
            print(self.instance)
            self.run_rationalClosure(self.instance)
            print(self.models)
            last_model = self.models[-1] if self.models else ""  
            return last_model if last_model.endswith(". ") else last_model + "."
           