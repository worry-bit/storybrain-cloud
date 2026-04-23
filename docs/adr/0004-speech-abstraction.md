# ADR 0004: STT/TTS Provider Abstraction

## Status

Accepted for v1.

## Decision

Define STT and TTS provider interfaces. V1 must include one mock provider and one real TTS provider integration point.

## Why

Speech quality, latency, cost, regional compliance, and language support vary heavily across vendors. The business workflow should not change when the provider changes.

## Request-Style vs Realtime

V1 should use request-style STT/TTS rather than realtime voice streaming.

Reason:

- The core demo is controlled story retrieval and narration.
- Realtime transport is outside project scope.
- Request-style speech is easier to audit, retry, cache, and evaluate.

Realtime can be introduced later as a streaming adapter boundary if a future device channel requires it.

## Alternatives

- Hard-code one cloud speech vendor: fastest but creates lock-in and weakens architecture value.
- Build realtime speech first: impressive but distracts from the cloud-side AI platform goal.
- Local-only TTS: useful for demos but not enough to discuss enterprise provider trade-offs.
