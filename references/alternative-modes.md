# Alternative & Hidden Cost-Effective Travel Modes (Methodology Reference)

Beyond the standard four (`direct flight`, `high-speed rail`, `regular train`, `traditional bus station`), apply the distance-tier routing framework below and probe every relevant alternative tier dynamically using live data. Treat all listed platforms and patterns as discovery hints—**never hardcode fares, train numbers, flight numbers, or expired promo dates from memory**.

## 0. Distance-Tier Routing Engine & Override Rules

Use approximate straight-line/road distance to prioritize candidate modes—never treat thresholds as rigid hard cutoffs:

| Distance Tier | Transfer Budget | Primary Mode Priority | Critical Overrides / Failure Cases |
| :--- | :---: | :--- | :--- |
| **`< 200 km`** (metro/intercity) | `<= 1–2` | Cross-city metro/bus, `C/S` suburban rail, regular hard seat, carpool | Water/strait crossings → **ferry / ro-pax** |
| **`200–500 km`** (intra/neighbor province) | `<= 2` | **App-based station-bus promo tiers**, carpool, HSR/intercity, regular train | Statutory holidays jam highways → **favor rail**; `2+` travelers → check repositioning rental |
| **`500–1,000 km`** (mid-haul inter-provincial) | `<= 2` | **Overnight regular train + directional-station through-bus**, split HSR | **Domestic fuel-surcharge distance cliff** (verify current threshold & rates live). Flights rarely beat rail+bus unless crossing terrain barriers or hitting extreme promos |
| **`1,000–1,600 km`** (major inter-provincial) | `<= 3` | Dual track: ① **Overnight sleeper** (with lodging offset) / seat-share carpool; ② **Springboard / 1-stop low-fare flight + regular-train tail** | `2–5` travelers → test **repositioning EV/car rental**; peak seasons invert flights vs. fixed/capped rail |
| **`> 1,600 km`** (cross-country) | `<= 3–4` | **Origin airport cluster × destination low-fare springboard cluster + 1-stop flights + regular-train tail**, overnight HSR sleeper (`D9xx`), extreme-budget hard seat | Coastal/strait corridors → **overnight ro-pax ferry** |

### Springboard Airport Profitability Inequality (Keep Radius Flexible)

Accept a nearby springboard airport **only when**:

`(P_direct_flight - P_springboard_flight) > P_ground_tail + delta_tax_or_baggage + alpha * delta_T`

- Along flat, frequent rail corridors, even **`300–400 km`** springboards can win if the tail rail ticket is cheap and fast.
- In mountainous or poor-rail regions, even a short-distance airport requiring an expensive taxi can erase airfare savings.
- Always scan the **origin airport cluster** (including `~2h`-rail non-capital passenger secondary airports, excluding cargo-only hubs) alongside the destination cluster.

### Three Reversal Triggers to Check Every Time

1. **Group size (`passengers >= 2`)**: Shared rides, taxis, and repositioning EVs/rentals divide fixed road costs and often beat per-person rail/air fares over short-to-long driving distances.
2. **Luggage (`20-inch` carry-on or winter coats)**: LCC add-on baggage fees can flip an apparently cheap flight into a negative optimization.
3. **Seasonality inversion**: Off-peak midweek flights often dip below HSR; peak holidays inflate airfares sharply while rail sleepers remain more predictable.

## 1. App-Based Intercity / Custom Buses (站点巴士 / 定制客运小程序)

Modern custom buses pick up and drop off at **subway exits, business districts, universities, scenic gates, and highway exits**, and frequently run tiered pricing (**early-bird, off-peak, night-bus, and new-user promos**).

- **National / Aggregator Platforms**: `滴滴出行（站点巴士）`, `高德地图` (regional compliant coach/networked-passenger aggregators), `巴士管家 (Bus365)`, `携程/同程汽车票`, `巴巴快巴`, `铁路 12306` (selected custom-coach links), `帮邦行`.
- **Regional Mini-Programs (Dynamic Discovery)**: Search WeChat/Alipay mini-programs using `<province/city> 定制客运 / 城际巴士 / 交运 / 站点巴士` (common regional brands vary by province—e.g., `嘟嘟城际巴士`, `粤运悦行`, `深巴出行`, `京津冀定制快巴`, `团子出行`, `云南交运`, `丽交出行生活`, `便民快巴`). Do **not** assume coverage is limited to those names.
- **Chord-Cutting Use Case**: When rail loops around a provincial capital, check whether an app-based custom bus connects the nearest mainline rail station straight to B or its scenic/downtown area.
- **Dual-Tier Pricing Rule**: Always capture **both** the lowest promo/advance-purchase tier **and** the regular/walk-up/peak tier with their exact conditions—never collapse them into one average.
- **Ultra-Long-Haul Sleeper Coaches (Extreme Peak Backup)**: On sold-out holiday corridors, long-distance direct sleeper/semi-sleeper coaches occasionally appear. Treat strictly as a last-resort backup and verify operating license, fixed total fare, boarding stops, and real duration.

