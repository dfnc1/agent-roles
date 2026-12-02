# W3C DTCG 2025.10 Brand Kit Token Schema

All visual assets across the Creative Suite inherit one validated W3C Design Tokens Community Group (DTCG 2025.10) JSON file (`assets/visuals/brand-kit.tokens.json`) paired with a concise `assets/visuals/DESIGN.md` rationale.

## Required Token Structure

```json
{
  "$description": "Project brand kit (W3C DTCG 2025.10)",
  "brand": {
    "name": { "$type": "string", "$value": "Acme DevTools" },
    "personality": { "$type": "string", "$value": "Crisp technical editorial — calm dark slate with high-signal sky accent" }
  },
  "color": {
    "background": { "$type": "color", "$value": "#0F172A" },
    "surface": { "$type": "color", "$value": "#1E293B" },
    "text": { "$type": "color", "$value": "#F8FAFC" },
    "muted": { "$type": "color", "$value": "#CBD5E1" },
    "accent": { "$type": "color", "$value": "#38BDF8" },
    "on_accent": { "$type": "color", "$value": "#0F172A" }
  },
  "typography": {
    "display": { "$type": "fontFamily", "$value": "Liberation Sans" },
    "body": { "$type": "fontFamily", "$value": "Liberation Sans" },
    "mono": { "$type": "fontFamily", "$value": "Liberation Mono" }
  },
  "radius": {
    "card": { "$type": "dimension", "$value": "24px" },
    "badge": { "$type": "dimension", "$value": "999px" }
  }
}
```

## Multi-Target Export (`visual_qa_tool.py export-tokens`)

One command compiles `brand-kit.tokens.json` into:
- `tokens.css` — CSS custom properties for HyperFrames, Satori, and Playwright thumbnails.
- `tokens.typ` — Typst color/font variables for transparent vector plates.
- `tokens.d2` — D2 `theme-overrides` snippet for brand-consistent diagrams.
- `tokens.ass.json` — Exact ASS `&HAABBGGRR` BGR hex codes for `creative-audio-caption`.
