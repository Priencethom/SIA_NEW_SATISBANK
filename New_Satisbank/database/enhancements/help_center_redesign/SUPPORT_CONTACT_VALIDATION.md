# Support contact configuration and validation

Current state: no valid SATISBANK_SUPPORT_EMAIL is configured. The live page displays the exact required unavailable message and has no Contact Support button. No existing support form or public address was present to preserve.

The environment value is loaded once at application startup into app.config SUPPORT_EMAIL. To enable email contact, the project owner must set SATISBANK_SUPPORT_EMAIL to their actual authorized project address before restarting the local app. No .env file or invented default was created.

help_center_data.support_contact accepts only a bounded plain address, rejects control characters, header-injection/newline, URL syntax, malformed local/domain forms and invalid lengths. The encoded mailto contains the configured destination and fixed subject only. No account data or body is automatically attached.

[Actual support checks](validation/support_results.json): 19 passed / 0 failed. Tests cover configured address, encoded plus character, fixed subject/no body, missing state/no dead action, malformed/control/injection values, whitespace handling and restoration of runtime config. Test addresses use reserved example.invalid and are never displayed as real project contacts. No email was sent and no mail client was launched. End-to-end delivery cannot be verified until an actual address and user's mail application are available.

The contact is academic system assistance, not official bank customer service. The page warns against sharing passwords, PINs, OTPs, account numbers or private financial details. Production password recovery, live chat, AI chatbot, support tickets and external support services were not added.
