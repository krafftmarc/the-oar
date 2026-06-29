---
title: "Abstracts and key facts by source — data center water use, mitigation, legal/CWA"
date: "2026-06-25"
source: "web fetch summaries of sources.md links"
topic: "data center water use / mitigation / NPDES / Clean Water Act"
---

# Abstracts and key facts, by source
*Compiled 2026-06-25 — short summary + bullet facts per source, for fast scanning while writing.*

---

## Best practices / mitigation / technical

### [Water Risk for Data Centers — Waterplan](https://www.waterplan.com/blog/water-risk-for-data-centers)
Data centers consume massive quantities of water for cooling, creating environmental and operational challenges as the industry expands. Covers water risks (scarcity, aquifer depletion, regulatory pressure) and best practices (efficient cooling, recycling, community engagement).
- Global data centers use 200+ terawatt-hours of electricity annually; a typical 1MW facility with traditional cooling uses ~6.75 million gallons of water/year
- Data center market projected to grow ~10.9% annually, 2023–2030
- Water-cooled facilities use ~10% less energy than air-cooled alternatives
- Los Angeles rated "medium-high" water scarcity risk; groundwater is only 11–12% of its supply
- Solutions: dry-cooling tech, water recycling, recycled wastewater, community water replenishment

### [4 Ways To Eliminate Data Center Water Pollution — Data Center Knowledge](https://www.datacenterknowledge.com/sustainability/4-strategies-for-eliminating-data-center-water-pollution)
Data centers pollute water through chemical runoff from evaporative cooling, not just through volume consumed. Biocides, corrosion inhibitors, and heavy metals accumulate at scale even when discharge concentrations are low.
- A single facility can discharge up to 5 million gallons/day — equal to 15,000+ homes
- Three pollutant categories: biocides (chlorine dioxide, bromine), corrosion inhibitors (phosphates), heavy metals (copper, zinc, lead)
- Wastewater often bypasses municipal treatment, flowing directly into lakes/streams/aquifers
- Four mitigation strategies: water-free cooling, safer chemical treatments, distributing discharge across sites, pre-discharge treatment

### [How to use water wisely in data centers — Ramboll](https://www.ramboll.com/en-us/insights/decarbonise-for-net-zero/how-to-use-water-wisely-in-data-centers)
Cooling demand strains local water resources; the piece lays out strategies balancing efficiency with environmental stewardship via cooling optimization, recycled water, and community partnerships.
- PUE (power) vs. WUE (water) trade-off: improving one can worsen the other — needs integrated approach
- Direct-to-chip and immersion liquid cooling reduce water dependence
- Reclaimed wastewater, rainwater harvesting, greywater reuse all cut potable water use
- Ramboll recommends six strategies, incl. water audits, monitoring, and constructed wetlands for blowdown treatment

### [Water Efficiency — Lawrence Berkeley National Lab](https://datacenters.lbl.gov/water-efficiency)
Most data center operators don't measure their own water consumption, despite it being significant industry-wide; LBL provides best-practice resources for tracking and reducing use.
- U.S. data centers estimated to consume 400+ million gallons/day (Nature, 2018)
- Fewer than 1/3 of U.S. operators currently measure/monitor water consumption
- WUE (water usage effectiveness) is the standard comparison metric
- Consumption is both direct (cooling) and indirect (power-generation water use)
- Recommended steps: metering, raising chilled-water setpoints, chiller evaluation, better air management

### A Framework for Auditing Data Center Energy Usage and Mitigating Environmental Footprint (arXiv)
⚠️ Fetch failed — PDF returned as unreadable binary. URL: https://arxiv.org/pdf/2102.04446 — try `author.py brief` directly on this one, or find an HTML/abstract version.

### Data Centers Water Footprint: The Need for More Transparency (AGU Advances)
⚠️ Fetch failed — paywalled (HTTP 402). URL: https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2025AV002140

---

## Legal / regulatory / Clean Water Act

