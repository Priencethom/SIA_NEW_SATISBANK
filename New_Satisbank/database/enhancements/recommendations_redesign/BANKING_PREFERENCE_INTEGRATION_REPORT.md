# Banking preference integration

The page reads only the authenticated session's user ID through module_data.user_preferences / onboarding.get_user_preferences. The normalized reader supplies readable services/priorities, Existing or Prospective client type, multiple canonical current banks, manual Other values, legacy history, three five-point importance ratings and accessibility choices. It does not read another account's preferences from query/form IDs.

Existing clients see their current canonical bank names and existing mapped logos; prospective clients never receive a current-bank label. Current banks receive no score bonus or automatic exclusion. Manual and unresolved choices remain in the original stored document. UI translations replace internal identifiers in unresolved display text with readable labels, without altering the original preference document, criterion keys, score or evidence. No raw JSON, addresses or credentials appear in this summary.

Update Preferences opens the unchanged questionnaire at /survey?edit=1&return_to=recommendations. Supported answers are prepopulated by its existing reader. A fixed allowlist accepts only the Recommendations endpoint as a requested return; external URLs and other destinations return 400. The destination is held in the user's existing signed session across the original review/edit forms. Saving uses the unchanged validation and save_preferences UPSERT, updates the same preference row and returns to Recommendations. Normal questionnaire entry clears a stale return destination and retains the original Dashboard return.

No questionnaire field, question, form structure, validation rule or storage schema was changed. Only auth.py return/error routing was integrated. The questionnaire HTML/CSS/JavaScript and onboarding.py retain exact baseline hashes.

Tests cover existing/prospective clients, multiple current banks, importance-versus-satisfaction labels, Other/legacy rendering, missing/incomplete/guest states, invalid return URLs, prepopulation, updating the same record, no duplicate preference row and fresh results after the update. All modifying tests use isolated restored databases.
