# OASIS STIX 2.1 & FIRST TLP 2.0 Reference

## Official FIRST TLP 2.0 STIX 2.1 Marking Definitions

Never use legacy TLP 1.0 `TLP:WHITE`; use `TLP:CLEAR` and `TLP:AMBER+STRICT` per FIRST TLP 2.0:

| TLP 2.0 Label | Official STIX 2.1 Marking Definition ID | Sharing Rule |
|---|---|---|
| `TLP:CLEAR` | `marking-definition--94868c89-83c2-464b-929b-a1a8aa3c8487` | Unlimited disclosure (subject to copyright) |
| `TLP:GREEN` | `marking-definition--bab4a63c-aed9-4cf5-a766-dfca5abac2bb` | Community-wide; NOT public channels |
| `TLP:AMBER` | `marking-definition--55d920b0-5e8b-4f79-9ee9-91f868d9b421` | Organization + clients/customers who need to know |
| `TLP:AMBER+STRICT` | `marking-definition--939a9414-2ddd-4d32-a0cd-375ea402b003` | Organization ONLY (no clients/external sharing) |
| `TLP:RED` | `marking-definition--e828b379-4e03-4974-9ac4-e53a884c97c1` | Named recipients ONLY |

## STIX 2.1 Indicator Patterns

- IPv4: `[ipv4-addr:value = '203.0.113.42']`
- Domain: `[domain-name:value = 'bad.example']`
- URL: `[url:value = 'https://bad.example/stage1']`
- SHA-256: `[file:hashes.'SHA-256' = '<64-hex>']`
- SHA-1: `[file:hashes.'SHA-1' = '<40-hex>']`
- MD5: `[file:hashes.MD5 = '<32-hex>']`

*Note:* Escape `\` as `\\` and `'` as `\'` inside STIX single-quoted string literals. Always defang indicators again before printing them in Markdown/chat prose.
