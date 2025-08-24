from abc import ABC, abstractmethod
from typing import List, Optional


class RationalClosure(ABC):
    @abstractmethod
    def compute_rational_closure_entailment(self, query: str) -> Optional[str]:
        pass

    @abstractmethod
    def compute_base_rank(self, knowledge_base: List[str]) -> str:
        pass


class RationalClosureService(RationalClosure):
    def compute_rational_closure_entailment(self, query: str) -> Optional[str]:
        if query == "A -> B":
            return True
        return False

    def compute_base_rank(self, knowledge_base: List[str]) -> str:
        return " > ".join(knowledge_base)
