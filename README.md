# Australian Research Council Grant Search

A Python script for querying the Australian Research Council's API and returning results in CSV and SQLite formats.

## Installation

The project was built using [uv](https://github.com/astral-sh/uv) to manage dependencies and other project metadata.

## Usage

This project uses the [ARC Grants API](https://dataportal.arc.gov.au/NCGP/Web/Grant/Help) to search for grants. This can be used to understand the ARC's funding priorities over the recent past.

Results are returned in CSV and SQLite formats.

The default output filenames are `results/arc_grants_{timestamp}.csv` and `results/arc_grants_{timestamp}.db` respectively.

### Search parameters

The following parameters can be used to filter the results:

- `--search`: Free text search query
- `--scheme`: Filter by scheme name
- `--admin-org`: Filter by administering organisation name
- `--admin-org-short`: Filter by administering organisation short name
- `--status`: Filter by status (Active, Closed, etc.)
- `--year-from`: Filter by funding commencement year (from)
- `--year-to`: Filter by funding commencement year (to)
- `--funding-from`: Filter by minimum funding amount
- `--funding-to`: Filter by maximum funding amount
- `--fellowships-only`: Filter to show only grants with fellowships
- `--lief-register`: Filter to show only grants on LIEF Register
- `--four-digit-for`: Filter by 4-digit Field of Research code
- `--two-digit-for`: Filter by 2-digit Field of Research code

### Free text search parameters

In the `--search` parameter, you can use a number of logical operators to search for specific terms:

- `"exact phrase"`: Search for exact phrases
- `OR`: Search for results that match any search term
- `-`: Exclude results that match the search term
- `()`: Group search terms

Other operators are also available, and can be found in the [ARC Grants API documentation](https://dataportal.arc.gov.au/NCGP/Web/Grant/Help).

### API parameters

The following parameters can be used to control the API request:

- `--page-size`: Number of results per page (max 1000)
- `--max-pages`: Maximum number of pages to fetch

### Output options

The script exports both CSV and SQLite files to the `results` directory by default.

The following options can be used to specify the output format:

- `--csv`: CSV output filename
- `--sqlite`: SQLite output filename

## Field of Research (FoR) reference data

The `fields-of-research/` directory holds reference data for the ANZSRC 2020 Field
of Research (FoR) classification the ARC uses to code grants, so you don't need to
look codes up externally when building `--four-digit-for` / `--two-digit-for` filters:

- `anzsrc2020_for.csv` — the full classification, one row per code (2-digit
  divisions, 4-digit groups, 6-digit fields) with `level, code, title, group_code,
  division_code`.
- `housing_for_codes.csv` — a worked example: the subset of FoR fields relevant to
  housing research, tagged `core` / `adjacent` / `planning`.
- `anzsrc2020_for.xlsx` — the source ABS workbook (*1297.0 ANZSRC 2020*) the CSVs
  are extracted from.
- `_about_FoR_codes.md` — documents these files and how they map onto the search
  filters.

Note: `search.py` filters at the **4-digit** group level, not the 6-digit field
level, so to target a specific field (e.g. `330403 Housing markets`) you filter on
its parent group (`--four-digit-for 3304`). See `_about_FoR_codes.md` for detail.

### Worked example: housing grants

Because the closest housing pull is the union of groups `3304` and `4407`, and
`4407` (Policy and Administration) covers far more than housing, `housing_filter.py`
post-filters a result set down to grants that actually mention housing (keyword
matched, with an auditable `matched_keywords` column):

```sh
python search.py --four-digit-for 3304 --year-from 2022 --year-to 2025 --csv results/g3304.csv
python search.py --four-digit-for 4407 --year-from 2022 --year-to 2025 --csv results/g4407.csv
# combine the two .db files, then:
python housing_filter.py results/<union>.db --out results/housing_grants
```

## Example usage

To search for grants with the phrase "climate change" and export the results to a CSV file:

```
python search.py --search 'climate change' --csv "arc_grants.csv"
```

To search for grants with the phrase "climate change" and export the results to a SQLite database:

```
python search.py --search 'climate change' --sqlite "arc_grants.db"
```

To search for grants with the phrase "climate change" and export the results to a CSV file, limiting the results to 100 per page and only fetching the first 10 pages:

```
python search.py --search 'climate change' --csv "arc_grants.csv" --page-size 100 --max-pages 10
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
