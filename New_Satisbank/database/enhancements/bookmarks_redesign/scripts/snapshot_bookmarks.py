"""Fresh protected Bookmarks baseline; never overwrite earlier enhancement records."""
import sys
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
sys.path.insert(0,str(APP/"database/enhancements/registration_profile/scripts"))
import snapshot_rp as snapshot
snapshot.PHASE=OUT;snapshot.BASE=OUT/"integrity_baseline.json"
snapshot.BACKUP=APP/".local-backups/bookmarks_redesign/pre_redesign.dpapi"
if __name__=="__main__":
    snapshot.capture();assert snapshot.unpack()["application"]
    print("Bookmarks protected backup checksum/decryption verified; independent baseline captured.")