### [Water Use and Regulation in Data Centers: Preparing for the 2026 Standard — Control Associates](https://controlassociatesinc.com/blog/data-center-water-regulation-2026)
Water is now the second-largest constraint on data center development after power. U.S. consumption (17–20 billion gal in 2024–25) could quadruple by 2030 as 2026 regulations tighten.
- "A single hyperscale campus can now evaporate more water daily than a town of 10,000 people"
- Microsoft used 7.8B gallons in 2024 (+34% YoY); Google used 6.3–6.8B gallons
- 2026 baseline: NPDES permits mandatory for all cooling tower discharge — limits on temperature, TDS, pH, PFAS, legionella
- State rules diverging: Virginia requires reclaimed water; Arizona nearly bans new groundwater permits; Ohio/Iowa/Texas/Georgia building data-center-specific NPDES general permits
- Best-in-class facilities (95%+ recycling) hit <0.2 L/kWh water use vs. industry average 1.8 L/kWh

### [Data centers and water — Project Finance](https://www.projectfinance.law/publications/data-centers-and-water)
Data centers should ideally co-locate with existing water treatment infrastructure; developers face complex regulatory, environmental, and real-estate tradeoffs, with innovations like waste-heat recovery as potential offsets.
- WUE = annual water use (liters) ÷ computing energy (kWh)
- Alternative water sources contribute <5% of typical data center's supply — most rely on municipal/regional utilities
- Co-location requires coordinating wastewater permits, discharge standards, possible treatment-capacity upgrades
- Site selection often needs long-term lease/concession deals with publicly-owned water utilities, plus community buy-in
- Several hyperscalers have pledged "water-positive" status by 2030

### [Water use in US data centers: Legal and regulatory risks — Nixon Peabody LLP](https://www.nixonpeabody.com/insights/articles/2025/09/05/water-use-in-us-data-centers-legal-and-regulatory-risks)
Operators face mounting legal exposure over water use, especially in scarce regions; states are adding disclosure and conservation mandates, and municipalities are requiring water-management plans at permitting.
- Mid-sized facility: ~300,000 gal/day, roughly equal to 1,000 homes
- Texas data centers could use up to 399 billion gallons/year by 2030 — ~6.6% of state's total water use
- 40%+ of planned/existing U.S. data centers sit in "high" or "extremely high" water-scarcity areas
- Minnesota now requires water appropriation permits (incl. aquifer testing) for facilities over 100M gal/year
- AZ, CA, CO, MN, TX, VA all moving on water-use disclosure/conservation rules for data centers

### [Environmental Permitting for AI Data Centers — frESH Law Blog](https://www.freshlawblog.com/2026/05/20/environmental-permitting-for-ai-data-centers-federal-acceleration-federal-lands-and-state-resistance/)
Federal government (Executive Order 14318) is fast-tracking environmental review and opening federal land for AI data centers, while states/localities push back with their own water/energy/moratorium legislation — creating a tangled multi-level permitting landscape.
- EO 14318 (July 2025): categorical NEPA exclusions, FAST-41 "transparency project" designation for qualifying data centers
- DOE picked 4 federal sites (July 2025); Air Force offered 3,100 acres across 5 bases (Oct. 2025); first project got FAST-41 status (April 2026)
- 300+ data center bills introduced across 30+ states in 2026 — covering energy cost allocation, water disclosure, construction moratoriums
- Top permitting friction points: air quality/backup power, water/cooling discharge (PFAS concerns), federal land-use plan amendments
- Maine's moratorium bill (LD 307) passed the legislature but was vetoed by the governor; some developers have instead negotiated community benefit agreements

