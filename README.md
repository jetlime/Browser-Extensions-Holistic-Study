# Browser-Extensions-Holistic-Study

## Existing Source-Code

- `./analysis-firefox.py`: Plot statistical analysis for the already collected firefox extensions

- `./firefox-get-links-per-page.py`: Scrap the links of chrome extensions by categories to fill in `./data/firefox/links.json`

- `./firefox-fetch-data.py`: Scrap metadata of all browser extensions defined in `./data/firefox/links.json`, to fill `./data/firefox/data.json`

- `./chrome-get-links-per-page.py` (Partially implemented): Scrao the chrome extensions links to fill in `./data/chrome/links.json`

## Overall Statistical Analysis

### Badges

![](./analysis-results/badge-distribution.png)

### Permission Usage

![](./analysis-results/permission-distribution-hue.png)

### Update Frequency

![](./analysis-results/update-frequency.png)

### User Distribution

![](./analysis-results/user-distribution-cdf.png)