## 2. Shared Rides & Carpools (共享顺风车 / 同路人拼车)

- **Platforms**: `滴滴顺风车`, `哈啰顺风车`, `嘀嗒出行`, `高德顺风车`.
- **When It Wins**: Mid-distance corridors, weak rail coverage, bulky luggage, or **2–4 travelers splitting cost**.
- **Hidden Costs to Verify**: Seat-share (`拼座`) vs. private (`独享`), highway toll split (`高速费另付`), holiday surge/tipping fees, luggage limits, and pickup radius.

## 3. One-Way Car Rental & Repositioning Vehicles (顺风租车 / 特价调车)

- **Platforms**: `一嗨租车`, `神州租车` (repositioning specials), `哈啰租车`.
- **When It Wins**: **Groups of 2–5** or **off-season one-way routes** aligned with fleet repositioning demand.
- **Full-Chain Cost Formula**: `(rental + insurance + prep fee + drop-off fee + fuel/EV charging + highway tolls) / passengers`.
- **Cost Controls**: Favor **EV/PHEV** when charging is reliable; refuel right before return and keep the receipt; verify statutory-holiday toll exemptions for eligible small passenger cars.

## 4. Rail Optimization Mechanics (铁路进阶玩法)

- **Air–Rail Intermodal (`12306 空铁联运`)**: Check bundled flight + train subsidies, baggage transfer rules, and transit hotel perks.
- **Dynamic Fare Timing (`浮动折扣`)**: Compare off-peak weekdays and early/late departures against peak mainline trains.
- **Passes & Concessions**: Check `计次票 / 定期票` for repeat commuters, `铁路畅行` points (`兑` trains), senior discounts (`敬` trains), and eligible student discounts.
- **Public-Welfare Slow Trains (`公益性慢火车`)**: `6xxx / 7xxx / 8xxx` routes serve mountainous and rural corridors at very low base fares.
- **Detour Chord-Cutting, Splits & Inventory Reality**:
  - Use official 12306 `中转换乘` and full waitlist combos (`接受新增列车`); never buy third-party speed-up packs (`加速包`).
  - When direct rail takes a **U/V-shaped detour**, test cutting the chord at an intermediate hub + road/station-bus tail.
  - Spot-check **adjacent-hub split tickets** and rare off-peak overnight EMU promos when relevant, strictly marking them volatile and penalizing **remote suburban stations** (extra taxi/time cost).
  - When combining regular trains with HSR, **prioritize shared-station hubs** where both tiers share one terminal instead of defaulting to a city with separate old/new stations that force a cross-city transfer.
  - On **`>20h` off-peak rail journeys**, optionally consider a **day-seat / night-sleeper split (`日座夜卧`)** (especially when paired with loyalty points); during peak seasons or when the spread is small, prefer a single through-sleeper ticket.
  - Validate train prefixes against active rail standards (`G/D/C/Z/T/K/S` and numeric public-welfare slow trains)—reject stale or non-existent prefixes scraped from secondary web snippets.
  - Flag **ultra-cheap overnight hard seats** on high-demand corridors that routinely sell out to **standing-only (`无座`)**, and warn on severe fatigue for **`>30h` continuous hard seats**.

## 5. Aviation & Low-Cost Carrier (LCC) Mechanics (民航进阶与廉航避坑)

