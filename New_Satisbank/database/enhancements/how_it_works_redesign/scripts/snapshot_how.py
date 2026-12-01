"""Fresh protected baseline for the informational page; never overwrite earlier reports."""
import sys
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
sys.path.insert(0,str(APP/"database/enhancements/registration_profile/scripts"))
import snapshot_rp as snapshot
snapshot.PHASE=OUT;snapshot.BASE=OUT/"integrity_baseline.json"
snapshot.BACKUP=APP/".local-backups/how_it_works_redesign/pre_redesign.dpapi"
if __name__=="__main__":
    snapshot.capture();assert snapshot.unpack()["application"]
    print("How It Works independent baseline and protected backup checksum/decryption verified.")
