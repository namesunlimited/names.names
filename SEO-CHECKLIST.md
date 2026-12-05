# Launch and SEO verification checklist

This project is a static HTML site. These checks need to be completed in the live Netlify deployment and Google Search Console; they cannot be completed from the ZIP alone.

## Before deployment
- Run `python tests/check_site.py`.
- Run `node --check assets/generator.js` and `node --check assets/home.js` where Node.js is available.
- Deploy to a Netlify preview first and test the homepage, one regular name list, one large list, a random-name page, the About page, the contact form and the 404 page.
- Confirm that `https://random-name-list.netlify.app/` remains the canonical host and that existing URLs still resolve.

## Google Search Console
1. Verify the site property using a verification method available in the account. Do not add a placeholder verification token to the HTML.
2. Submit `https://random-name-list.netlify.app/sitemap.xml`.
3. Inspect the homepage, one country hub, one normal category page, one large random-name page and `/data-sources/`.
4. Review Page Indexing and inspect any important URL reported as Crawled - currently not indexed, Duplicate without user-selected canonical, or Alternate page with proper canonical. Investigate page-by-page; do not blanket-change canonicals.
5. Compare impressions, clicks, CTR and queries over time. Use actual query data before rewriting titles or expanding content.

## Live performance and accessibility
- Test at 320, 375, 390, 430, 768, 1024, 1280 and 1440 CSS pixels.
- Run Lighthouse/PageSpeed Insights on the homepage, a normal list and a large random-name page.
- Check Core Web Vitals field data when available; a local Lighthouse run is a lab test, not field data.
- Test keyboard-only navigation, visible focus, copy/save buttons and screen-reader announcements.
- Test favorites on a second tab and verify that clearing browser storage removes them.
- Test Netlify Forms on the deployed site, including success and error behaviour.
- Verify response headers in the live deployment. If a Content-Security-Policy report shows blocked legitimate resources, adjust the policy deliberately rather than removing it without review.

## Measurement
The generator emits non-identifying custom events to `window.dataLayer` only when a data layer is already present. This package does not load Google Analytics or Google Tag Manager. Add an analytics provider only when the site owner chooses one, updates the privacy notice, and configures any required consent controls.
