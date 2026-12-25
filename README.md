# Self-employed tax calculator for Canada

A free page that estimates federal tax, provincial or territorial tax and CPP on self-employed profit, for 2026 and 2027. Quebec isn't covered.

https://imtehbst.github.io/canada-self-employed-tax-calculator/

- `calc.js` holds the rates and the maths. The rates come from CRA guide T4127 and need updating each year.
- `python3 tests/check.py` compares the answers with a second calculation that uses the constants CRA prints.

Made with the help of AI (Claude). An estimate, not tax advice. The Overpass font is under the SIL Open Font License (`overpass-LICENSE.txt`).
