# Judge vs. human: version A

Source: `results/A.csv`, `results/human.csv`, `runs/log-A.jsonl` (run `3575ad5f`).
Positive = meaning preserved. Compared 17 loops; excluded 3 refused and 0 unlabelled.

| | human: preserved | human: not preserved |
|---|---|---|
| **judge: preserved** | TP = 3 | FP = 0 |
| **judge: not preserved** | FN = 1 | TN = 13 |

| Metric | Value |
|---|---|
| Agreement (TP+TN)/n | 0.94 (16/17) |
| Precision TP/(TP+FP) | 1.00 |
| Recall TP/(TP+FN) | 0.75 |

## Disagreements

### t1 · char 0.2 — FN
- Judge: score 3, preserved = False. Human: preserved = True.
- Human notes: study->review and reliance->effectiveness of reappraisal judged minor; core findings intact
- Judge reason: Core findings are preserved, but 'study' became 'review', 'reliance on reappraisal' became 'effectiveness of reappraisal', and 'baseline anxiety and depressive symptoms' became 'anxiety and basic depressive symptoms', which alter secondary facts (study type, what was measured, and the covariate scope).
- Final English (start): This review examined the relationship between sleep quality and emotional regulation among young adults. Participants completed standard questionnaires measuring sleep disturbances, rumination, and us…

