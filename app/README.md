# Space Apps Project Explorer — Google Maps patch

Built against the three uploaded files `worker.js`, `app.js`, `index.html`. Existing search behavior is retained. Map is opt-in and loads Google Maps only when the visitor clicks **Show map**.

## Install

1. Back up your Cloudflare project. Copy `src/worker.js` to your `src/worker.js`, and `public/index.html`, `public/app.js`, `public/map.js`, `public/map.css` to your `public/` directory. Keep your existing `public/style.css` and `wrangler.toml`.
2. In Google Cloud, enable **Maps JavaScript API**, create a **browser API key**, restrict it by **HTTP referrer** to your production and development site domains, and restrict it to **Maps JavaScript API**. Billing is required. The browser key is inherently public; domain/API restrictions are important. Do not put a secret server-side API key here.
3. Set `GOOGLE_MAPS_BROWSER_KEY` in your Cloudflare Worker environment (via Cloudflare dashboard or `npx wrangler secret put GOOGLE_MAPS_BROWSER_KEY`). For local development, use `.dev.vars` containing `GOOGLE_MAPS_BROWSER_KEY=...` and do not commit it. This key is returned to browsers via `/api/map-config` intentionally.
4. Run `npx wrangler d1 execute spaceapps-catalog --remote --file=sql/map_schema.sql` to create map tables.
5. Run `npx wrangler d1 execute spaceapps-catalog --remote --file=sql/map_import.sql` to load 82 accepted pin locations and 121 project-location relationships. If Wrangler reports a SQL/file size limit, split the import into smaller files.
6. Deploy normally using `npx wrangler deploy`.

## Data / future refresh

The bundled SQL is generated from the audited `map_candidates(1).csv` and `project_study_locations.csv` files available in this conversation. It is **not** a generic example. Only `pin` records are included; no countries or broad `region` points. Data is GeoNames-derived, not Google-geocoded, so coordinates can be stored independently. The map API joins against your existing `projects` table; project IDs must match those in your D1 export.

To regenerate:

```
python3 scripts/build_map_sql.py --candidates map_candidates.csv --projects project_study_locations.csv --out sql/map_import.sql
```

`--include-regions` adds provisional region records to the import but **does not** display them (the map endpoint deliberately selects only `pin`). Review them before changing that endpoint.

## Caveats

- No geocoding API is used. Google Maps provides only the map display.
- The Google Maps JS API is loaded on demand. Browser referrer restrictions must allow your local preview URL for local testing.
- Map locations are approximate representative GeoNames points; they are not polygon boundaries or exact study-site locations.
- No marker clustering is implemented in this first small prototype (82 locations); nearby pins may overlap. Cluster markers after validating the initial experience.
- No full-text query/map cross-filtering yet. Clicking a marker loads linked projects with pagination.
- Existing catalog country filter describes the **team location**, not necessarily the study location.
- The SQL importer uses INSERT OR REPLACE for accepted locations and INSERT OR IGNORE for relationships. It does not delete stale relationships if the input later changes; do a deliberate refresh if needed.

## Awards and recognition

Apply `sql/001_competition_outcomes.sql` before deploying this Worker, including to any local D1 test database. Export outcomes from the source SQLite database with `python3 scripts/export_outcomes.py --db ~/spaceapps_2026.sqlite --out ~/project_outcomes.sql`, then import with `npx wrangler d1 execute spaceapps-catalog --remote --file="$HOME/project_outcomes.sql"`. The export is additive and repeatable. Full catalog exports also include outcomes for the exported projects. Existing map endpoints are unchanged; the supplied frontend has no map controls.

Search supports `award=global_nominee`, `global_finalist`, `honorable_mention`, or `global_winner`, combined with existing filters. Counts describe archived projects, not all officially announced teams. Zero means no records imported for that stage. The December 3 snapshot contained 2,128 nominees, of which 2,127 matched archived projects; CEZERI X had no submitted project and was not imported. Future stages can be loaded without redeploying. Search URLs retain filter state.
