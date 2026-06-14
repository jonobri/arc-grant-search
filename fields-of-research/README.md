# Reference data

ANZSRC 2020 Field of Research (FoR) classification, used by the ARC to code grants.

## Files

### `anzsrc2020_for.csv`
The full ANZSRC 2020 FoR classification — every Division (2-digit), Group (4-digit)
and Field (6-digit). One row per code.

| column | description |
|--------|-------------|
| `level` | `division`, `group`, or `field` |
| `code` | 2-, 4-, or 6-digit FoR code |
| `title` | official title |
| `group_code` | parent 4-digit group (blank for divisions) |
| `division_code` | parent 2-digit division |

Counts: 23 divisions, 213 groups, 1,967 fields.

Source: ABS *1297.0 ANZSRC 2020 — Fields of Research*, Table 3
(`anzsrc2020_for.xlsx`, released 24 Oct 2025).

### `housing_for_codes.csv`
Curated subset of FoR fields relevant to **housing research**. There is no single
"housing" FoR code — housing research is spread across several fields. The closest
dedicated fields are `330403 Housing markets, development and management` and
`440707 Housing policy`.

`relevance` tiers:
- **core** — explicitly about housing
- **adjacent** — property / real-estate / housing-economics markets
- **planning** — urban & regional planning context where housing research concentrates

Each row also carries its parent `group_code` (4-digit) and `division_code`.

## Using these with `search.py`

`search.py` filters on **4-digit** groups (`--four-digit-for`) or **2-digit**
divisions (`--two-digit-for`); it does **not** filter on 6-digit fields directly.
To target a core housing field, filter on its parent group, e.g. `330403` →
`--four-digit-for 3304`, or `440707` → `--four-digit-for 4407`.

```sh
python search.py --four-digit-for 3304 --year-from 2021 --year-to 2025
```

Note: grants awarded before the 2020 classification rolled in (roughly pre-2022)
are coded against **ANZSRC 2008** instead, where Urban and Regional Planning is
`1205`. A combined housing pull should query both 2020 and 2008 group codes.
