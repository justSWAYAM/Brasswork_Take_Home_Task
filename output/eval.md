# Draft evaluation

UTC timestamp: 2026-12-06T09:36:08.088853+00:00
Mode: llm
Model: gemini-3.5-flash-lite
Provider host: generativelanguage.googleapis.com
Samples: 30
Runs: 3

## Tag agreement

| Run | Micro precision | Micro recall | Micro F1 | Exact-set match |
|---|---:|---:|---:|---:|
| 1 | 79.2% | 90.5% | 84.4% | 56.7% |
| 2 | 78.7% | 88.1% | 83.1% | 56.7% |
| 3 | 81.2% | 92.9% | 86.7% | 66.7% |
| Mean | 79.7% | 90.5% | 84.8% | 60.0% |

### Per-tag agreement (mean across runs)

| Tag | Precision | Recall |
|---|---:|---:|
| 3d_printing | 100.0% | 83.3% |
| electronics | 66.1% | 83.3% |
| laser_cutting | n/a | n/a |
| metalwork | 100.0% | 83.3% |
| repair | 67.1% | 96.3% |
| software | 68.5% | 100.0% |
| textiles | 100.0% | 100.0% |
| woodworking | 93.3% | 86.7% |

## Needs-review agreement

| Run | Accuracy | Precision | Recall | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 100.0% | 100.0% | 100.0% | 4 | 0 | 0 | 26 |
| 2 | 100.0% | 100.0% | 100.0% | 4 | 0 | 0 | 26 |
| 3 | 100.0% | 100.0% | 100.0% | 4 | 0 | 0 | 26 |
| Mean | 100.0% | 100.0% | 100.0% | 4.0 | 0.0 | 0.0 | 26.0 |

Only 4 labelled samples are positive for needs_review, so these numbers are noisy.

## Cases that go wrong

| Sample | Text | Expected tags | Got tags | Expected review | Got review | Wrong runs | Drafted by |
|---|---|---|---|---|---|---:|---|
| S03 | I fix friends' broken gadgets. Bring my broken toaster back to life. | repair | electronics, repair | False | False | 3 | llm |
| S06 | I write Python scripts at work. A sensor dashboard for my building's water tank. | software | electronics, software | False | False | 3 | llm, offline-fallback |
| S07 | I knit and want to try a proper sewing machine. A quilt made from old T-shirts. | textiles | repair, textiles | False | False | 2 | llm, offline-fallback |
| S08 | I fix friends' broken gadgets. A monthly repair table for neighbours. | repair | repair | False | False | 1 | llm, offline-fallback |
| S10 | I design parts in CAD and print them at a friend's place. Replacement parts for my bicycle. | 3d_printing | 3d_printing | False | False | 1 | llm, offline-fallback |
| S11 | I studied electronics and miss working with my hands. I've built a few shelves at home with hand too | electronics, woodworking | none | False | False | 3 | llm, offline-fallback |
| S12 | I repair old radios as a hobby. I worked in a fabrication shop years ago. A weather station with a f | electronics, metalwork | electronics, repair | False | False | 3 | llm, offline-fallback |
| S15 | I own a small printer but want to use bigger ones. I do embroidery and want to learn pattern cutting | 3d_printing, textiles | 3d_printing, repair, textiles | False | False | 2 | llm |
| S16 | Total beginner, but I've watched lots of tutorials on printing. I solder small kits and play with Ar | 3d_printing, electronics | 3d_printing, electronics, software | False | False | 3 | llm, offline-fallback |
| S17 | I fix friends' broken gadgets. A monthly repair table for neighbours. | repair | repair | False | False | 1 | llm, offline-fallback |
| S18 | Total beginner, but I've watched lots of tutorials on printing. I've done some MIG welding on a shor | 3d_printing, metalwork | 3d_printing, metalwork | False | False | 2 | llm, offline-fallback |
| S19 | I worked in a fabrication shop years ago. I fix friends' broken gadgets. A small barbecue grill. | metalwork, repair | metalwork, repair | False | False | 1 | llm, offline-fallback |
| S22 | I solder small kits and play with Arduino boards. I fix friends' broken gadgets. A weather station w | electronics, repair | electronics, repair, software | False | False | 2 | llm, offline-fallback |
| S23 | I've built a few shelves at home with hand tools. A proper workbench for my balcony. | woodworking | woodworking | False | False | 1 | llm |
| S24 | I restore old wooden furniture on weekends. A wooden toy chest for my nephew. | woodworking | repair, woodworking | False | False | 3 | llm |
| S25 | I don't want to do woodwork at all, I want to learn to sew properly. A jacket. | textiles | textiles | False | False | 1 | llm, offline-fallback |
| S26 | Software is my day job, so here I only want to weld. A steel side table. | metalwork | metalwork, software | False | False | 3 | llm, offline-fallback |
| S30 | Me encanta reparar radios viejas. Arreglar la radio de mi abuelo. | electronics, repair | electronics, repair | True | True | 1 | llm, offline-fallback |

## Stability across runs

- Identical tag sets in all runs: 53.3%
- Identical needs_review in all runs: 100.0%
- Mean pairwise Jaccard of tag sets: 83.0%

## Latency per draft

- Mean: 5.772s
- Median: 0.938s
- P95: 16.197s
- Minimum: 0.555s
- Maximum: 16.776s
- Total wall time: 519.536s

## Fallbacks

Fallback drafts: 25
- 24: 429 Client Error: Too Many Requests for url: https://generativelanguage.googleapis.com/v1beta/openai/chat/completions
- 1: LLM field questions_for_staff must contain strings

## Limitations

This evaluation uses 30 labelled samples from one annotator. The code review flags overlap with the labelled traps. The few-shot examples were invented to avoid leakage from the labelled sample. A small sample cannot establish fairness or reliable performance.
