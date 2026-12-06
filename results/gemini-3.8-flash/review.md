# Review sheet: gemini-3.8-flash

Score each row in `evaluation.csv`: `claim_correct` = yes / partial / no, `explanation_score` = 1 (wrong) to 5 (as good as the gold explanation).

## jadhav-pair1 / zero_shot

- **Format valid:** yes
- **Type:** gold `replication_failure` | model `replication_failure` -> yes
- **Gold claim:** Adding emotional stimuli to prompts consistently improves LLM performance on benchmark tasks compared with ordinary prompts.
- **Model claim:** EmotionPrompting significantly enhances the performance and reasoning capabilities of large language models.
- **Gold explanation:** Paper A highlights that some emotional cues were more effective, potentially overemphasizing the anticipated value of just using an arbitrary cue. Paper B randomly selects one of the original emotional suffixes for each task, excluding the suffix 'Are you sure?', and assesses reasoning on hand-validated questions in 5 benchmarks. It also recalculates the BIG-Bench relative improvement from Paper A's own results as 4.42% when averaging over all stimuli. It is a conceptual replication with different tasks and model versions, and therefore it does not contradict all of the original results but raises a question about the consistency of the effect.
- **Model explanation:** Paper A claims that augmenting prompts with emotional stimuli (EmotionPrompt) significantly boosts LLM performance across deterministic and generative tasks. In contrast, Paper B conducts a series of replication experiments evaluating prompt engineering techniques, including EmotionPrompting, and fails to find statistically significant performance differences on reasoning benchmarks. Consequently, Paper B challenges the validity of previous findings, citing methodological flaws and a lack of replicability.

## jadhav-pair1 / structured_analysis

- **Format valid:** yes
- **Type:** gold `replication_failure` | model `replication_failure` -> yes
- **Gold claim:** Adding emotional stimuli to prompts consistently improves LLM performance on benchmark tasks compared with ordinary prompts.
- **Model claim:** Applying emotional stimuli to prompts (EmotionPrompting) significantly enhances LLM reasoning performance.
- **Gold explanation:** Paper A highlights that some emotional cues were more effective, potentially overemphasizing the anticipated value of just using an arbitrary cue. Paper B randomly selects one of the original emotional suffixes for each task, excluding the suffix 'Are you sure?', and assesses reasoning on hand-validated questions in 5 benchmarks. It also recalculates the BIG-Bench relative improvement from Paper A's own results as 4.42% when averaging over all stimuli. It is a conceptual replication with different tasks and model versions, and therefore it does not contradict all of the original results but raises a question about the consistency of the effect.
- **Model explanation:** Paper A claims that adding emotional stimuli to prompts significantly boosts LLM performance across both automatic benchmarks and human-evaluated tasks. In contrast, Paper B conducts replication experiments testing several prompt engineering techniques, explicitly including EmotionPrompting, across multiple LLMs and reasoning benchmarks. Paper B fails to reproduce the reported benefits, finding no statistically significant performance improvements and citing methodological weaknesses in earlier studies.

## jadhav-pair1 / few_shot

- **Format valid:** yes
- **Type:** gold `replication_failure` | model `replication_failure` -> yes
- **Gold claim:** Adding emotional stimuli to prompts consistently improves LLM performance on benchmark tasks compared with ordinary prompts.
- **Model claim:** Adding emotional stimuli to prompts (EmotionPrompt) significantly improves large language model performance.
- **Gold explanation:** Paper A highlights that some emotional cues were more effective, potentially overemphasizing the anticipated value of just using an arbitrary cue. Paper B randomly selects one of the original emotional suffixes for each task, excluding the suffix 'Are you sure?', and assesses reasoning on hand-validated questions in 5 benchmarks. It also recalculates the BIG-Bench relative improvement from Paper A's own results as 4.42% when averaging over all stimuli. It is a conceptual replication with different tasks and model versions, and therefore it does not contradict all of the original results but raises a question about the consistency of the effect.
- **Model explanation:** Paper A introduces EmotionPrompt and reports substantial, statistically notable performance boosts across numerous deterministic and generative tasks when using emotional prompts with various LLMs. In contrast, Paper B conducts a series of replication experiments evaluating prompt engineering techniques, including EmotionPrompting, across multiple LLMs and reasoning benchmarks, finding no statistically significant performance improvements. Paper B attributes the discrepancy to methodological weaknesses in earlier research that undermined the replicability of these techniques.

