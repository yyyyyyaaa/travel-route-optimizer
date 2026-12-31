---
name: travel-route-optimizer
description: Plan and automatically compare multi-modal A-to-B travel routes across flights (including LCC hidden fees, passes, & air-rail intermodal), high-speed/regular/public-welfare slow trains, traditional and app-based custom/station buses, carpools, one-way repositioning car rentals, cross-city transit/metros, overnight ro-pax ferries, and last-mile connections. Use when the user asks for the most cost-effective route between two places, wants to uncover budget alternatives beyond standard options, or needs full-chain time-vs-money comparison without negative optimization.
---

# Travel Route Optimizer

Find the most cost-effective A-to-B travel route across **all** viable transport tiers using real-time verification and strict anti-negative-optimization rules. Treat every route as live data—never rely on memorized fares, train numbers, or route recipes.

## When to Use

- The user asks for the cheapest, fastest, or best-value route from Point A to Point B (solo or multi-passenger).
- The user wants to compare flights, rail, traditional coaches, app-based station buses (`站点巴士 / 定制客运`), carpools, repositioning rentals, cross-city buses/metros, or ferries.
- The user wants budget transfer strategies (air-rail intermodal, overnight sleepers, corridor pass-through drop-offs, chord-cutting hubs, neighboring/secondary airports) and wants to verify whether they truly save money and time.
- The user wants a structured comparison with verifiable booking sources and transparent hidden-cost accounting.

## Steps

### 1. Clarify Inputs, Group Size, and Time Value

Identify origin (A), destination (B), travel date/season, **passenger count** (`passengers`, default `1`—critical for carpools/rentals/taxis), luggage (critical for LCC baggage fees, especially cold-climate winter trips), **trip mode** (`rush` point-to-point vs. `stopover` leisure allowing a bonus intermediate city), and preference profile (default balanced `alpha = 30` CNY/hour):

- Budget-first (student / tight budget): `alpha = 15` CNY/hour
- Balanced (general traveler): `alpha = 30` CNY/hour
- Time-sensitive (business / short trip): `alpha = 80` CNY/hour

### 2. Map A–B Geometry, Corridor, and Directional Hubs First

Before searching tickets, locate A and B on a map instead of relying blindly on administrative hierarchy (e.g., assuming a township can only be reached via its parent county/city):

- **Establish distance and corridor**: Check approximate straight-line and road distance, and trace the A-to-B corridor across provinces, highways, coastlines, waterways, and rail lines (always check for newly opened rail, metro, or bridge links).
- **Flag corridor/border pass-through towns & rail detours**:
  - If B lies along the highway corridor between a major hub and a farther county seat (especially provincial border towns), treat B as a potential **drop-off point on a through-bus** rather than a dead-end requiring backtracking.
  - Whenever direct rail makes a **U/V-shaped detour** (e.g., looping through a distant provincial capital), flag the **chord-cutting rail hub** closest to B as a candidate to pair with a direct cross-provincial custom/station bus or road transfer.
- **Identify directional hubs, airports, and ports**:
  - List nearby major rail/air hubs and ferry ports (for coastal/strait corridors).
  - Include neighboring low-fare airports AND **non-capital passenger secondary airports within ~2h rail** of A or B (exclude cargo-only hubs).
  - Identify **direction-specific long-distance bus terminals**—never assume the bus station next to the train station handles cross-provincial or corridor routes.
- **Set transfer budget and primary mode track by distance** (see `references/alternative-modes.md` §0 for full override rules):
  - `< 200 km`: `<= 1–2` transfers — cross-city metro/bus, suburban `C/S` rail, regular hard seat, carpool (ferries for cross-water).
  - `200–500 km`: `<= 2` transfers — app-based station-bus promo tiers, carpool, HSR/intercity, regular rail (prefer rail during statutory holiday traffic peaks).
  - `500–1,000 km`: `<= 2` transfers — overnight regular train + directional-station through-bus, split HSR. Watch the **domestic fuel-surcharge distance threshold** (verify the current threshold and rates live—flights rarely win inside this band unless crossing major terrain barriers or hitting extreme promos).
  - `1,000–1,600 km`: `<= 3` transfers — dual track: ① overnight sleeper (with lodging offset) / seat-share carpool; ② springboard / 1-stop discount flight + regular-train tail. For 2–5 travelers, always test repositioning EV/car rental.
  - `> 1,600 km`: `<= 3–4` transfers — origin airport cluster × destination low-fare springboard cluster + 1-stop discount flights + regular-train tail, overnight HSR sleeper (`D9xx`), or extreme-budget hard seat (ro-pax ferries for coastal/strait corridors).
  - **Springboard profitability inequality** (accept a springboard airport only if true): `P_direct_flight - P_springboard_flight > P_ground_tail + delta_tax_or_baggage + alpha * delta_T` (effective radius depends on tail rail cost and time, not a fixed kilometer cap).

