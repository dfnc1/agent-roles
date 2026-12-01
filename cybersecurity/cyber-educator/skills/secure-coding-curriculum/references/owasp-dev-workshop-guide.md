# Defensive Secure-Coding Workshop Blueprint

## 60-Minute Hands-On Developer Session Structure

1. **10 min — Concrete Story & Root Cause**: Show a realistic anonymized incident or audit pattern (e.g., missing `tenant_id` filter causing `CWE-639`) and explain the broken invariant.
2. **15 min — Structural Defense Pattern**: Walk through the idiomatic framework fix (`OWASP Proactive Controls 2024`) and why regex blocklists fail.
3. **25 min — Pair Refactor & Regression Test Lab**: Engineers fix a synthetic 30-line snippet and write one negative + one positive unit test verifying the defense.
4. **10 min — PR-Review Habit Takeaways**: Distill 3 fast checks engineers can apply in every daily code review.