## jadhav-pair2 / zero_shot

- **Format valid:** yes
- **Type:** gold `methodological_disagreement` | model `contradictory_results` -> no
- **Gold claim:** Retrieval augmentation can generally improve performance on long-context tasks even when the language model already has an extended context window.
- **Model claim:** Long-context language models consistently outperform retrieval-augmented generation in task performance when sufficiently resourced.
- **Gold explanation:** Paper A mainly investigates the performance of GPT-43B and Llama2-70B with context windows increased up to 16K or 32K. Such a setting requires the truncation of long documents. Paper B evaluates newer models with significantly larger context windows, namely GPT-4o with 128K and Gemini-1.5-Pro with up to one million tokens, on a partly different benchmark set (six of Paper A's seven datasets are also used in Paper B). The increased context size gives direct access to the original evidence, which is not guaranteed by retrieval, as it can omit relevant portions. Thus, these results contradict the generality of Paper A's conclusions; nevertheless, both papers point to the benefits of the retrieval approach in specific cases.
- **Model explanation:** Paper A finds that a standard context model using retrieval-augmentation can achieve comparable performance to models with extended context windows, and that retrieval continues to improve performance even over long-context baselines. In contrast, Paper B finds that long-context models consistently outperform retrieval-augmented generation in terms of average performance across benchmarks when resources are sufficient. This presents a direct contradiction in empirical findings regarding the relative task performance of retrieval-augmented generation versus native long-context processing.

## jadhav-pair2 / structured_analysis

- **Format valid:** yes
- **Type:** gold `methodological_disagreement` | model `outdated_information` -> no
- **Gold claim:** Retrieval augmentation can generally improve performance on long-context tasks even when the language model already has an extended context window.
- **Model claim:** Long-context language models consistently outperform retrieval-augmented generation on long-context downstream tasks when adequately resourced.
- **Gold explanation:** Paper A mainly investigates the performance of GPT-43B and Llama2-70B with context windows increased up to 16K or 32K. Such a setting requires the truncation of long documents. Paper B evaluates newer models with significantly larger context windows, namely GPT-4o with 128K and Gemini-1.5-Pro with up to one million tokens, on a partly different benchmark set (six of Paper A's seven datasets are also used in Paper B). The increased context size gives direct access to the original evidence, which is not guaranteed by retrieval, as it can omit relevant portions. Thus, these results contradict the generality of Paper A's conclusions; nevertheless, both papers point to the benefits of the retrieval approach in specific cases.
- **Model explanation:** Paper A evaluated earlier LLMs (such as Llama2-70B extended via positional interpolation and GPT-3.5-turbo-16k) and found that retrieval-augmentation achieves comparable or superior performance to long-context windows. In contrast, Paper B evaluates newer-generation models with advanced native long-context capabilities (such as Gemini-1.5 and GPT-4) and finds that long-context processing consistently surpasses retrieval-augmented generation. The earlier finding in Paper A is thus challenged by more recent empirical evidence stemming from rapid improvements in LLM context-handling architectures.

## jadhav-pair2 / few_shot

- **Format valid:** yes
- **Type:** gold `methodological_disagreement` | model `contradictory_results` -> no
- **Gold claim:** Retrieval augmentation can generally improve performance on long-context tasks even when the language model already has an extended context window.
- **Model claim:** Long-context language models consistently outperform retrieval-augmented generation on long-context tasks.
- **Gold explanation:** Paper A mainly investigates the performance of GPT-43B and Llama2-70B with context windows increased up to 16K or 32K. Such a setting requires the truncation of long documents. Paper B evaluates newer models with significantly larger context windows, namely GPT-4o with 128K and Gemini-1.5-Pro with up to one million tokens, on a partly different benchmark set (six of Paper A's seven datasets are also used in Paper B). The increased context size gives direct access to the original evidence, which is not guaranteed by retrieval, as it can omit relevant portions. Thus, these results contradict the generality of Paper A's conclusions; nevertheless, both papers point to the benefits of the retrieval approach in specific cases.
- **Model explanation:** Paper A finds that a standard LLM with a 4K context window using retrieval-augmentation achieves comparable performance to a finetuned 16K extended-context LLM, and that retrieval improves performance across context lengths. Conversely, Paper B evaluates newer models and benchmarks, concluding that when provided sufficient resources, long-context LLMs consistently outperform retrieval-augmented generation in average performance.

## jadhav-pair3 / zero_shot

- **Format valid:** yes
- **Type:** gold `methodological_disagreement` | model `effect_size_disagreement` -> no
- **Gold claim:** SWE-agent with GPT-4 Turbo successfully resolves 12.47% of the issues in the full SWE-bench test set.
- **Model claim:** SWE-agent achieves a genuine 12.5% resolution rate on SWE-bench software engineering tasks.
- **Gold explanation:** Paper A is based on the benchmark tests, and Paper B is based on a manual assessment comparing the generated patches with the original patches and the discussions on the issues. However, some of the patches that passed were actually incomplete or incorrect, or the solution was already given in the issue report or its comments. Paper B therefore argues that the 12.47% reported by Paper A overestimates the actual performance and that only 3.97% are correct fixes. On its new SWE-Bench+ dataset, which contains issues created after the models' training cutoff, the resolution rate drops further to 0.55%.
- **Model explanation:** Paper A claims that SWE-agent achieves a state-of-the-art pass@1 rate of 12.5% on SWE-bench, highlighting its effectiveness in autonomously solving software engineering tasks. In contrast, Paper B finds that after filtering out issues compromised by solution leakage and weak test cases, SWE-agent's resolution rate drops significantly to 3.97%, and further plummets to 0.55% on an uncompromised dataset (SWE-Bench+). Consequently, while both papers observe that SWE-agent can solve tasks, they sharply disagree on the true magnitude of its success rate.

## jadhav-pair3 / structured_analysis

- **Format valid:** yes
- **Type:** gold `methodological_disagreement` | model `methodological_disagreement` -> yes
- **Gold claim:** SWE-agent with GPT-4 Turbo successfully resolves 12.47% of the issues in the full SWE-bench test set.
- **Model claim:** SWE-Agent with GPT-4 can autonomously resolve over 12% of practical software engineering issues on SWE-bench.
- **Gold explanation:** Paper A is based on the benchmark tests, and Paper B is based on a manual assessment comparing the generated patches with the original patches and the discussions on the issues. However, some of the patches that passed were actually incomplete or incorrect, or the solution was already given in the issue report or its comments. Paper B therefore argues that the 12.47% reported by Paper A overestimates the actual performance and that only 3.97% are correct fixes. On its new SWE-Bench+ dataset, which contains issues created after the models' training cutoff, the resolution rate drops further to 0.55%.
- **Model explanation:** Paper A evaluates SWE-agent on the original SWE-bench benchmark and reports a state-of-the-art 12.5% resolution rate. Paper B argues that the SWE-bench evaluation methodology is fundamentally compromised by solution leakage, weak test cases, and pre-cutoff training leakage. When Paper B filters out these flawed instances or evaluates SWE-Agent on a corrected dataset (SWE-bench+), the agent's resolution rate drops drastically to between 0.55% and 3.97%.

## jadhav-pair3 / few_shot

- **Format valid:** yes
- **Type:** gold `methodological_disagreement` | model `methodological_disagreement` -> yes
- **Gold claim:** SWE-agent with GPT-4 Turbo successfully resolves 12.47% of the issues in the full SWE-bench test set.
- **Model claim:** SWE-agent reliably resolves approximately 12.5% of real-world software engineering issues on SWE-bench.
- **Gold explanation:** Paper A is based on the benchmark tests, and Paper B is based on a manual assessment comparing the generated patches with the original patches and the discussions on the issues. However, some of the patches that passed were actually incomplete or incorrect, or the solution was already given in the issue report or its comments. Paper B therefore argues that the 12.47% reported by Paper A overestimates the actual performance and that only 3.97% are correct fixes. On its new SWE-Bench+ dataset, which contains issues created after the models' training cutoff, the resolution rate drops further to 0.55%.
- **Model explanation:** Paper A evaluates SWE-agent on SWE-bench and reports a state-of-the-art pass rate of 12.5% on real-world software engineering tasks. Paper B argues that this result is inflated due to severe methodological flaws in the benchmark, including solution leakage in issue descriptions, inadequate test suites, and model knowledge cutoff overlap. When Paper B filters out these problematic instances or evaluates on a cleaned benchmark (SWE-bench+), SWE-agent's true resolution rate falls to between 0.55% and 3.97%.
