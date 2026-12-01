---
name: framework-control-mapping
description: >-
  Builds ISO/IEC 27001:2022 Statements of Applicability (SoA) and multi-framework
  control crosswalks across ISO 27001:2022 Annex A, SOC 2 Trust Services Criteria,
  NIST SP 800-53 Rev. 5, and EU NIS2 using compliance_matrix_tool.py.
---

# Framework Control Mapping & ISO/IEC 27001:2022 SoA

Eliminates duplicate compliance work ("implement once, satisfy many") while preserving exact versioned clause accuracy.

Read [references/iso27001-soa-crosswalk.md](references/iso27001-soa-crosswalk.md) for the ISO/IEC 27001:2022 four-theme Annex A structure (`A.5`–`A.8`) and common multi-framework mappings.

## Procedure

### 1. Construct the Statement of Applicability (SoA)

For each control under **ISO/IEC 27001:2022** (93 Annex A controls across `A.5` Organizational, `A.6` People, `A.7` Physical, `A.8` Technological) or another target framework:
1. Determine `applicable` (`true | false`).
2. For every `applicable: false` control, write an explicit `exclusion_justification` (e.g., fully cloud-hosted SaaS with no on-premise physical datacenter; physical controls inherited via cloud provider's ISO 27001/SOC 2 report) and set `status: "not_applicable"`.
3. Cross-map equivalent controls (`mapped_frameworks`) across **SOC 2 TSC**, **NIST SP 800-53 Rev. 5**, **NIST CSF 2.0**, and **EU NIS2 Art. 21** where relevant.

### 2. Validate SoA Integrity Offline

```bash
CM_CLI="$HOME/.gemini/config/plugins/cyber-compliance/scripts/compliance_matrix_tool.py"
[ -f "$CM_CLI" ] || CM_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-compliance/scripts/compliance_matrix_tool.py"

python3 -B "$CM_CLI" init compliance-soa.json --org "<Org Name>" --framework "ISO/IEC 27001:2022"
python3 -B "$CM_CLI" validate compliance-soa.json --as-of YYYY-MM-DD --strict --json
```
