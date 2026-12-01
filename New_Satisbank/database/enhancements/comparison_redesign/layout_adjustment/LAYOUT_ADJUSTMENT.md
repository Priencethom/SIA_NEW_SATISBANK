# Comparison layout adjustment — 27 November 2026

User-requested follow-up to the completed Comparison enhancement.

The selection card now puts Save Comparison at the top right, four dropdowns on the desktop row, and Reset/Compare Banks at the bottom right. Search is retained behind compact accessible search buttons so extra inputs do not change the default layout. Saving remains available after a valid comparison is displayed.

Selected-result sections now appear in this order:
1. Your Bank Comparison, retaining the existing selected bank cards.
2. Service Explorer — selected category.
3. Top Banks for the selected category.
4. Customer Satisfaction Comparison ratings.
5. Customer Satisfaction Comparison chart.
6. Customer Feedback Comparison.
7. Save Comparison.
8. Saved Comparisons.

Routine GET/update/reset completion messages were removed. Actual save/delete feedback and errors remain available. Loading is conveyed by the existing busy state; selection guidance stays inside the selection card.

Only templates/2-comparison/comparison.html, static/css/2-comparison/comparison.css and static/js/comparison.js changed. Before copies are retained in before/. Header, sidebar, backend, recommendation policy, banking data and database schema were not modified.

24 targeted checks passed, zero failed. Checks used a fictional account and the existing approved table in a disposable restored database. Screenshots show initial/selected desktop and mobile states. No live records were created or modified.

The local application was reloaded at http://127.0.0.1:5001/comparison. Original enhancement test reports and inventories remain historical; validation.json documents this later adjustment separately.
