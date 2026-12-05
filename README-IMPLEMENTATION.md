# Random Name List — implementation notes

## Shared assets
- `assets/site.css` contains the shared stylesheet used by all pages.
- `assets/generator.js` powers the name-list controls.
- `assets/home.js` powers homepage country search.

## Generator features in this update
- Search and alphabet filtering remain available.
- Random selection now respects active search/letter filters and shows a helpful no-results message.
- Custom visible count, batch generation (5/10/20) and no-repeat mode are available.
- Every name row has keyboard-accessible Copy and Save controls.
- Favorites and recent picks are stored in browser local storage on the current device.
- Visible names can be downloaded as TXT, CSV or JSON.
- Non-identifying events (such as `country_open`, searches, random picks, copy/save and downloads) are pushed to an existing `window.dataLayer`; no analytics library is loaded by this project.
- Favorites and recent picks are browser-local and do not require an account.

## SEO and maintenance changes
- Shared CSS and JavaScript are external files under `/assets/`; name rows remain pre-rendered in HTML.
- Country hubs include a source/methodology note. Country hubs and category collections include `BreadcrumbList` and `CollectionPage` JSON-LD; the homepage includes `WebSite` JSON-LD.
- The `/data-sources/` page lists official source examples and explicitly notes that they are not a complete source catalogue for all 28 countries. Unsupported ranking/population claims were removed or qualified where they could not be substantiated from a dated reference.
- `netlify.toml` sets security response headers. Validate the Content Security Policy and contact form against the deployed site before treating the deployment as verified.

## Deliberately not inferred
Gender/style filters were not added to mixed/random collections because the source rows do not contain verified per-name gender or style metadata. Filtering those lists by guessed classifications could mislabel names. Gender-specific collections remain available where the site already has separate boy, girl and unisex pages.

Meanings and origins were not auto-generated for every entry. Those require reliable per-name references; inventing or bulk-guessing meanings would reduce accuracy.

## Verification
Run:
```bash
python tests/check_site.py
node --check assets/generator.js
node --check assets/home.js
```
Also follow `SEO-CHECKLIST.md` after deployment. Search Console ownership, indexing status, contact-form delivery and field Core Web Vitals require access to the live services and cannot be established by source-code checks.


## December 2026 pre-launch content and theme update

- Added explicit light/dark mode controls site-wide. The initial theme follows the visitor's operating-system preference; a manual choice is saved in browser local storage.
- Expanded short country hub and generator editorial sections with practical, non-ranking guidance and examples already present in each page's collection.
- Added worldwide random girl-name and boy-name collections with 550 unique entries each, compiled from the current country-specific collections. These pages do not claim that an entry is exclusive to one country or that the list is a popularity ranking.
- Existing country-specific gender lists were not padded with names from unrelated countries. Their individual counts remain dependent on the curated source lists and should be expanded only with country-appropriate, verified entries.
- Functional pages such as Contact and the 404 page intentionally remain concise rather than being padded to reach a word target.

## December 2026 competitor-keyword update

- Titles, meta descriptions, Open Graph/Twitter tags, H1 and CollectionPage schema names were updated on 156 pages using the competitor keyword export (name generator by country, `<nationality> name generator`, male/female name generator, surname generator, nickname generator).
- All URLs, page body content, name lists, scripts and the sitemap are unchanged.
- Keyword data was available for US, UK, Germany, France, China, Mexico and India. The other countries follow the same keyword pattern; refine them when country-specific keyword data is available.
- Competitor keywords for Japan, fantasy, project/brand and "fake identity" names were not used because the site has no matching pages or intent.
