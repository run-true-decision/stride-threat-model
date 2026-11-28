# Loomleaf frozen review mapping: Mode 2

The baseline is LOOM-D1. The [machine-readable ledger](LEDGER.json) pins the exact design and review bytes. The drafts are hand-written simulations by one author, created as separate passes before reconciliation. They are not independent human reviews.

| Frozen input | SHA-256 |
| --- | --- |
| [DESIGN.md](DESIGN.md) | `481c94e78b521e62ae4060f3839001cc1770c3347a411cd8d4135c2b31a8811e` |
| [REVIEW-A.json](REVIEW-A.json) | `323fa287ab53229c953318bcc1dfc7a16cd70e62e6b6a86afb22aba969b3ac5a` |
| [REVIEW-B.json](REVIEW-B.json) | `1ddd846c3fc06a631fae1a34af2bb55c5b16852c29d069b15d94e3efa81a2a9e` |

| Source | Disposition | Reason and evidence |
| --- | --- | --- |
| A-01 | U-01, open | Duplicate of B-01: REQ-WRITE at B2, unauthorized caption change if the write omits an ownership predicate. |
| A-02 | Rejected; disagreement recorded at U-02 | REQ-WRITE reserves the action to the owner. The scope also excludes privileged support. The asserted exception has no support in this baseline. |
| A-03 | U-03, open | A only: the audit retention question stays open because REQ-AUDIT gives no period. |
| B-01 | U-01, open | Duplicate of A-01; use one check of the actual tenant-and-owner write condition. |
| B-02 | U-02, resolved for design intent | B reads the same policy as owner-only. The two cited clauses settle the interpretation. No assertion about implementation follows. |
| B-03 | U-04, open | B only: REQ-OUT requires a generic result but does not settle whether observable metadata matches. |

Evidence class for each row: **static source or design**. Only the design was inspected. U-01 is with the Storage owner for a write-path check. U-03 is with the Audit owner for a retention decision. U-04 is with the Response owner for a metadata contract. These are fictional roles, not actual assignments.
