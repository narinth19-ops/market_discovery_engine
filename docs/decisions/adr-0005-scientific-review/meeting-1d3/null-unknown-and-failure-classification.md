# Null, Unknown, and Failure Classification

## Four-state F3 result

Every predicate evaluation must yield exactly one of:

- `TRUE`: assigned canonical category equals the frozen predicate;
- `FALSE`: assigned canonical category is valid but differs;
- `UNAVAILABLE`: valid observation context exists, but the feature/category
  cannot be computed under the frozen rule;
- `INVALID`: structural contract failure prevents trustworthy classification.

`UNAVAILABLE` and `INVALID` must never silently become `FALSE`.

## Condition classification

| condition | F3 classification | downstream owner |
|---|---|---|
| rolling warm-up / insufficient prior state | UNAVAILABLE | D16–D18, D20 |
| finite source missing for an otherwise valid row | UNAVAILABLE | D16–D18 |
| non-finite transformed value under valid inputs | UNAVAILABLE unless caused by contract violation | D16–D20 |
| missing completed prior day | UNAVAILABLE or INVALID depending source completeness | D18/D19/D25 |
| valid category outside a candidate's predicate value | FALSE | D03a |
| category outside closed feature vocabulary | INVALID | D25 |
| malformed timestamp | INVALID | D25 |
| missing required source/feature column | INVALID | D25 |
| unknown candidate key/value or duplicate key | INVALID | D03a/D25 |
| custody/exposure failure | INVALID at run/input authority level | D32–D35 |

The table freezes classification distinctions, not downstream support,
missing-month, non-evaluable or invalidation consequences.

## Numeric/category minimum

- source numeric fields must use an approved finite binary64 interpretation;
- signed zero is numerically zero unless a later contract establishes material
  distinction;
- historical threshold intervals and right-inclusive equality are explicit;
- labels use a closed, case-sensitive UTF-8 vocabulary;
- aliases occur only at the approved canonical-name boundary;
- no locale, permissive parsing or implicit float/string coercion may alter a
  category.

Final canonical serialization remains outside this meeting.
