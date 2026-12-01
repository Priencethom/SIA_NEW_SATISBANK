# Modified and new application references

Completed 2026-11-28 (Asia/Taipei).

| Live application path | Change | Purpose |
|---|---|---|
| [account_profile.py](../../../account_profile.py) | modified | Allow a historical NULL address to remain NULL; registration rules and password implementation unchanged |
| [auth.py](../../../auth.py) | modified | Profile-specific retrieval errors; safe profile questionnaire return and target-account rejection |
| [modules.py](../../../modules.py) | modified | Profile title/view/error context and strict field/target validation; existing transactions reused |
| [templates/6-general/profile.html](../../../templates/6-general/profile.html) | modified | White Profile overview/details/preferences/settings and native dialogs |
| [static/css/6-general/profile.css](../../../static/css/6-general/profile.css) | modified | Profile-scoped white Soft UI and responsive layout |
| [templates/auth/survey.html](../../../templates/auth/survey.html) | modified | One conditional Cancel and Return to Profile link only |
| [profile_data.py](../../../profile_data.py) | new | Read-only initials/preference/date presentation and honest error context |
| [static/js/profile.js](../../../static/js/profile.js) | new | Scoped dialogs, visibility, pending requests and server-confirmed account data refresh |

Application code remains in its normal project paths. The [inventory](modified_file_inventory.csv) provides exact before/after SHA-256, byte sizes and reasons. This report directory contains documentation, references and validation artifacts, not a duplicate application or decrypted backup.