### 3. Build Multi-Modal Candidates Across 6 Tiers

Consult `references/data-sources.md` for live search patterns/buffers and `references/alternative-modes.md` for alternative transport mechanics:

1. **Direct baseline**: Most straightforward direct flight, HSR, regular train, or coach. Used as the benchmark for anti-negative-optimization checks.
2. **App-based custom / station buses (`站点巴士 / 定制客运`)**: Search national aggregators and **region-specific operator mini-programs dynamically for A and B's provinces**. **Always record the lowest promo/off-peak/early-bird tier separately from regular fares**—never flatten them into a single station average.
3. **Through-bus / corridor drop-off & chord-cutting station buses**:
   - For townships/small counties, query **`<hub's directional bus station> -> <parent or farther county seat along the corridor>`** and verify whether it passes through B (`途经 / 经过`). Confirm drop-off rules before boarding.
   - For detoured rail corridors, test **`<origin> -> <chord-cutting rail station> + cross-provincial station bus direct to B or target scenic area`**.
4. **Trunk + branch / intermodal combos**:
   - For long-haul trips (`> 1,000 km`), scan the full matrix of **origin airport cluster (including ~2h-rail non-capital passenger secondary airports) × destination low-fare springboard cluster**, **1-stop en-route flights (`经停航班`)** (which often release deep discount buckets missed by direct-only searches), and **airline single-use/seasonal flight passes (`单次卡 / 次卡 / 随心飞`)** (list separately as quota-limited promo-card tiers with tax/advance-booking/baggage limits clearly stated).
   - For `stopover` mode or wide fare gaps, also test **cheap regular-rail links to a neighboring province's low-fare departure airport** (flag extra stopover food/lodging costs).
   - After landing at any springboard airport, **always compare both HSR/intercity rail AND regular-train hard seats (`普速硬座`)** for the final rail leg. If a small airport's nearest rail station has sparse late trains, check the **nearest mainline city rail station**.
   - On short/mid-haul rail, optionally spot-check **adjacent-hub split tickets** or rare off-peak overnight EMU promos—mark strictly as volatile/low-frequency and penalize remote suburban stations.
   - Include **`12306 空铁联运`** bundles, overnight regular trains + short HSR/bus (**prefer shared-station hubs** where regular and high-speed trains use the same terminal to eliminate cross-station transfers), **hybrid day-seat / night-sleeper splits (`日座夜卧`)** on `>20h` off-peak rail, and **iron–sea (`铁海联运`)** or **train-ferry** links.
5. **Alternative & sharing modes**:
   - **Carpools / Hitch rides (`顺风车`)**: compare seat-share vs. private + toll split.
   - **One-way / repositioning car rentals (`顺风租车 / 特价调车`)**: strong for 2–5 travelers or off-season repositioning routes.
   - **Cross-city/province buses, metros, suburban rail (`C/S` lines), and public-welfare slow trains (`6xxx/7xxx/8xxx`)**.
   - **Overnight ro-pax ferries (`客滚船`)** on coastal/strait corridors: check **offline ticket-window promos**, **rail+ferry linked discounts**, and **exact designated stations for free port shuttles**.
6. **Last-mile connections**: Subway, city bus to a directional bus terminal, airport shuttle, taxi, rural bus, or local shared ride.

### 4. Enforce Full-Chain & Lifestyle Accounting

Never compare bare ticket prices alone. For every candidate route, include:

