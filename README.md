# C&R Test Jam field guide

A static guide to the cancel-and-rewrite journey. The scenario sheet remains the source of truth; a green PT status is not launch sign-off. The guide and this repository are public; linked Root resources require sign-in. Search indexing is discouraged, not prevented.

## Refresh the scenario snapshot

1. Open the [C&R test sheet](https://docs.google.com/spreadsheets/d/1DFR-SdeXqfrSFTfNq3TVDTGNH6Py00Wi9gxd5bZYHIc/edit#gid=1006), select **Scenarios**, and download that tab as CSV via **File → Download → Comma-separated values**. Save it outside this repository. Export the whole tab, including rows 1–4, so the original sheet row numbers are retained. The current grid is A1:I247; include any new rows and check the headers have not changed.
2. Run `python3 scripts/snapshot.py /path/to/Scenarios.csv data/scenarios.json`. It stamps the CSV file's modification time in America/Chicago, so download a fresh CSV and confirm its timestamp before running. It expects row 4 headers and takes rows whose column A is an S-ID. Mapping: A → ID, B → title, E → PT status, I → text after `Expected:` through the next fixture, setup, readiness or source marker. The row number is retained for the link. State tags come from state names and uppercase abbreviations in the title or notes; plan and money tags come from words in the title and expected text. Unspecified dimensions are not inferred. Review these tags for new cases. It intentionally does not copy accounts, fixture notes, team, evidence or tracking fields. The Test accounts tab is linked, never copied.
3. **Manually inspect every output row before publication.** Remove any account or policy identifiers, credentials, private links, customer data, addresses, contact details, internal hostnames or other sensitive text that appear even in an allowed column. Do not commit the CSV. Compare new expected results and scope with the live sheet; do not silently publish a contradictory expectation. The script's checks are not a substitute for review.
4. Run `python3 -m unittest discover -s tests -v` and `node --test tests/filters.test.mjs`. Review `git diff` and the full snapshot, commit the reviewed changes and push `main`. Verify the deployed page, filtered scenarios and timestamp. If the sheet changes its columns or `Expected:` format, stop and update the mapping and tests rather than guessing.

## Local preview

Run `python3 -m http.server 8000`, then open the local server in a browser. The JSON fetch requires HTTP; opening the HTML as a file is not supported.

## Design references

The journey uses the final design frames in [Figma](https://www.figma.com/design/jfYmg0alWCawg2ozovfQrb/) and the [journey spec](https://joinroot.atlassian.net/wiki/spaces/Onboarding/pages/5812355073). Cropped screenshots retain the design content while omitting browser chrome. Amounts, state and card in the images are examples; the sheet documents current expectations and known conflicts.
