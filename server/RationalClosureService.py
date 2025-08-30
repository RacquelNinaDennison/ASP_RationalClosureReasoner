from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Tuple
from ASPServer.RationalClosureAPI import RationalClosureASPApi
from ASPServer.BaseRankAPI import BaseRankASPApi
from pathlib import Path
import logging
import re
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RationalClosureError(Exception):
    """Custom exception for Rational Closure operations"""
    pass


class RationalClosure(ABC):
    @abstractmethod
    def compute_rational_closure_entailment(self, query: str) -> Tuple[bool, Optional[str], Optional[float]]:
        pass

    @abstractmethod
    def compute_base_rank(self, knowledge_base: List[str]) -> Tuple[List[str], Dict[str, List[str]]]:
        pass


class RationalClosureService(RationalClosure):
    def __init__(self):
        root = Path(__file__).parent
        self.instances_dir = root / "ASPInstances"
        self.instances_dir.mkdir(parents=True, exist_ok=True) 
        self.incrementIndex = 0
        self.queryFileName = self.instances_dir / f"rational_closure_instance_{self.incrementIndex}.lp"
        
        # Validate ASP dependencies
        self._validate_asp_dependencies()

    def _validate_asp_dependencies(self):
        """Validate that required ASP components are available"""
        try:
            # Test if ASP APIs can be instantiated
            test_api = RationalClosureASPApi()
            test_base_api = BaseRankASPApi()
            logger.info("ASP dependencies validated successfully")
        except Exception as e:
            logger.error(f"Failed to validate ASP dependencies: {e}")
            raise RationalClosureError(f"ASP dependencies not available: {e}")

    def _validate_knowledge_base_entry(self, entry: str) -> bool:
        """Validate individual knowledge base entry format"""
        pattern = r'^(defeasible|classical)\([a-zA-Z][a-zA-Z0-9_]*,-?[a-zA-Z][a-zA-Z0-9_]*\)\.$'
        return bool(re.match(pattern, entry.strip()))

    def _validate_query_format(self, query: str) -> bool:
        """Validate query format"""
        pattern = r'^[a-zA-Z][a-zA-Z0-9_]*\([a-zA-Z][a-zA-Z0-9_]*,-?[a-zA-Z][a-zA-Z0-9_]*\)\.$'
        return bool(re.match(pattern, query.strip()))

    def _group_by_rank(self, base_rank: List[str]) -> Dict[str, List[str]]:
        """Group base rank entries by their rank number"""
        grouped = {}
        for entry in base_rank:
            match = re.match(r'^rank\((.+),(\d+)\).?$', entry.strip())
            if match:
                implication, rank = match.groups()
                if rank not in grouped:
                    grouped[rank] = []
                grouped[rank].append(implication)
        return grouped

    def compute_rational_closure_entailment(self, query: str) -> Tuple[bool, Optional[str], Optional[float]]:
        """Compute rational closure entailment with enhanced error handling"""
        try:
            # Validate query format
            if not self._validate_query_format(query):
                raise RationalClosureError(f"Invalid query format: {query}")

            # Write query to file
            with open(self.queryFileName, 'a+') as f:
                f.write(f"{query}\n")

            # Compute entailment
            rationalClosureComputer = RationalClosureASPApi()
            modelResult = rationalClosureComputer.get_rational_closure_models(str(self.queryFileName))
            
            # Parse result
            if modelResult.startswith("entailed(true)"):
                explanation = f"Query '{query}' is entailed by the knowledge base"
                confidence = 1.0
                return True, explanation, confidence
            elif modelResult.startswith("entailed(false)"):
                explanation = f"Query '{query}' is not entailed by the knowledge base"
                confidence = 0.0
                return False, explanation, confidence
            else:
                # Handle unexpected result format
                logger.warning(f"Unexpected model result format: {modelResult}")
                explanation = f"Unexpected result format: {modelResult}"
                confidence = 0.5
                return False, explanation, confidence

        except Exception as e:
            logger.error(f"Error computing rational closure entailment: {e}")
            raise RationalClosureError(f"Failed to compute entailment: {str(e)}")

    def compute_base_rank(self, knowledge_base: List[str]) -> Tuple[List[str], Dict[str, List[str]]]:
        """Compute base rank with enhanced error handling and validation"""
        try:
            # Validate knowledge base entries
            invalid_entries = [entry for entry in knowledge_base if not self._validate_knowledge_base_entry(entry)]
            if invalid_entries:
                raise RationalClosureError(f"Invalid knowledge base entries: {invalid_entries}")

            # Generate filename for this instance
            fileName = self.instances_dir / f"rational_closure_instance_{self.incrementIndex}.lp"
            self.incrementIndex += 1

            # Compute base rank
            baseRankComputer = BaseRankASPApi()
            resultingMinimalModel = baseRankComputer.get_base_rank_models(" ".join(knowledge_base), str(fileName))
            
            # Parse and clean the result
            base_rank_entries = [r.strip() for r in resultingMinimalModel.split(". ") if r.strip()]
            
            # Group by rank
            grouped_ranks = self._group_by_rank(base_rank_entries)
            
            logger.info(f"Successfully computed base rank with {len(base_rank_entries)} entries")
            return base_rank_entries, grouped_ranks

        except Exception as e:
            logger.error(f"Error computing base rank: {e}")
            raise RationalClosureError(f"Failed to compute base rank: {str(e)}")

    def get_service_status(self) -> Dict[str, str]:
        """Get service status information"""
        return {
            "status": "healthy",
            "version": "1.0.0",
            "timestamp": datetime.now().isoformat(),
            "instances_processed": self.incrementIndex
        }