- **Multi-Airport Cluster Search**: Scan both origin and destination clusters, **plus non-capital passenger secondary airports within ~2h rail** (exclude cargo-only hubs). In `stopover` mode, also test cheap regular rail to a neighboring province's low-fare departure airport (flag extra stay/food costs).
- **1-Stop En-Route Low-Fare Flights (`经停航班低折舱`)**: Do not restrict searches to nonstop flights—1-stop through flights occasionally release deep discount buckets with single-leg taxation (watch longer block times and thin inventory). Always distinguish **single-ticket through/1-stop** from **two separate tickets** (which trigger double airport taxes).
- **Dual-Rail Tail Pairing & Backup Mainline Stations**: After landing at any springboard airport, compare **both** HSR/intercity and regular K/T/Z hard seats for the tail leg. If a small airport's nearest rail station ends service early, also check road transfer to the **nearest mainline city station**.
- **First/Last-Transit Operating-Hours Check (`早班/红眼接驳盲区`)**: Whenever a flight departs `< 08:30` or arrives `> 22:30` (or rail arrives late at night), **verify actual first/last public transit times**—if unreachable, replace daytime metro fares with a **night taxi (real road distance) or airport/station hotel night**.
- **Stopover Dual-Pacing (`顺路多打卡一城`)**: For leisure trips (`allow_stopover: true`), offer both a tight same-evening tail connection and a relaxed next-day sightseeing tail so the evaluator doesn't auto-prune valuable stopovers.
- **7-Point Audit for Social-Media Bare-Fare Claims**:
  1. Missing **airport construction fee + current-month fuel surcharge** (or double taxes on split tickets).
  2. Understated **airport-to-rail road-distance taxi fare**.
  3. Missing **LCC checked-baggage fees**.
  4. **Outdated, re-numbered, or invalid trains/flights** (always verify live on 12306 / airline apps; reject stale prefixes).
  5. **Destination bait-and-switch** (quoting only to an intermediate hub or city station without the final leg to B or the scenic gate), plus hidden `经停` stops.
  6. **Seat-class swap on overnight EMUs** (quoting a `2nd-class seat` price as a "sleeper" fare).
  7. **Asymmetric return fares** (ultra-cheap outbound masking expensive peak/plateau returns).
- **LCC Baggage Trap**: Typical low-cost base fares allow only **1 small soft personal item** (commonly around `20×30×40 cm / 7 kg`—verify carrier policy live). Standard 20-inch carry-ons and **bulky winter coats for cold-climate trips** frequently incur steep gate fees. Pre-buy checked bags online in one shot, uncheck bundled add-ons, and compare **`LCC + baggage` directly against full-service nonstop flights**.
- **Airline Member Days, Cards & Flight Passes (`单次卡 / 次卡 / 随心飞 / 盲盒`)**: Always check official airline apps/live-streams for promo cards and passes. List them separately as **quota-limited promo-card tiers**—explicitly verify tax exclusion, advance-redemption deadlines, blackout dates, thin seat inventory, zero checked baggage, and return-leg price before recommending.
- **Current Tax Verification**: Always verify the **currently effective monthly domestic fuel-surcharge table** and airport construction fee before scoring any flight.
- **Physiological & Altitude Risk Costs**: For **high-altitude destinations**, direct flights can trigger hidden acclimatization costs (lost first day, oxygen/clinic fees, or forced upgrade to oxygen-supplied hotels); weigh gradual-ascent oxygen-equipped trains alongside airfare totals.

## 6. Cross-City / Cross-Province Transit & Suburban Rail

Dynamically check map apps (`高德 / 百度`) for **newly opened cross-province metros, `C/S` suburban rail lines, and cross-city feeder buses** connecting A's or B's metropolitan circle—network expansions occur frequently, so never rely on a static list of lines.

## 7. Ferries, Overnight Ro-Pax Ships & Train Ferries

Combines **cross-water transport + 1 night of lodging** (often cheaper and more direct than long overland detours):

- **Where to Check**: Major coastal/strait corridors (e.g., Bohai Bay, Beibu Gulf, Qiongzhou Strait) and urban commuter river ferries.
- **Hidden Discounts & Transfer Rules to Verify Every Time**:
  - **Linked rail+ferry discounts** (e.g., `12306 汽车·船票` intermodal bundles when holding qualifying recent train tickets).
  - **Offline ticket-window promotions** (e.g., weekend or round-trip discounts on non-seat berths that may not appear on online OTAs).
  - **Exact free port-shuttle pickup/drop-off station** (ports frequently link to only one specific city railway station—verify station name and shuttle hours so travelers don't book the wrong North/South/East/West station).
- **Gotcha**: Beware unrealistically low viral "ferry fare" claims; account for winter fog/wind or typhoon cancellation risks, pack food/water/seasickness meds, and pick lower/midship berths if sensitive to swell.

## 8. Overnight Lodging Offset ("Time-Folding" Model)

Overnight sleeper trains, night coaches, and overnight ro-pax ferries can replace a paid night of hotel/hostel lodging.
- Pass `lodging_saving_cny` (conservative estimate, explicitly labeled as an assumption) into `evaluate_routes.py` so the script evaluates `effective_price_cny = max(0, total_price_cny - lodging_saving_cny)`.
- **Only apply the offset when the departure and arrival genuinely replace a night of paid lodging** (typically departing in the evening and arriving the next morning).

## 9. Compliance & Safety Red Lines

- Use licensed carriers and verifiable platforms only; **reject unlicensed `黑车`**.
- Flag social-media ultra-low-fare posts for hidden transfers, taxes, baggage fees, or midnight surcharges.
- Never recommend risky `"买短补长"` (short-ticket overrun) on peak travel days where rail staff may enforce disembarkation.
