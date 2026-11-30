# Reconciliation ledger template

The checker reads four paths in order: design Markdown, two JSON reviews, and a JSON ledger. Paths are explicit inputs. JSON is UTF-8 with unique keys. An ID uses uppercase letters, digits and hyphens and starts with a letter. SHA-256 digests are lowercase hex.

A frozen review has `review_id`, `production` (one non-empty text string giving method, inputs and limitations), `baseline` (object with exactly `id` and `sha256`), and `findings` (array). Each finding has `id`, `requirement`, `boundary`, `consequence`, `claim`, and `evidence` (source text or explicit absence). Use distinct review IDs and globally unique finding IDs. A review with no findings may have an empty findings array.

A ledger has these fields:

| Field | Content |
| --- | --- |
| `baseline` | Same id and digest as the frozen design. |
| `reviews` | Object keyed by review ID with the SHA-256 of each exact review file as its value. |
| `items` | Array of unified items. Each has `id`, `requirement`, `boundary`, `consequence`, `disposition`, `state` and `evidence`. |
| `mappings` | Array of source dispositions. Each has `source_id` and either `item_id` or `rejection`. |

Use `open` or `resolved` for `state`. For an open item, add `owner` and `next_action`. Each `evidence` array contains at least one object with `class`, `reference` and `scope`. See the finding template for class values. For an open gap, cite where it was identified and state what is missing. A rejection has `reason` and its own `evidence` array. It may include `related_item` inside the rejection to connect opposing positions without mapping the rejected source twice.

Example source dispositions:

```json
[
  {"source_id": "A-01", "item_id": "U-01"},
  {"source_id": "B-02", "rejection": {
    "reason": "The rule explicitly excludes the stated action.",
    "related_item": "U-01",
    "evidence": [{
      "class": "static_source_or_design",
      "reference": "DESIGN.md § Policy",
      "scope": "Defines intended permission; says nothing about execution."
    }]
  }}
]
```

For the mapping table, list one row per source ID. Show the target or rejection, the reason, and which reviewer raised it. Label matches, single-reviewer items, disagreements and open questions. Check the reading and citations by inspection; the validator cannot infer semantic equivalence or certify the evidence.
