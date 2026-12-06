# Fielmente_LP_Search_ALL: ad build, Dec 2026

Google Ads account **Fielmente_Main** (127-925-2301), campaign **Fielmente_LP_Search_ALL** (ID 24451106091).
Every ad and sitelink lands on a page of this repo (lp.fielmente.com).

## What this adds

| Ad group | New RSAs | Angle |
|---|---|---|
| LP - Hospitality Marketing | 2 | A: keyword headlines pinned to position 1. B: proof and benefits, keyword insertion |
| LP - Resort Marketing | 2 | same split |
| LP - Hotel Marketing | 2 | same split |
| LP - Website Development, Branding, Social Media, Google & Meta Ads, Hotel SEO, Wellness Marketing | 1 each | proof and benefits, keyword insertion |

Each ad group then runs up to 3 RSAs, the Google maximum for enabled RSAs in one ad group.
Existing ads are left running so Google can compare them with the new ones.

Campaign-level assets (these replace the generic account-level sitelinks and callouts for this campaign only):

- 12 sitelinks, one per landing page
- 12 callouts
- 2 structured snippets: Service catalog, Types

## Files

- `build.py`: all copy lives here. It checks every character limit (30 per headline, 90 per description,
  15 per path, 25 per sitelink text and callout, 35 per sitelink description) and writes the CSVs.
- `rsa_upload.csv`: bulk upload for the new responsive search ads.
- `assets_upload.csv`: bulk upload for sitelinks, callouts and structured snippets.

To change copy: edit `build.py`, run `python3 build.py`, upload the CSV in Google Ads under
Tools > Bulk actions > Uploads, click **Preview**, check the changes, then **Apply**.

## Claims used

Ads only use numbers that the matching landing page already shows (`content/pages.ts`):
500+ brands since 2020 / 500+ properties served, 1,000+ campaigns, +38% avg. direct revenue lift,
95% client retention, avg. 2.4x ROAS, top 3 in 90 days (avg.), 2x more calls from Maps.
The pages also say "120+ hotels & resorts" in places, which contradicts 500+; the ads avoid 120+.
If the page numbers change, update the ads too.

## Not covered here (next steps)

- Every keyword in the Hospitality, Resort and Hotel ad groups is exact match (as of 4 Dec 2026),
  Google reports "Limited by search volume", and the
  ₹500/day budget is mostly unspent. Adding phrase-match versions of the main keywords
  (with negatives such as jobs, course, salary, internship, free template) is the biggest lever left.
- Enhanced conversions show a setup issue in the campaign diagnostics.
