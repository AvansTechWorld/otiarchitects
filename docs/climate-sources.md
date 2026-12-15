# Climate sources

Every climate figure in `content/climate.json` has a source and a date, and the build fails
if one does not. All figures are shown on the site as **indicative**. The sources panel under
the home film repeats this table for readers. Reviewed on **15 December 2026**.

No figure is a promise about any one site. Site levels, drainage, wind and seismic design come
from a survey and a structural engineer for each project, and must be approved under
applicable PNG regulations.

## Sources

| Id | Source | Date | Link | What it supports |
| --- | --- | --- | --- | --- |
| `csiro2011` | CSIRO and Australian Bureau of Meteorology, *Climate Change in the Pacific: Volume 2, Country Reports, Chapter 11 Papua New Guinea* (Pacific Climate Change Science Program) | 2011 | <https://www.pacificclimatechangescience.org/wp-content/uploads/2013/09/Papua-New-Guinea.pdf> | Wet season November to April and dry season May to October are clearly different only in Port Moresby; about 78% of yearly average rainfall falls in the wet season; dry south-easterly winds in the dry season. |
| `paccsap2013` | Pacific-Australia Climate Change Science and Adaptation Planning Program, *Current and future climate of Papua New Guinea* | 2013 | <https://www.pacificclimatechangescience.org/wp-content/uploads/2013/06/14_PACCSAP-PNG-11pp_WEB.pdf> | Port Moresby average annual rainfall 1,190 mm, about 78% in the wet season; northern islands have rain all year. |
| `spc2023` | Pacific Community (SPC), *Climate Change in the Pacific 2022 report: Papua New Guinea* | 2023 | <https://spccfpstore1.blob.core.windows.net/digitallibrary-docs/files/42/422471476151f5bc535fa4d18e78542c.pdf> | Port Moresby wet season December to April with about 80% of annual rainfall in those months; island and northern sites have more consistent rain through the year. |
| `wb2021` | World Bank Group, Climate Change Knowledge Portal, *Climate Risk Country Profile: Papua New Guinea* | 2021 | <https://climateknowledgeportal.worldbank.org/sites/default/files/country-profiles/15871-WB_Papua%20New%20Guinea%20Country%20Profile-WEB.pdf> | Port Moresby mean temperatures 26 to 28 °C and maximum 30 to 32 °C year-round (1991 to 2020); rain in every month in many areas; El Niño variability; projected rainfall increase, more extreme rain, fewer but more intense cyclones, rising temperatures. |
| `unhabitat2014` | UN-Habitat, *Port Moresby, Papua New Guinea: Climate Change Vulnerability Assessment* | 2014 | <https://unhabitat.org/sites/default/files/2014/07/Port-Moresby-Papua-New-Guinea-Climate-Change-Vulnerability-Assessments.pdf> | Port Moresby average yearly rainfall 1,270 mm, about 78% in the wet season; El Niño years tend to be drier; rain shadow of the Owen Stanley Range. Used for the general point that low coastal levels are site specific. |
| `adb2007` | Asian Development Bank, *Papua New Guinea: Lae Port Development Project, Summary Environmental Impact Assessment* | 2007 | <https://www.adb.org/sites/default/files/project-documents//40037-png-seia.pdf> | Lae area average annual rainfall 4,200 mm; humidity above 90% in the wet season; air temperatures 24 to 32 °C. |
| `wmo-daru` | World Meteorological Organization, climatic normals for Daru, as tabulated in *Daru*, Wikipedia (accessed 15 December 2026) | accessed 2026-12-15 | <https://en.wikipedia.org/wiki/Daru> | Daru average annual rainfall 1,807 mm; December to May brings about 80% of the year total; July to October is drier. |
| `solar` | Solar geometry at 6.7 to 9.1 °S (Lae, Port Moresby and Daru latitudes), calculated from latitude | 2026-12-15 | none | Near-equatorial sun path: high noon sun, about twelve hours of daylight all year, sunrise near 6 am and sunset near 6 pm, short dawns and dusks. |

## Figures shown on the site

### National

