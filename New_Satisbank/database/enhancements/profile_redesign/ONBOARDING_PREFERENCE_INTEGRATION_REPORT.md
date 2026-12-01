# Onboarding preference integration

Completed 2026-11-28 (Asia/Taipei).

Profile reuses module_data.user_preferences / get_user_preferences and the existing canonical catalogs, compatibility normalization, display labels, legacy archive and JSON structure. No second preference store, question set or taxonomy was introduced.

All eight answers are mapped: client type; current banks; services; banking factors; service-quality importance; trust/security importance; digital-banking importance; access. Only selected answers appear. Multiple banks/services, manually entered Other values, Not sure yet, No specific preference and historical selections are retained. Prospective users see Not Currently a Bank Client.

The only questionnaire HTML edit is one conditional Cancel and Return to Profile link. The original questionnaire JS/CSS, all eight questions, conditional controls, exclusive choices and review UI are unchanged. GET/edit/cancel never writes preferences. Explicit valid Save updates the existing unique per-user record, then returns to Profile if the previously validated destination was profile. Existing Dashboard/Recommendations return behavior is preserved.

The return destination whitelist is empty/default, recommendations or profile; external paths, protocol-relative destinations and repeated return values are rejected. Destination mapping always uses known url_for endpoints. Submitted account IDs are rejected, and the session owns all preference changes.

Profile timestamp uses UNIX_TIMESTAMP(updated_at) from the same existing row and formats UTC+08:00. No account registration date or current date is substituted. Importance bars are value/5*100, accessible/read-only, exactly three dimensions; missing means N/A.

[Functional preference/legacy/read-only checks](validation/functional_results.json), [original wizard browser tests](validation/browser_interactions.json), [exact questionnaire preservation](validation/integrity_after.json).
