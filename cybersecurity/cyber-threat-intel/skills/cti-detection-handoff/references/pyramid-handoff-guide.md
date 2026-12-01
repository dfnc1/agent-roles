# Pyramid of Pain Defensive Handoff Guide

| Pyramid Tier | Example | Durability | Recommended Defensive Action | Target Role |
|---|---|---|---|---|
| **TTPs** | OAuth consent phishing + `iam:CreateAccessKey` (`T1098.001`) | Highest | Behavioral Sigma detection + architectural control | `cyber-incident-responder`, `cyber-architect` |
| **Tools** | Specific open-source C2/recon utility telemetry | High | Behavioral/artifact hunting query | `cyber-incident-responder` |
| **Host / Network Artifacts** | Distinctive mutex, scheduled task pattern, HTTP URI structure | Medium | Endpoint/proxy hunting & correlation | `cyber-incident-responder`, `cyber-forensics` |
| **Domain Names** | `c2-stage[.]example` | Low | Short-TTL DNS/proxy alert (14–30d expiry) | `cyber-incident-responder` |
| **IP Addresses** | `198[.]51[.]100[.]25` | Very low | Retro-hunt + short-TTL alert (7–14d expiry) | `cyber-incident-responder` |
| **Hash Values** | SHA-256 of dropped payload | Trivial | Exact retro-hunt & EDR block | `cyber-incident-responder`, `cyber-forensics` |
