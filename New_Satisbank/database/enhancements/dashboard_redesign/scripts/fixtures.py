"""Fictional in-memory research and matching fixtures; never inserted in any database."""
from copy import deepcopy
from datetime import date
from pathlib import Path
import sys
APP=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(APP/"database/phase7/scripts"))
from engine_tests import fixture, proof
from dashboard_data import DIMENSIONS

def populated():
    source=fixture();banks=[];measurements=[]
    for i in range(1,13):
        bank_id=f"SB-{i:03}"
        banks.append(proof("CURRENT_BANK_OPERATION",bank_id,official_name=f"Fictional Review Bank {i}",bank_classification="Fictional test classification"))
        for j,(dimension,label,icon) in enumerate(DIMENSIONS):
            measurements.append(proof("MEASUREMENT_"+dimension.upper(),bank_id,dimension=dimension,
                value=(4.8 if i<=2 else max(1,4.8-i*.13)) - j*.1,scale_min=1,scale_max=5,
                comparable=True,instrument="Fictional shared research instrument",population="Fictional review cohort",
                period="Fictional 2026 sample",sample_count=20+i))
    source.update(banks=banks,satisfaction=measurements,
                  services=[proof("SERVICE_AVAILABILITY",b["bank_id"],service_id="SVC_SAVINGS",availability="Available") for b in banks])
    return source
