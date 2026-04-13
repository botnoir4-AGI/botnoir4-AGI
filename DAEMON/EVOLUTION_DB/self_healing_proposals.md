# Umbra's Self-Healing Proposals

## Proposals Generated on 2026-03-19 19:18:47 UTC

Based on detected persistent system issues, the following self-healing actions are proposed:

### Persistent Issue: HeartbeatStart (Occurrences: 3)

### Persistent Issue: CloudAIFailure (Occurrences: 14)
- **Root Cause:** Repeated Cloud AI API failures. This could be due to rate limits, invalid keys, or service outages.
- **Proposed Action:** Monitor API key status, consider rotating keys more aggressively or increasing fallback reliance on Ollama. If `ollama_available` is False, prioritize diagnosing Ollama connectivity.
  - **Current Config:** `cloud_api_backoff_base_seconds` is 120s. `ollama_available`: True.

### Persistent Issue: HydraKeySwitch (Occurrences: 14)

### Persistent Issue: OllamaLinkFailure (Occurrences: 36)

### Persistent Issue: OllamaTotalFailure (Occurrences: 3)

### Persistent Issue: NoMutationAttempt (Occurrences: 3)

### Persistent Issue: RCAPersistentIssue (Occurrences: 9)

