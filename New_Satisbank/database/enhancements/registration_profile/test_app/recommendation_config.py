"""Versioned engineering parameters pending later empirical evaluation."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class ScoringConfig:
    version: str = "7.1"
    minimum_coverage: float = 70
    minimum_assessable_criteria: int = 2
    minimum_match: float = 0

    def __post_init__(self):
        thresholds=(self.minimum_coverage,self.minimum_match)
        if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=100 for v in thresholds):
            raise ValueError("Thresholds must be finite values from zero to 100")
        if (isinstance(self.minimum_assessable_criteria,bool) or not isinstance(self.minimum_assessable_criteria,int)
                or self.minimum_assessable_criteria<2):
            raise ValueError("At least two whole assessable criteria are required")
        if not isinstance(self.version,str) or not self.version.strip():
            raise ValueError("A scoring configuration version is required")

DEFAULT = ScoringConfig()
DEFAULT_WEIGHT = 1
PRIORITIES = {
    "PREF_01": ("fees","Low service fees"),
    "PREF_02": ("loan_rate","Low loan interest rates"),
    "PREF_03": ("savings_rate","High savings interest rates"),
    "PREF_04": ("balance","Low maintaining balance"),
    "PREF_05": ("processing","Fast transaction processing"),
    "PREF_06": ("service_quality","Good customer service"),
    "PREF_07": ("hours","Convenient banking hours"),
    "PREF_08": ("digital_banking","Reliable mobile banking application"),
    "PREF_09": ("physical_access","Accessible branches and ATMs"),
    "PREF_10": ("trust_security","Strong security and fraud protection"),
}
PERFORMANCE = {"service_quality":"Service quality","trust_security":"Trust and security","digital_banking":"Digital banking quality"}
ACCESS = {"Physical bank branches":"branches","Nearby ATMs":"atms","Mobile banking applications":"mobile","Online banking websites":"web"}

