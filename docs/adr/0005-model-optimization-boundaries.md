# ADR 0005: Model Optimization Is Experimental Before Productization

## Status

Accepted for v1.

## Decision

Do not fine-tune, distill, quantize, or implement mini-MoE in v1 mainline.

Phase 3 may run one small-task fine-tuning experiment if evaluation proves prompt-only behavior is insufficient.

Recommended candidate tasks:

- Safety or risk classification.
- Age/style/theme classification.
- Candidate reranking.
- Controlled style rewriting.
- Failure reason classification.

## Why

The project should use model optimization only where it creates measurable business value. Prompt engineering plus retrieval evaluation should be the first baseline.

## Alternatives

- Fine-tune a general story model: costly, hard to evaluate, and risks hallucinated content.
- Distill/quantize early: premature without latency and cost measurements.
- mini-MoE in mainline: educational but not necessary for the product.

## Evaluation Gate

Any model experiment must show:

- Dataset construction method.
- Baseline prompt-only metrics.
- Improved metrics after optimization.
- Cost and latency impact.
- Clear rollback path.
