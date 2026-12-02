# Interpreting results

Start with the resolved settings of the Runs being compared. Check application version, dataset partitions, seed, placement and resource budget. Then compare the requested impairment with the observed path, direction and effective settings. Record when evidence is missing or drift occurred during a trial.

| Evidence | Source | What it helps establish |
| --- | --- | --- |
| Deployment inventory, experimental interfaces, observed link settings, timestamps and drift | PORT-FL infrastructure | Whether training used the intended experimental conditions |
| Validation scores, training progress, client selection and accepted updates | FL application, when exposed through its integration | How learning and participation changed |
| Elapsed time to a chosen score | Run timing combined with application measurements | Whether a Variant reached the target within the observation window |

If two Variants reach the same score after 20 rounds but one takes twice as long, the slowdown matters to a time-limited study. If the slow client also misses deadlines, inspect which data contributed before attributing a quality difference to bandwidth. Across protocols, check the work represented by a round and use common evaluation data.

Compare paired repetitions and report their spread, including timeouts and trials that never reached the target. Identify any missing artifact versions or measurements that limit reproduction. Matching configurations can still yield different outcomes because scheduling and training can vary.
