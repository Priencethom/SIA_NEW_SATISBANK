# Operational Verification Report
Date: 2026-11-29. **Preparation complete; zero live releases and zero insert-eligible candidates.**

## Existing schema, views and recommendation policy
raw/operational_schema_and_views.json preserves all operational DDL and public-view definitions, with database definer account redacted. Operational bank/profile/product/service/rate/fee tables enforce scoped VERIFIED evidence, PK/FK and same-bank product ownership. Products depend on operational banks and exact staged product/category references. Financial records depend on their staged rows and appropriate operational parents. Valid-until cannot precede verified-on.

The six public views additionally check current operational bank parents, record and source verification windows and public product parents where applicable. They do not replace verification of financial effective dates, currency, comparability or expiry. The unchanged recommendation engine applies its own financial eligibility rules to public data. Staging CORROBORATED data is not eligible.

Phase 10's candidate helper is a conservative preliminary screen, not a complete SQL deployment writer or user approval artifact. It requires explicit real review approval, current bank proof, scoped source/parent approvals, valid dates, same-bank references, approved category/name reconciliation and complete financial terms. Missing or malformed dates and string “True” substitutes fail closed.

## Counts and interpretation
| Entity | Candidates | Ready for human fact review | Insert eligible now | Eligible complete graph after approval of existing complete packages |
| --- | --- | --- | --- | --- |
| BANK | 49 | 0 | 0 | 0 |
| PROFILE | 49 | 0 | 0 | 0 |
| PRODUCT | 605 | 54 | 0 | 0 |
| SERVICE | 1615 | 0 | 0 | 0 |
| RATE | 455 | 5 | 0 | 0 |
| FEE | 558 | 0 | 0 | 0 |

Fifty-four product packages span 18 banks; five rate packages refer to one Tonik product. These counts do not imply 54 verified operational products or five banks. All actual reviewer/approval/verification/validity fields remain NULL. All 3,331 release and personalized-recommendation flags remain false.

No complete approved bank graph exists. Even approval of current human-review packages alone cannot release these leaves without the missing current-operation evidence, approved parent products and actual review metadata. No financial normalization may be inferred from a single bank's time-deposit tenor schedule.

## Evidence to obtain and review
1. Confirm canonical identity and actual current operating status with scoped authoritative evidence. Four classification corrections are proposed separately; a directory's identity/type is not itself a fabricated operating-status approval.
2. Resolve canonical/publication names, approve supported categories and preserve the 21 unresolved cases. Review legacy identity-link proposals separately from financial values.
3. Verify named current offering, borrower/customer eligibility and applicant documents. Employer accreditation is not individual borrower documentation. National/digital publication scope is not a Pangasinan branch offer.
4. Review amount, zero/NULL, currency, type, annual/monthly/add-on/EIR/APR, tier/tenor, regular/promotional terms, channel/client/frequency and exact effective/expiry semantics. Do not infer a fee from general text mentioning expenses.
5. Obtain actual human reviewer identity and decision and an approved verification/validity horizon. Those review events must not be relabeled as financial effective dates.
6. Build a reviewed dependency graph with scope-matched VERIFIED source evidence only after explicit approval. Preserve source archives and exact records/hashes in a release manifest.

## Verification dimensions
- 266/314 URLs parseable: extraction coverage, not current-offer verification.
- 1,943/1,956 evidence records have a matching source-file archive; 13 legacy references require recovery or independent re-evidencing.
- 48 rate and 250 fee/balance bounded claims reconfirmed: published support, not operational approval.
- Five rate and zero fee dates have adequate scoped effective-date semantics; 78/25 stored date values remain preserved.
- Fifty-four product and five rate packages are ready for human fact review; current operational financial validity remains zero.
- Source VERIFIED: 0/1,956. Release eligible: 0/3,331.
- Seven held fee claims, duplicate occurrences and 12 supported historical claims stay outside approved current staging.

## Module readiness
| Module | Readiness | Remaining limitation |
| --- | --- | --- |
| Dashboard | 0 new operational records | No current-operation release parent; preserve unavailable-data messages. |
| Comparison | 0 new eligible financial comparisons | No complete approved graph; retain currency/tier/basis/channel distinctions. |
| Analytics | 0 new operational financial aggregates | This audit supplies no customer satisfaction, trust or loyalty measurements. |
| Recommendations | 0 new eligible financial inputs | Stage data stays excluded; five reviewable rates are from one bank, insufficient for comparative normalization. |
| Bank Profile | 54 product fact packages / 18 banks need review; 0 released | Operating parents, actual review metadata, validity horizons and local applicability remain missing. |
| Onboarding Questionnaire | 49 existing banks / 17 categories preserved | No inferred answers, taxonomy, preferences, weights or threshold changes. |

## Validation and rollback boundaries
179 Phase 10 checks include actual MariaDB PK/FK/check rejection, native public views, the real recommendation engine, statement/savepoint rollback and exact restoration after fictional operational graph removal. The 72 existing tests additionally validate protected restore, import idempotence and ownership/dependency-sensitive rollback. All writes use disposable restored databases; live access is read-only.

No executable live release writer is needed for an empty approved graph. No operational INSERTs or bulk CORROBORATED-to-VERIFIED updates are supplied. Future release must have separate exact-row ownership/preimages and dependency checks, a fresh protected checkpoint and explicit approval. Do not reuse Phase 9 staging rollback to undo a different operational release or restore an old full database over legitimate subsequent additions.
