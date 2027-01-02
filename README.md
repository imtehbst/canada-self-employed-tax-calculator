# Tax calculators for Canada

Free pages for self-employed people and small landlords, for 2026 and 2027. Quebec isn't covered.

- [Self-employed tax](https://imtehbst.github.io/canada-self-employed-tax-calculator/): federal tax, provincial or territorial tax and CPP
- [Rental income tax](https://imtehbst.github.io/canada-self-employed-tax-calculator/rental-income/)
- [GST/HST Quick Method](https://imtehbst.github.io/canada-self-employed-tax-calculator/gst-hst-quick-method/) against the regular method
- [GST/HST $30,000 limit](https://imtehbst.github.io/canada-self-employed-tax-calculator/gst-hst-registration/): whether you have to register, and from what day
- [Vehicle and mileage](https://imtehbst.github.io/canada-self-employed-tax-calculator/vehicle-expenses/)
- [CRA mileage rate](https://imtehbst.github.io/canada-self-employed-tax-calculator/cra-mileage-rate/) for 2026 and 2027, and by year since 2015
- [Home office](https://imtehbst.github.io/canada-self-employed-tax-calculator/home-office/): the business-use-of-home claim, T2125 line 9945
- [Reseller profit](https://imtehbst.github.io/canada-self-employed-tax-calculator/reseller-profit/) after eBay.ca, Poshmark, Etsy or your own fees
- [Reselling tax](https://imtehbst.github.io/canada-self-employed-tax-calculator/reselling-tax/): profit and tax on a year of reselling, with unsold stock left out
- [Uber and delivery drivers](https://imtehbst.github.io/canada-self-employed-tax-calculator/driver-tax/): profit, tax and GST/HST, with the different rules for rides and deliveries
- [2027 due dates](https://imtehbst.github.io/canada-self-employed-tax-calculator/tax-deadlines-2027/): income tax and GST/HST, for sole proprietors
- [Tax instalments](https://imtehbst.github.io/canada-self-employed-tax-calculator/tax-instalments/) for 2027: whether you have to pay them, and how much on each date
- [About](https://imtehbst.github.io/canada-self-employed-tax-calculator/about/): who makes the pages, sources, checks and corrections. Add real corrections to its list.
- [Spreadsheets](https://imtehbst.github.io/canada-self-employed-tax-calculator/spreadsheets/): what is in each Tidy Loonie workbook, with a page for each one. Styles are in `spreadsheets/shop.css`.

`calc.js` holds the rates and the maths, `ui.js` the shared page helpers and `site.css` the styles. `phone.js` keeps typed numbers on a refresh, in that tab only, and shows the answer at the bottom of a phone screen. The rates come from CRA guides T4127 and RC4058 and the Department of Finance, and need updating each year. The selling fees come from each platform's own pages, listed in a comment in `reseller-profit/index.html`, and can change at any time.

When you change `calc.js`, `ui.js`, `phone.js` or `site.css`, raise the `?v=` number in every page so browsers fetch the new copy.

- `python3 tests/check.py` compares the income tax and CPP with a second calculation that uses the constants CRA prints.
- `python3 tests/check_pages.py` checks the rental, GST/HST, $30,000 limit, vehicle, home office, instalment and reseller maths.
- `python3 tests/check_tables.py` checks the worked answers printed in the pages against `calc.js`. Add `--write` to update them after a rate change.
- `python3 tests/check_shop.py` checks spreadsheet prices, links, titles, example numbers, internal links and the sitemap. Add the folder of EXAMPLE workbooks to check the numbers against the files too.
- `python3 tests/check_dates.py` checks the dates, weekdays and next business days on the 2027 due dates page. Make a new page each year from the CRA's own.
- `python3 tests/check_demo.py` checks `demos/painting-quote/`, a sample quote calculator that isn't part of the tax pages and isn't in the sitemap. Its prices are made up.
- `python3 tests/check_inputs.py` checks how typed numbers are read, then odd input in a real browser if Playwright for Node is installed.

`17dc6121c8879d4fcad8782b8d150a1a.txt` is the site's public [IndexNow](https://www.indexnow.org/documentation) key, which lets Bing and others know when a page changes. Leave it where it is.

Made with the help of AI (Claude). An estimate, not tax advice. The Overpass font is under the SIL Open Font License (`overpass-LICENSE.txt`).
