# Bank Profile actions

View Bank Profile uses the unchanged bankProfile route with the card's canonical bank query parameter. Existing route validation and original 43-entry reconciliation are reused. There is no duplicate profile implementation, identity mapping or invented logo.

Functional tests verify the exact canonical link and a successful existing profile request. All bank profile templates, helpers, CSS, JavaScript and images match their baseline hashes. Recommendation results do not promote a profile/service disclosure that fails that module's existing eligibility rules.

Bookmark state is read from the same account-owned sb_saved_banks source on both pages. The relevant original cross-account/profile regressions pass.