### [Green AI Institute — US Policy Whitepaper](https://www.greenai.institute/whitepaper/policy/us)
Overview of the patchwork of US environmental law applying to data centers/AI: Clean Water Act, Clean Air Act, RCRA, plus energy-efficiency mandates and climate executive orders.
- Clean Water Act §402 (NPDES) requires permits + discharge limits — explicitly named as a water-management requirement for data centers
- Energy Independence and Security Act of 2007 sets energy-intensity reduction targets, incl. 100% fossil-fuel reduction goal for federal buildings by 2030
- Executive Order 14008: carbon-free power sector by 2035, net-zero by 2050 — affects how data centers source power
- Energy Star Program certifies efficiency via PUE benchmarks
- NEPA/ESA/CERCLA can require environmental assessments before construction, covering ecosystem and hazardous-waste concerns

### Data Center Energy Infrastructure: Federal Permit Requirements (Congress.gov CRS R48762)
⚠️ Fetch failed — HTTP 403 (likely blocks automated fetches). URL: https://www.congress.gov/crs-product/R48762 — try opening manually in a browser or via `author.py brief`.

### Tackling environmental woes for U.S. data centers — Lexology
⚠️ Fetch failed — HTTP 403. URL: https://www.lexology.com/library/detail.aspx?g=1a1ac8a4-e370-4de9-ab18-992f23bf23c0 — Lexology generally blocks scraping; may need manual copy/paste.

---

## Active permit fights (case studies)

### [Tell Ohio EPA: No general wastewater permits for Ohio data centers — Save Ohio Parks](https://saveohioparks.org/2025/12/14/tell-ohio-epa-no-general-wastewater-permits-for-ohio-data-centers/)
Advocacy campaign opposing Ohio EPA's proposed blanket wastewater permit for data centers, arguing it skips individual review and allows water-quality degradation.
- 217 data centers already operating in Ohio, more under construction; each can use up to 5M gal/day
- Draft permit explicitly allows "a lowering of water quality" to accommodate economic development
- No PFAS regulation, no baseline water-quality measurements, no pollutant concentration limits in the draft
- Data centers evaporate ~80% of water used, concentrating pollutants in the remaining 20% discharged
- Public comment deadline extended to Jan. 16, 2026 after a quietly-set Dec. 17 deadline

### [Tell Ohio EPA: New data center wastewater permit puts our waters at risk — Alliance for the Great Lakes](https://greatlakes.org/2026/01/tell-ohio-epa-new-data-center-wastewater-permit-puts-our-waters-at-risk/)
Companion advocacy push against the same Ohio EPA general permit, emphasizing risk to Lake Erie and the drinking-water supply for half of Ohio.
- Comment deadline: Jan. 16, 2026, 5pm
- 50%+ of Ohioans rely on Ohio surface waters (incl. Lake Erie) for drinking water
- General permit applies identical discharge standards regardless of facility size/location/cooling tech
- No limits on nitrogen/phosphorus discharge — raises harmful algal bloom risk
- Argued to reduce public transparency/accountability vs. individual site-specific permits

### [Data Centers and Wastewater — Resource Renew](https://wlssd.com/blog/data-centers-and-wastewater/)
Explains how data center cooling wastewater differs technically from household sewage, and what utilities require before connecting a facility to the public system.
- Cooling water is low in nutrients/organics but high in salts/minerals — doesn't match what treatment plants are built for
- Resource Renew's MPCA permit blocks non-contact cooling water discharge unless no cost-effective alternative exists
- New facilities must pass capacity-fee assessment, engineering review, and local government approval before connecting
- All industrial users, including data centers, must meet pretreatment standards to protect infrastructure

---

## Failed fetches — needs manual follow-up
- [AGU Advances paper](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2025AV002140) — paywalled (402)
- [arXiv framework paper](https://arxiv.org/pdf/2102.04446) — PDF didn't extract; try `author.py brief` or find HTML version
- [Congress.gov CRS R48762](https://www.congress.gov/crs-product/R48762) — blocked fetch (403); open manually
- [Lexology article](https://www.lexology.com/library/detail.aspx?g=1a1ac8a4-e370-4de9-ab18-992f23bf23c0) — blocked fetch (403); Lexology generally resists scraping
