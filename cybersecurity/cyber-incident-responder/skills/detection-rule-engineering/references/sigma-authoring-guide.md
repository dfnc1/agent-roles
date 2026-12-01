# Sigma Detection Rule Authoring Guide

## Required Sigma Rule Structure

```yaml
title: Suspicious Cloud IAM Access Key Creation for Another Principal
id: 6d9b3b4e-8c7a-4f12-9b1f-2a5f6c8d9e01
status: test
description: Detects creation of a static IAM access key targeting a different user principal, a common persistence technique (MITRE ATT&CK T1098.001).
references:
  - https://attack.mitre.org/techniques/T1098/001/
author: Security Response Team
date: 2026-12-01
tags:
  - attack.persistence
  - attack.privilege-escalation
  - attack.t1098.001
logsource:
  product: aws
  service: cloudtrail
detection:
  selection:
    eventSource: iam.amazonaws.com
    eventName: CreateAccessKey
  filter_automation:
    userIdentity.arn|endswith:
      - ':role/terraform-iam-provisioner'
  condition: selection and not filter_automation
falsepositives:
  - Authorized break-glass onboarding or infrastructure-as-code rotations not listed in filter_automation.
level: high
```

## Authoring Rules & Quality Checks

1. **UUID format**: `id` must be a valid 36-char hyphenated UUID.
2. **Defined detection keys**: Every identifier referenced in `condition:` (excluding logical keywords `and`, `or`, `not`, `all`, `of`, `them`, `1`, wildcard `selection*`) must exist under `detection:`.
3. **Valid ATT&CK tags**: Technique tags must match `attack.t\d{4}(\.\d{3})?` (lowercase) alongside at least one valid tactic tag (e.g., `attack.initial-access`, `attack.execution`, `attack.persistence`, `attack.privilege-escalation`, `attack.defense-evasion`, `attack.credential-access`, `attack.discovery`, `attack.lateral-movement`, `attack.collection`, `attack.command-and-control`, `attack.exfiltration`, `attack.impact`).
4. **No brittle IOC-only rules**: Avoid hardcoding volatile IP addresses in permanent Sigma rules; use dynamic threat-intel watchlists (`cyber-threat-intel`) for ephemeral IOCs.
