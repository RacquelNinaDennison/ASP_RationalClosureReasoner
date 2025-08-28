from abc import ABC, abstractmethod
from typing import List, Optional
from ASPServer.RationalClosureAPI import RationalClosureASPApi
from ASPServer.BaseRankAPI import BaseRankASPApi
from pathlib import Path
class RationalClosure(ABC):
    @abstractmethod
    def compute_rational_closure_entailment(self, query: str) -> Optional[str]:
        pass

    @abstractmethod
    def compute_base_rank(self, knowledge_base: List[str]) -> str:
        pass


class RationalClosureService(RationalClosure):
    def __init__(self):
      # anchor paths relative to this file
        root = Path(__file__).parent
        self.instances_dir = root / "ASPInstances"
        self.instances_dir.mkdir(parents=True, exist_ok=True)  # make sure it exists
        self.incrementIndex = 0
        self.queryFileName = self.instances_dir / f"rational_closure_instance_{self.incrementIndex}.lp"
       

    def compute_rational_closure_entailment(self, query: str) -> Optional[str]:
            # write query fact into the instance file
            with open(self.queryFileName, 'a+') as f:
                f.write(f"{query}.\n")

            rationalClosureComputer = RationalClosureASPApi()
            modelResult = rationalClosureComputer.get_rational_closure_models(str(self.queryFileName))

            # check result
            if modelResult.startswith("entailed(true)"):
                return True
            return False

    def compute_base_rank(self, knowledge_base: List[str]) -> str:
            baseRankComputer = BaseRankASPApi()
            fileName = self.instances_dir / f"rational_closure_instance_{self.incrementIndex}.lp"
            self.incrementIndex += 1

            resultingMinimalModel = baseRankComputer.get_base_rank_models(" ".join(knowledge_base), str(fileName))
            return resultingMinimalModel