| Figure | Value (indicative) | Source | Date | Caveat |
| --- | --- | --- | --- | --- |
| Seasons | Wet season about November to April; dry season about May to October. The contrast is strong only around Port Moresby. | `csiro2011` | 2011 | Some sources use December to April for Port Moresby (`spc2023`). |
| North and Lae coast | Rain in every month. | `spc2023` | 2023 | The Lae area is one of the wettest in the country. |
| Year to year | El Niño can bring drought and a late monsoon. Wetter years bring floods and landslides. | `wb2021` | 2021 | Extremes vary by year and place. |
| Outlook | Rainfall is expected to rise in most areas with more extreme rain events. Tropical cyclones are projected to be less frequent but more intense. Temperatures are rising. | `wb2021` | 2021 | Projections are not certainties and are not a site forecast. |
| Sun | High, steep noon sun. About twelve hours of daylight all year. Sunrise near 6 am, sunset near 6 pm, short dawns and dusks. | `solar` | 2026-12-15 | Changes slightly through the year with the sun's declination. |

### Port Moresby

| Figure | Value (indicative) | Source | Date | Caveat |
| --- | --- | --- | --- | --- |
| Annual rainfall | About 1,000 to 1,270 mm | `paccsap2013` | 2013 | Reviewed sources give 1,190 mm and 1,270 mm. Station records differ. |
| Share in the wet season | About 78 to 80% | `csiro2011` | 2011 | `spc2023` gives about 80% for December to April. |
| Wet season | About November to April; some sources use December to April | `spc2023` | 2023 | Dates vary by source and year. |
| Temperatures | About 23 to 32 °C; maxima 30 to 32 °C all year | `wb2021` | 2021 | Daily and yearly variation. |
| Dry season winds | Drier south-easterly winds | `csiro2011` | 2011 | General pattern. |

The brief's "historically outside the usual tropical-cyclone track" is shown as a summary
line in `content/climate.json` from the brief. It is not one of the sourced figures above.
Confirm with the PNG National Weather Service before publishing it as a stand-alone claim.

### Lae

| Figure | Value (indicative) | Source | Date | Caveat |
| --- | --- | --- | --- | --- |
| Annual rainfall | About 4,200 to 4,500 mm | `adb2007` | 2007 | Recorded totals vary by station and year. |
| Rain through the year | Rain in every month | `spc2023` | 2023 | Peak falls vary by source. |
| Temperatures | About 24 to 32 °C | `adb2007` | 2007 | Daily and yearly variation. |
| Humidity | Above 90% in the wet season | `adb2007` | 2007 | General pattern. |

### Daru and the Western Province coast

| Figure | Value (indicative) | Source | Date | Caveat |
| --- | --- | --- | --- | --- |
| Annual rainfall | About 1,800 to 2,000 mm | `wmo-daru` | accessed 2026-12-15 | The WMO normals tabulated for Daru give 1,807 mm. |
| Share in the wet season | Over 75%, about 80%, December to May | `wmo-daru` | accessed 2026-12-15 | Derived from the monthly normals (Dec to May is about 80% of the 1,807 mm total). |
| Tides and storm surge | Low-lying coast. Levels are site specific and need a survey. | `unhabitat2014` | 2014 | No tide or flood level is assumed for any site. |

## Structural and ground wording

Papua New Guinea sits on the Pacific Ring of Fire, so earthquakes are part of design. The site
gives general principles only: compact regular plans, bracing, tied roofs and good connections,
"checked by a structural engineer and approved under applicable PNG regulations". The build
rejects wording that reads as a guarantee (for example guarantee, flood-proof, earthquake-proof,
cyclone-proof, will never flood).

## Re-check list

Before launch and once a year:

1. World Bank Climate Change Knowledge Portal country page and profile for Papua New Guinea.
2. Pacific Climate Change Science Program country report for PNG (and the SPC 2022 update).
3. PNG National Weather Service records for Port Moresby, Lae and Daru.
4. FAO country climate notes.

Update `content/climate.json` (value, source, date), then run `python3 build.py`. The build
fails on any figure without a source and date, or any wording that reads as a guarantee.
