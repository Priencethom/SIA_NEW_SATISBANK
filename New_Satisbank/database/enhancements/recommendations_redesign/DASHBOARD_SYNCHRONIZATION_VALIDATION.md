# Dashboard, Profile and Comparison synchronization

Recommendations, Dashboard and personalized Comparison continue using the same Phase 7 recommend() service, configuration, normalized session-owned preference reader and complete eligible evidence retrieval. No cross-account result cache was introduced. Authenticated page responses retain the existing no-store policy.

An intentional questionnaire update saves to the original user_preferences record, redirects to Recommendations and triggers a fresh full engine evaluation. Display filters never update that record. Profile reads the same saved answers. Returning via a normal questionnaire entry retains the old Dashboard destination.

A dedicated isolated test captures actual Dashboard and Comparison engine outputs after changing stored importance weights. Every canonical bank/score/coverage/original-rank tuple matches the direct unchanged engine used by Recommendations, across the full result set. Profile and the existing module routes remain successful.

Dashboard, Profile, Comparison and their templates/CSS/JavaScript/data helpers retain baseline hashes. Only the necessary Recommendations route/presentation and safe questionnaire return/error plumbing changed. No preview, navigation, header or sidebar redesign occurred.
