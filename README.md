# ECO346 Assignment 3: Solar power across the world
**Umair Abdullah, FA24-BED-075** | Language: Python | Run: `python code/assignment3.py`

Focus country: k = 75, **Guinea-Bissau (GNB)**

## 1. Joining data to a world map
- **1.1** Countries remaining for 2023: **210**
- **1.2** Map units with a value (of 177): `ISO_A3` **167**, `ISO_A3_EH` **169**, `ADM0_A3` **167**
- **1.3** Best key: `ISO_A3_EH`. Units with no value, excluding Antarctica (**7**): French Southern and Antarctic Lands, Kosovo, Lesotho, Northern Cyprus, Somaliland, Ukraine, Western Sahara. Data rows with no map unit: **41**.

`ISO_A3` codes France and Norway as -99, so their data cannot match. Most unmatched rows are small islands, city-states or territories, which the coarse 1:110m world map leaves out or merges into a larger country.

- **1.4** Guinea-Bissau, 2023: **0.0%**. It **has** a map unit after the join.

![q1](figures/q1_solar_equal_earth.svg)

## 2. Projections
| Continent | Web Mercator (%) | Equal Earth (%) |
|---|---|---|
| Asia | 14.4 | 23.1 |
| Africa | 10.2 | 22.2 |
| North America | 34.6 | 18.1 |
| Europe | 31.1 | 17.1 |
| South America | 6.4 | 13.2 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |

![q2](figures/q2_mercator_vs_equal_earth.svg)

A choropleth should use Equal Earth. Readers judge how common a colour is by how much space it covers, so areas must be honest. In Web Mercator, Europe takes 31.1% of the land and Africa only 10.2%, making Europe look three times larger. In Equal Earth, Africa has 22.2% and Europe 17.1%. Mercator therefore exaggerates high-latitude countries and shrinks much of Africa's pattern. (Europe includes all of Russia in this file.)

## 3. Mapping change, 2013 to 2023
- Countries on the map with a change: **169** (210 in the data)
- Countries on the map showing a fall: **1** (Slovakia, about -0.004 points)
- Largest increase on the map: **Palestine, +40.0 points** (largest in all data: Cook Islands, +50.0, which has no map unit)
- Guinea-Bissau: **0.0 points**

**Palette choice: sequential**, with the single fall flagged separately in red.

![q3](figures/q3_change.svg)

Of 169 mapped countries, 148 rose, 20 were unchanged and only 1 fell, by a tiny amount. The data almost entirely runs in one direction, so a sequential palette shows the size of growth clearly. A diverging palette would spend half its colours on falls that barely exist, squeezing the differences among rising countries.

## Bonus: Dorling cartogram
![bonus](figures/bonus_dorling.svg)

The cartogram shows where people live. China and India are only two circles but hold a huge share of people, and both sit in the 5-10% band. Nigeria and Indonesia stand out as very populous countries below 1%. Meanwhile large, thinly populated places such as Australia, Canada and Russia shrink, so their area no longer dominates the reader's impression.

*The cartogram is a Python implementation of the Dorling circle-repulsion method.*
