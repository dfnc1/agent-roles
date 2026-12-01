---
name: ioc-extraction-and-stix
description: >-
  Extracts, deduplicates, and defangs indicators of compromise (IPv4, domains, URLs,
  file hashes, CVEs) from advisories or logs and packages them into validated OASIS
  STIX 2.1 JSON bundles with official FIRST TLP 2.0 markings using cti_tool.py.
---

# IOC Extraction, Defanging & STIX 2.1 Packaging

Transforms unstructured threat reports or incident notes into clean, deduplicated, defanged indicator inventories and standards-compliant **OASIS STIX 2.1** JSON bundles marked with **FIRST TLP 2.0**.

Read [references/stix-tlp-guide.md](references/stix-tlp-guide.md) for official FIRST TLP 2.0 marking UUIDs, STIX 2.1 indicator pattern syntax, and IOC hygiene rules.

## Procedure

### 1. Extract, Filter & Defang Indicators

Run the bundled extractor to pull candidate indicators without clicking or resolving hostile infrastructure:

```bash
CTI_CLI="$HOME/.gemini/config/plugins/cyber-threat-intel/scripts/cti_tool.py"
[ -f "$CTI_CLI" ] || CTI_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-threat-intel/scripts/cti_tool.py"

python3 -B "$CTI_CLI" extract-iocs <advisory.txt> --json > iocs.json
```

Review extracted indicators and remove false-positive benign infrastructure (e.g., vendor CDNs, documentation IPs `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, RFC 1918 private addresses, or sinkholes) before packaging.

### 2. Package & Validate STIX 2.1 Bundle

```bash
python3 -B "$CTI_CLI" build-stix iocs.json --output bundle.json --tlp amber+strict
python3 -B "$CTI_CLI" validate-stix bundle.json --strict --json
python3 -B "$CTI_CLI" render-brief bundle.json
```

Verify **0 errors** in `validate-stix` (valid `bundle--<uuid>`, `spec_version: "2.1"`, TLP 2.0 `marking-definition` referenced by `object_marking_refs`, valid STIX 2.1 `pattern` syntax, and UTC `valid_from` timestamps).

### 3. Output Hygiene

- Always present defanged indicators (`hxxps://`, `[.]`) in Markdown summaries.
- State indicator expiration / shelf-life (`valid_until` or TTL guidance: short TTL for IPs/domains, longer TTL for hashes/TTPs).
