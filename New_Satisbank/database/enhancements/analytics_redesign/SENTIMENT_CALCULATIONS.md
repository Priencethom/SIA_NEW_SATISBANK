# App review and sentiment calculations

Application ratings validate each observation against its recorded scale; mixed scales in a bank/application group suppress the combined rating. Count all eligible review identities, distinguish valid rating N, and show rating distributions, parseable collection period and approved source links. Where only platform is recorded, display that platform rather than inventing an application name.

Sentiment classification uses only existing explicit Positive, Neutral or Negative results with a documented nonempty method and verified classification marker. Case normalization is the only label transformation. Missing/unsupported/unverified/undocumented labels are Unclassified. A star rating never supplies a sentiment label.

Classified N = Positive N + Neutral N + Negative N.
Percentage(category) = 100 × category N / Classified N.
Unclassified N is reported separately and excluded from that denominator. If Classified N=0, sentiment percentages are N/A and the verified-sentiment empty state is displayed. They are not assumed neutral.

The synthetic review collection retains its existing designed-label method: Designed label; not model prediction. Its 130 existing imported reviews have 61 Positive, 47 Neutral and 22 Negative designed labels. All are explicitly synthetic; they do not establish genuine customer sentiment.

Independent fixture: 8 eligible reviews; classified counts [3,2,1], denominator 6, percentages [50,33.3333333333,16.6666666667]; 2 Unclassified. One positive-labelled fixture has a one-star rating to prove no star-to-sentiment inference. Invalid/missing star values can still belong to otherwise eligible classified reviews.

Review content themes and common concerns are currently unavailable. The page says so rather than synthesizing feedback from ratings. No model was trained or deployed. No reviewer names, handles, email addresses, raw review text or account identifiers are fetched for Analytics. Test-only IDs remain in in-memory fixtures; rendered public output uses aggregates.
