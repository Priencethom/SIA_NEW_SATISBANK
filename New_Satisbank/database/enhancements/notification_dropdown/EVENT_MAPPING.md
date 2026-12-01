| Type | Trigger | Duplicate prevention | Destination | Status |
|---|---|---|---|---|
| Welcome | Successful new registration; queue before the account transaction commits | welcome:v1 unique per user | Dashboard | Implemented/tested; pending live schema. No backfill/login event. |
| Onboarding Completed | First successful saved completion of the existing questionnaire | onboarding_completed:v1 unique per user | Recommendations | Implemented/tested; pending live schema. |
| Banking Preferences Updated | Actual change to normalized saved answers; checkbox order ignored | Server UUID after user-row lock/change comparison | Profile | Implemented/tested; pending live schema. |
| Profile Updated | Actual supported personal-field change after existing validation/row lock | Server UUID; unchanged retries skipped | Profile | Implemented/tested; pending live schema. |
| Password Changed | Successful Account Settings password change after existing checks | Server UUID; failed/same-password requests skipped | Profile | Implemented/tested; pending live schema. |
| New Bank Recommendations | Requires a trustworthy per-user previous eligible-bank baseline/version and actual newly eligible matches | Not implemented without approved persistent tracking | Recommendations | Pending reliable event tracking and genuine eligible evidence; explicitly blocked. |
| Banking Information Updated | Requires an approved operational-release event/version and user-interest relevance | Not implemented from CSV/staging/import edits | Relevant Bank Profile | Pending reliable release events and genuine eligible evidence; explicitly blocked. |

Routine bank/comparison save/remove actions retain existing temporary flash messages and do not create permanent records. Demo password recovery is outside the Account Settings password-change trigger. Notifications carry fixed generic event descriptions, never addresses, emails, passwords, hashes or session data.