- **Live taxes & hidden fees**: Domestic airport construction fee + **current effective monthly fuel surcharge** (always verify live; watch double-taxation on non-interline two-ticket flights), **LCC checked-baggage fees**, **actual road-distance taxi/transfer fares** (verify on maps instead of trusting quoted figures), carpool/rental tolls + fuel/EV charging + drop-off fee, and last-mile costs.
- **First/last-transit operating-hours check (`首末班可达性校验`)**: Pass `depart_time` / `arrive_time` (`HH:MM`) into `evaluate_routes.py`. For early-morning flights (`< 08:30`) or late-night flight/rail arrivals (`> 22:30`, especially at remote stations), **never assume daytime metro/bus fares**—verify operating hours first, or replace with a night taxi or terminal-area lodging cost.
- **Hidden time**: Check-in/security buffer (flight: +120 min; ferry: +60 min; rail: +30 min; rental pickup/return: +30 min; bus: +20 min; station bus/carpool: +15–20 min), transfer wait time, cross-station transit time, and last-mile travel time.
- **Per-person split**: For shared vehicles (rental, private carpool, taxi), mark `"shared_cost": true` so costs divide across `passengers`.
- **Overnight lodging offset (`lodging_saving_cny`)**: If an overnight sleeper train, night coach, or overnight ferry genuinely replaces a paid night of accommodation, record a conservative hotel/hostel saving (explicitly labeled as an assumption) so the evaluator uses `effective_price_cny`.
- **Source, physiological & condition tag**: Mark whether each price is live-verified, a quota-limited promo/pass tier (with conditions), or an estimated range. For **high-altitude destinations**, explicitly note potential **altitude-sickness risk costs** of direct flights vs. gradual-ascent oxygen-equipped trains; for **`>30h` continuous hard seats**, flag severe fatigue risk and show the net-cost sleeper alternative. For **closed major scenic areas**, distinguish the city hub from the park gate and note mandatory park-shuttle transfers.

### 5. Run Anti-Negative-Optimization Evaluation & High-Transfer Audit

Use `scripts/evaluate_routes.py` via Python execution to score all candidates objectively (pass `distance_km`, `passengers`, optional `stopover_mode`, and leg `depart_time`/`arrive_time`):

1. Compute full-chain `total_price_cny`, `effective_price_cny` (after lodging offset), door-to-door hours (`T`), wait hours, transfer count, `off_hours_warnings`, and generalized cost (`C = effective_price + alpha * T + transfer_penalty`). Transfers beyond the distance-based limit incur an escalating extra penalty.
2. **Audit fragmented routes before trusting them**: If any low-cost candidate exceeds the recommended transfer budget (or chains multiple short-haul buses/rural legs), run a reverse check for a **single direct coach, custom station bus, corridor through-bus, or chord-cutting bus**.
3. **Prune negative optimizations**: Reject any transfer route strictly dominated by the direct baseline (`effective_price >= effective_price_direct` and `T >= T_direct`), or exceeding the max single-transfer wait threshold (default 3.0 hours) without saving at least 150 CNY—**unless `stopover_mode: true` or route-level `allow_stopover: true` is set** for intentional bonus-city stays.
4. Extract the Pareto frontier and select up to three non-dominated recommendations: **Cheapest (最省钱)**, **Fastest (最省时)**, and **Best Value (综合性价比最高)**.

### 6. Present the Comparison Report

Output a concise, decision-ready report in the user's language containing **only** these three sections (keep anti-negative-optimization pruning, trade-off math, and LCC baggage sensitivity checks internal to Steps 4–5—**do NOT output a "Trade-off Summary" section or a "Pruned Negative-Optimization Notes" section**):

1. **Corridor & Mode Coverage Summary**: 2–3 lines noting distance, key corridor/border/detour geometry, newly opened links (if any), and which alternative tiers were checked.
2. **Top Recommendations Table**: Option Type, Full Route Chain (all legs), Total Door-to-Door Cost (and Effective Net Cost if lodging offset applies), Total Door-to-Door Time (with buffers/waits), Transfers/Wait Time (plus any high-transfer or off-hours warning), and Generalized Cost Score.
3. **Verification, Promo Conditions & Red Lines**: Exact platforms/mini-programs and keywords to verify live, flagged promo/pass tiers vs. peak prices, estimated/en-route drop-off/stockout/non-standard legs, and compliance warnings (reject unlicensed `黑车`).

## Gotchas

