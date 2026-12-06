## Results: gemini-3.8-flash

| Pair | Strategy | Format valid | Type (model) | Type correct | Claim correct | Explanation (1-5) |
|---|---|---|---|---|---|---|
| jadhav-pair1 | zero_shot | yes | `replication_failure` | yes | yes | 4 |
| jadhav-pair1 | structured_analysis | yes | `replication_failure` | yes | yes | 3 |
| jadhav-pair1 | few_shot | yes | `replication_failure` | yes | yes | 4 |
| jadhav-pair2 | zero_shot | yes | `contradictory_results` | no | partial | 3 |
| jadhav-pair2 | structured_analysis | yes | `outdated_information` | no | partial | 3 |
| jadhav-pair2 | few_shot | yes | `contradictory_results` | no | partial | 3 |
| jadhav-pair3 | zero_shot | yes | `effect_size_disagreement` | no | yes | 4 |
| jadhav-pair3 | structured_analysis | yes | `methodological_disagreement` | yes | yes | 5 |
| jadhav-pair3 | few_shot | yes | `methodological_disagreement` | yes | yes | 5 |

### Summary per strategy

| Strategy | Valid format | Type correct | Claim yes / partial / no | Mean explanation score |
|---|---|---|---|---|
| zero_shot | 3/3 | 1/3 | 2 / 1 / 0 | 3.67 |
| structured_analysis | 3/3 | 2/3 | 2 / 1 / 0 | 3.67 |
| few_shot | 3/3 | 2/3 | 2 / 1 / 0 | 4.00 |

### Gold vs. model conflict types

| Pair | Gold | zero_shot | structured_analysis | few_shot |
|---|---|---|---|---|
| jadhav-pair1 | `replication_failure` | `replication_failure` | `replication_failure` | `replication_failure` |
| jadhav-pair2 | `methodological_disagreement` | `contradictory_results` | `outdated_information` | `contradictory_results` |
| jadhav-pair3 | `methodological_disagreement` | `effect_size_disagreement` | `methodological_disagreement` | `methodological_disagreement` |
