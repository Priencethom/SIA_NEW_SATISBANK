"""Retain 51 original tests; replace two historical ignore-target cases with stricter rejection contract."""
from snapshot_profile import OUT
p=OUT/"scripts/regression_suite.py";body=p.read_text(encoding="utf-8")
needle='sys.path.insert(0,str(APP/"database/phase7/scripts"))'
new='''# The new approved Profile prompt explicitly requires tampered-owner rejection.
# Historical test definitions are not edited; only these two expectations are replaced in this run.
def reject_owner_edit(self):
    other,_=self.create()
    before=self.record(other);own=self.record()
    values=self.form();values.update(user_id=other,id=other,role="admin")
    self.assertEqual(self.post("/profile",values).status_code,400)
    self.assertEqual(self.record(other),before);self.assertEqual(self.record(),own)
    self.assertEqual(self.client.get("/profile?user_id="+str(other)).status_code,400)
def reject_owner_password(self):
    other,_=self.create();before=self.record(other);own=self.record()
    self.assertEqual(self.change(user_id=other).status_code,400)
    self.assertEqual(self.record(other),before);self.assertEqual(self.record(),own)
delattr(module.EnhancementTests,"test_cross_account_isolation")
delattr(module.EnhancementTests,"test_cross_account_password_request_ignores_target_id")
module.EnhancementTests.test_profile_tampered_owner_rejected=reject_owner_edit
module.EnhancementTests.test_password_tampered_owner_rejected=reject_owner_password
'''+needle
assert body.count(needle)==1;p.write_text(body.replace(needle,new),encoding="utf-8")