- **Verify everything live—never memorize routes**: Train numbers, flight routes, promo tiers, ferry discounts, and monthly fuel surcharges change frequently; treat examples as search patterns, never as answers.
- **Do not flatten station-bus promo tiers into station averages**: An off-peak promo fare can completely overturn a regular-fare ranking—list the low tier and its conditions separately.
- **Do not plan by administrative hierarchy alone**: Always check map geometry first—border townships often connect faster via neighboring hubs, and detoured rail often loses to a chord-cutting hub + station bus.
- **Do not treat zero search hits for `<hub> -> <township>` as "no bus exists"**: Always fall back to `<hub's directional bus station> -> <farther county seat along the corridor>`.
- **Do not ignore directional bus terminals**: The bus station beside a train station often serves only short-haul routes; locate the terminal dedicated to B's compass direction.
- **Do not output high-transfer spaghetti for short/medium distances**: Stitching 4+ legs across a single regional corridor signals a missed through-bus or custom station bus.
- **Audit social-media bare-fare posts with the 7-point check**: ① omitted airport construction + current-month fuel surcharge, ② understated airport-to-rail road-distance taxi fare, ③ omitted LCC checked-baggage fee, ④ outdated/re-numbered/invalid train numbers (accept only active prefixes `G/D/C/Z/T/K/S` and numeric slow trains), ⑤ destination bait-and-switch (stopping short of B or the scenic gate), ⑥ **seat-class swap on overnight EMUs** (quoting 2nd-class seats as "sleeper" fares), and ⑦ **asymmetric return fares** (cheap outbound hiding expensive return). Always rebuild the true tax-included full-chain total to B.
- **Do not confuse flight passes with unlimited cheap seats**: Single-use/seasonal cards cover base fare only—taxes, advance redemption windows, scarce flight inventory, and zero checked baggage still apply.
- **Do not assume daytime metro fares for early-morning or red-eye legs**: Verify first/last transit hours for flights `< 08:30` or arrivals `> 22:30` and substitute night taxi or lodging costs when unreachable.
- **Do not ignore backup mainline stations for small airports**: If a small airport's adjacent rail station ends service early, check transfer to the nearest mainline city station.
- **Do not pair springboard airports with HSR only**: Always compare parallel regular-train hard seats (`普速硬座`) for the tail leg.
- **Do not miss LCC baggage traps (especially winter cold-climate trips)**: Typical low-cost base fares limit carry-ons to a small personal soft bag; heavy winter coats easily trigger gate-check penalties—compare `LCC + checked bag` vs. full-service flights.
- **Do not treat ultra-cheap night-train hard seats as guaranteed inventory**: High-demand overnight hard seats frequently sell out to standing-only (`无座`)—flag waitlist risk.
- **Do not kill stopover value in leisure mode**: Enable `stopover_mode` / `allow_stopover` when the traveler welcomes visiting an intermediate city.
- **Do not blindly discard overnight sleepers or ignore group size**: Apply `lodging_saving_cny` honestly when a real hotel night is saved, and divide shared-vehicle costs across `passengers`.
- Keep final recommendations to at most 3 non-dominated options (plus brief notable flat-price/comfort notes if helpful).

## Maintenance Rules (Prevent Overfitting)

When updating or expanding this skill (or its `references/` files) after new route evaluations or field learning:

- **Abstract the method, never the itinerary**: Only add reusable thinking frameworks, search operators, verification checklists, or failure-mode patterns.
- **Zero hardcoded live route data**: Do **not** commit specific train numbers, flight numbers, airport-pair anecdotes, station-to-station fares, ticket-window promo percentages, promo expiration dates, or monthly fuel-surcharge amounts into the skill files.
- **Use placeholders for dynamic entities**: Express templates with generic slots such as `<origin hub>`, `<directional bus terminal>`, `<chord-cutting rail hub>`, `<low-fare springboard airport>`, and `<current effective tax/surcharge>`.
- **Treat platform lists as non-exhaustive discovery hints**: Always instruct live discovery by province/corridor rather than locking searches to a fixed list of operators or mini-programs.
- **Keep case studies out of the skill directory**: Store evaluated route logs, screenshots, and regression JSONs in external/scratch directories so they never pollute agent context or encourage answer copying.
- **Audit before saving**: Scan edited skill files for stale years/dates, concrete route fares, or specific train/flight IDs before finalizing any update.

