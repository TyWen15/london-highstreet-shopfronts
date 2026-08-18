# HVCI zero-shot agreement report

- Model: `claude-sonnet-5`
- Prompt sha256 (first 16): `5b930f6b19e504f6`
- Units with a parsed prediction: **308**
- Units matched to a human code: **308**
- Ground truth: **as originally coded (pre-correction)**

The right-hand benchmark is the coder's own test-retest agreement, not a ceiling: it measures self-consistency rather than correctness, and a model can exceed it. C6 is ordinal, so its coefficient and its benchmark are both linearly weighted; the unweighted value is given in brackets for comparison.

## Headline

| Variable | n | Agreement | Model kappa | Coder's own test-retest | ratio | PABAK | Macro-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| C1 occupancy | 308 | 93.2% | **0.785** | 0.810 | 0.97 | 0.864 | 0.473 |
| C2 category | 308 | 78.6% | **0.765** | 0.691 | 1.11 | 0.571 | 0.730 |
| C3 ownership | 308 | 82.8% | **0.488** | 0.672 | 0.73 | 0.656 | 0.550 |
| C6 condition (weighted; unweighted 0.275) | 308 | 59.1% | **0.378** | 0.823 | 0.46 | 0.182 | 0.507 |
| C2 collapsed (6 groups) | 303 | 84.5% | **0.810** | - | - | 0.690 | 0.705 |

## C1 occupancy

Confusion matrix — rows are the human code, columns the model.

| human \ model | 1 | 2 | 3 | 4 | 9 | total |
|---|---|---|---|---|---|---|
| **1** | **242** | . | 3 | 1 | . | 246 |
| **2** | . | **2** | . | 2 | . | 4 |
| **3** | 1 | 1 | . | . | . | 2 |
| **4** | 7 | . | . | **43** | . | 50 |
| **9** | 4 | 1 | 1 | . | . | 6 |

| Class | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 | 246 | 254 | 0.95 | 0.98 | 0.97 |
| 2 | 4 | 4 | 0.50 | 0.50 | 0.50 |
| 3 | 2 | 4 | 0.00 | 0.00 | 0.00 |
| 4 | 50 | 46 | 0.93 | 0.86 | 0.90 |
| 9 | 6 | 0 | 0.00 | 0.00 | 0.00 |

Most frequent disagreements: human 4 -> model 1 (7), human 9 -> model 1 (4), human 1 -> model 3 (3), human 2 -> model 4 (2), human 9 -> model 2 (1)

## C2 category

Confusion matrix — rows are the human code, columns the model.

| human \ model | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 99 | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **01** | **39** | . | 1 | . | . | . | . | . | 1 | 1 | . | 1 | . | . | . | . | 43 |
| **02** | 3 | **8** | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 11 |
| **03** | 1 | . | **14** | 1 | 1 | 1 | . | . | . | . | . | . | . | . | . | . | 18 |
| **04** | 1 | . | 1 | **15** | 2 | . | 1 | . | . | . | . | . | . | . | 1 | . | 21 |
| **05** | 1 | . | . | . | **28** | . | . | . | . | . | . | . | . | . | 1 | . | 30 |
| **06** | . | . | . | . | . | **8** | . | . | . | . | . | . | . | . | . | . | 8 |
| **07** | 1 | . | 1 | . | . | . | **28** | 2 | 1 | 3 | . | . | . | 1 | . | 1 | 38 |
| **08** | . | . | . | . | . | . | 5 | **19** | . | . | . | . | . | . | . | . | 24 |
| **09** | . | . | . | . | . | . | 2 | . | **27** | 2 | . | 1 | . | . | . | . | 32 |
| **10** | . | . | 1 | . | . | . | 4 | . | . | **11** | . | . | . | . | 3 | 1 | 20 |
| **11** | 1 | . | . | . | . | . | . | . | 3 | . | **14** | 1 | . | . | . | 1 | 20 |
| **12** | . | . | . | . | . | . | . | . | . | . | . | **7** | . | . | . | . | 7 |
| **13** | . | . | . | . | . | . | . | . | . | 1 | . | . | . | . | . | 1 | 2 |
| **14** | . | . | . | . | . | . | . | . | . | . | . | . | . | **3** | 1 | . | 4 |
| **15** | . | . | 1 | . | 1 | . | 1 | . | . | 1 | . | . | . | . | **16** | . | 20 |
| **99** | 1 | . | . | 1 | . | . | . | . | . | . | 2 | . | . | . | 1 | **5** | 10 |

| Class | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 01 | 43 | 48 | 0.81 | 0.91 | 0.86 |
| 02 | 11 | 8 | 1.00 | 0.73 | 0.84 |
| 03 | 18 | 19 | 0.74 | 0.78 | 0.76 |
| 04 | 21 | 17 | 0.88 | 0.71 | 0.79 |
| 05 | 30 | 32 | 0.88 | 0.93 | 0.90 |
| 06 | 8 | 9 | 0.89 | 1.00 | 0.94 |
| 07 | 38 | 41 | 0.68 | 0.74 | 0.71 |
| 08 | 24 | 21 | 0.90 | 0.79 | 0.84 |
| 09 | 32 | 32 | 0.84 | 0.84 | 0.84 |
| 10 | 20 | 19 | 0.58 | 0.55 | 0.56 |
| 11 | 20 | 16 | 0.88 | 0.70 | 0.78 |
| 12 | 7 | 10 | 0.70 | 1.00 | 0.82 |
| 13 | 2 | 0 | 0.00 | 0.00 | 0.00 |
| 14 | 4 | 4 | 0.75 | 0.75 | 0.75 |
| 15 | 20 | 23 | 0.70 | 0.80 | 0.74 |
| 99 | 10 | 9 | 0.56 | 0.50 | 0.53 |

Most frequent disagreements: human 08 -> model 07 (5), human 10 -> model 07 (4), human 07 -> model 10 (3), human 02 -> model 01 (3), human 11 -> model 09 (3)

## C3 ownership

Confusion matrix — rows are the human code, columns the model.

| human \ model | 1 | 2 | 3 | 9 | total |
|---|---|---|---|---|---|
| **1** | **227** | . | 3 | 7 | 237 |
| **2** | 11 | **18** | 8 | 1 | 38 |
| **3** | 18 | . | **1** | . | 19 |
| **9** | 5 | . | . | **9** | 14 |

| Class | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 | 237 | 261 | 0.87 | 0.96 | 0.91 |
| 2 | 38 | 18 | 1.00 | 0.47 | 0.64 |
| 3 | 19 | 12 | 0.08 | 0.05 | 0.06 |
| 9 | 14 | 17 | 0.53 | 0.64 | 0.58 |

Most frequent disagreements: human 3 -> model 1 (18), human 2 -> model 1 (11), human 2 -> model 3 (8), human 1 -> model 9 (7), human 9 -> model 1 (5)

## C6 condition

Confusion matrix — rows are the human code, columns the model.

| human \ model | 1 | 2 | 3 | total |
|---|---|---|---|---|
| **1** | **146** | 6 | 1 | 153 |
| **2** | 90 | **17** | 21 | 128 |
| **3** | 7 | 1 | **19** | 27 |

| Class | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 | 153 | 243 | 0.60 | 0.95 | 0.74 |
| 2 | 128 | 24 | 0.71 | 0.13 | 0.22 |
| 3 | 27 | 41 | 0.46 | 0.70 | 0.56 |

Most frequent disagreements: human 2 -> model 1 (90), human 2 -> model 3 (21), human 3 -> model 1 (7), human 1 -> model 2 (6), human 1 -> model 3 (1)

## Does the model know when it is wrong?

Agreement by the model's own stated confidence, pooled over the four variables.

| Stated confidence | Comparisons | Agreement |
|---|---:|---:|
| high | 932 | 81.9% |
| medium | 292 | 68.5% |
| low | 8 | 37.5% |

## Agreement by street

| Street | Units | C1 occupancy | C2 category | C3 ownership | C6 condition |
|---|---:|---:|---:|---:|---:|
| 01_bounces_road_edmonton | 40 | 90% | 78% | 82% | 62% |
| 02_hatch_lane_chingford | 31 | 100% | 77% | 74% | 61% |
| 03_oldhill_street_clapton | 29 | 93% | 62% | 93% | 66% |
| 04_francis_road_leyton | 46 | 89% | 72% | 85% | 67% |
| 05_ladbroke_grove | 38 | 100% | 84% | 68% | 71% |
| 06_commercial_road_limehouse | 51 | 92% | 86% | 88% | 65% |
| 07_camberwell_road | 39 | 90% | 79% | 85% | 38% |
| 08_beulah_road_thornton_heath | 34 | 94% | 85% | 85% | 38% |

## Unit-level disagreements

| Unit | Address | Variable | Human | Model | Model reasoning |
|---|---|---|---|---|---|
| BEU_003 | 57 beulah Rd | C1 occupancy | 9 | 2 | The interior visible through the glazing appears completely empty and dark with no stock or fittings, while the fascia s |
| BEU_003 | 57 beulah Rd | C2 category | 09 | 10 | The interior visible through the glazing appears completely empty and dark with no stock or fittings, while the fascia s |
| BEU_003 | 57 beulah Rd | C6 condition | 2 | 1 | The interior visible through the glazing appears completely empty and dark with no stock or fittings, while the fascia s |
| BEU_004 | 105A Parchmore Rd | C6 condition | 2 | 1 | The fascia reads 'PHARMACY' with a green cross logo, shutters are open, and interior displays are visible, indicating an |
| BEU_005 | 52-54 beulah Rd | C6 condition | 2 | 1 | Shop is open with 'OPEN' sign visible, fascia shows unique independent branding 'Beulah Corner Express' with lotto/paypo |
| BEU_006 | 61-69 beulah Rd | C2 category | 15 | 10 | Fascia reads 'J.&S.COMPANY' with wholesaler/retailer signage and glass display cases full of housewares/appliances, indi |
| BEU_006 | 61-69 beulah Rd | C6 condition | 2 | 1 | Fascia reads 'J.&S.COMPANY' with wholesaler/retailer signage and glass display cases full of housewares/appliances, indi |
| BEU_007 | 71 beulah Rd | C6 condition | 2 | 1 | The shopfront is open and trading with visible stock, staff-less counter, and signage reading 'B&K FOOD & WINE - BEERS W |
| BEU_009 | 75 beulah Rd | C6 condition | 2 | 1 | Fascia clearly reads 'Heritage Lettings - Estate Agents - Sales, Lettings, Mortgages' with staff visible inside and no v |
| BEU_010 | 77 beulah Rd | C6 condition | 2 | 1 | Fascia reads 'Better Taste Cuisine Bar Grill Restaurant' with food photos displayed and open signage, indicating an inde |
| BEU_011 | 115 beulah Rd | C6 condition | 2 | 1 | Shutter is down with 'UNITY BARBERS' branding intact on fascia and window, no to-let board, single-site independent bran |
| BEU_012 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'Restaurant Memories - Eat or Take Away' with lit interior and visible tables, indicating an independent tr |
| BEU_013 | 125A beulah Rd | C6 condition | 2 | 1 | The green shutter is down but the fascia clearly displays 'PUNTA CANA RESTAURANTE' branding with contact details, indica |
| BEU_014 | 120-122 beulah Rd | C6 condition | 2 | 1 | Fascia reads 'Seeds & Compost', 'Gardening D.I.Y. Hardware', 'Tools' with single-site branding, open sign visible, stock |
| BEU_016 | 98 beulah Rd | C6 condition | 1 | 3 | Shutter is down with intact fascia branding for 'Tax Returns Solutions' (tax/accounting services, professional services) |
| BEU_017 | 90 beulah Rd | C6 condition | 2 | 1 | The fascia clearly reads 'New Look Hair Salon' with hair imagery in windows, indicating an occupied, independently brand |
| BEU_018 | 86-88 beulah Rd | C3 ownership | 2 | 1 | The fascia clearly reads 'Thompson's PHARMACY' with an open, lit interior showing shelving and signage indicating active |
| BEU_019 | 84 beulah Rd | C6 condition | 3 | 1 | Fascia reads 'Organic Grocery & Wine' with open door, produce displayed outside, single-site branding, and no visible de |
| BEU_020 | (no visible address) | C6 condition | 2 | 1 | The fascia reads 'His Grace House - Evangelical Outreach - Reaching The Community - Equipping All' with a food bank tabl |
| BEU_021 | (no visible address) | C1 occupancy | 9 | 1 | The red fascia sign reads 'RIBA Chartered Architects / Kunis Environmental Design Limited', indicating an independent pr |
| BEU_021 | (no visible address) | C3 ownership | 9 | 1 | The red fascia sign reads 'RIBA Chartered Architects / Kunis Environmental Design Limited', indicating an independent pr |
| BEU_023 | (no visible address) | C6 condition | 2 | 1 | Shop is open with visible interior stock and signage reading 'ALL SORTS...OFF LICENCE, NEWS AGENT, DIY, HARDWARE' plus ' |
| BEU_024 | 68a beulah Rd | C2 category | 15 | 05 | Red shutters are down but the fascia clearly shows intact branding 'RICHIE - RICHIE'S PATTIE SHOP' with no to-let board, |
| BEU_024 | 68a beulah Rd | C6 condition | 2 | 1 | Red shutters are down but the fascia clearly shows intact branding 'RICHIE - RICHIE'S PATTIE SHOP' with no to-let board, |
| BEU_025 | (no visible address) | C2 category | 99 | 01 | A 'FREEHOLD FOR SALE' banner and an empty, stock-free interior indicate vacancy, while faint back-window text reading 'R |
| BEU_025 | (no visible address) | C6 condition | 3 | 2 | A 'FREEHOLD FOR SALE' banner and an empty, stock-free interior indicate vacancy, while faint back-window text reading 'R |
| BEU_027 | 62 beulah Rd | C3 ownership | 2 | 1 | Fascia signage reads 'Christ Apostolic Church - House of Glory Mission Intl' and 'CAC House of Glory Mission Int.', indi |
| BEU_027 | 62 beulah Rd | C6 condition | 2 | 1 | Fascia signage reads 'Christ Apostolic Church - House of Glory Mission Intl' and 'CAC House of Glory Mission Int.', indi |
| BEU_028 | 60A beulah Rd | C6 condition | 2 | 1 | Open door with visible customers/staff inside, fascia reads 'Mundo Lusitano - Cafe, Bar, Restaurant' with a menu banner  |
| BEU_030 | 56 beulah Rd | C3 ownership | 3 | 1 | Open shopfront with 'Pizza Time' and 'Southern Burgers' fascia signage, delivery mopeds with food-delivery boxes present |
| BEU_031 | 54 beulah Rd | C6 condition | 2 | 1 | Shutter is fully down but fascia branding for VSRI EXPRESS off licence/newsagent is intact with no to-let board, indicat |
| BEU_032 | 52 beulah Rd | C2 category | 09 | 10 | Shutter is down but 'Dreamline Glazing' branding is clearly visible on the fascia and shutter box with no to-let board,  |
| BEU_032 | 52 beulah Rd | C3 ownership | 3 | 1 | Shutter is down but 'Dreamline Glazing' branding is clearly visible on the fascia and shutter box with no to-let board,  |
| Bou_001 | (no visible address) | C1 occupancy | 3 | 2 | Two 'TO LET' boards are displayed in the windows confirming vacancy, while the fascia still reads 'FOOD & DRINK' indicat |
| Bou_002 | (no visible address) | C6 condition | 2 | 3 | Open door with 'Ali's Barber' fascia and barber pole logo indicate an operating independent barbershop, while the awning |
| Bou_003 | 31 bounces Rd | C3 ownership | 1 | 9 | Shutter is down but the fascia still displays intact 'FoundFirst' branding and 'Sale – Lettings – Management' wording wi |
| Bou_004 | (no visible address) | C2 category | 10 | 07 | Shop is open with stock and signage showing 'Appliance Sales & Repairs' under an independent single-site brand name (Car |
| Bou_005 | 35 bounces Rd | C6 condition | 2 | 1 | Shutter is down but fascia clearly shows 'QUALITY FOODS' and 'KOHN'S BAKERY' branding intact with no to-let sign, indica |
| Bou_008 | (no visible address) | C1 occupancy | 4 | 1 | Fascia reads 'Monali Off Licence - Newsagent' with stationery/grocery/toiletries signage, shutter partially open showing |
| Bou_009 | (no visible address) | C3 ownership | 9 | 1 | Shutter is down but the fascia still shows intact 'YAVRUVATAN SPOR FC' branding with no to-let board, indicating a close |
| Bou_009 | (no visible address) | C6 condition | 2 | 3 | Shutter is down but the fascia still shows intact 'YAVRUVATAN SPOR FC' branding with no to-let board, indicating a close |
| Bou_011 | (no visible address) | C1 occupancy | 9 | 3 |  |
| Bou_016 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'HAPPY GARDEN - CHINESE FOOD TO TAKE AWAY' with intact signage, single-site branding, and no visible defect |
| Bou_018 | 61 boucnes Rd | C6 condition | 2 | 3 | Fascia reads 'Bayleaf Indian Cuisine - Indian Take Away - Free Home Delivery' with single-site branding, while the shopf |
| Bou_021 | (no visible address) | C2 category | 07 | 10 | OPEN sign, illuminated 'CAR PAINTS' fascia advertising car/commercial paint and bodyshop supplies indicates an independe |
| Bou_021 | (no visible address) | C6 condition | 3 | 1 | OPEN sign, illuminated 'CAR PAINTS' fascia advertising car/commercial paint and bodyshop supplies indicates an independe |
| Bou_022 | 73 bounces Rd | C6 condition | 1 | 2 | Shutter is down but 'Red Butcher' branding and halal butcher signage remain intact on fascia with no to-let board, and s |
| Bou_024 | 81 bounces Rd | C2 category | 10 | 03 | The fascia displays lit lettering reading "CAFE" and "Restaurant"/"VALENTIN CAFE" with interior lighting visible, indica |
| Bou_024 | 81 bounces Rd | C6 condition | 2 | 1 | The fascia displays lit lettering reading "CAFE" and "Restaurant"/"VALENTIN CAFE" with interior lighting visible, indica |
| Bou_026 | (no visible address) | C3 ownership | 1 | 9 | Shutter is down but the fascia clearly displays 'PHOENIX FAMILY SUPPORT SERVICES' branding with a logo, indicating an oc |
| Bou_027 | 231-233 bounces Rd | C6 condition | 2 | 1 | Fascia reads 'SIRASA...MARKET' with 'OFF LICENCE OYSTER...INTERNATIONAL GROCERY' and visible stocked shelves/drink crate |
| Bou_028 | (no visible address) | C2 category | 03 | 01 | Fascia reads 'SIRASA MARKET - OFF LICENCE, OYSTER, INTERNATIONAL, GROCERY' with visible stocked shelving and drinks crat |
| Bou_028 | (no visible address) | C3 ownership | 2 | 1 | Fascia reads 'SIRASA MARKET - OFF LICENCE, OYSTER, INTERNATIONAL, GROCERY' with visible stocked shelving and drinks crat |
| Bou_028 | (no visible address) | C6 condition | 1 | 2 | Fascia reads 'SIRASA MARKET - OFF LICENCE, OYSTER, INTERNATIONAL, GROCERY' with visible stocked shelving and drinks crat |
| Bou_030 | 82 bounces Rd | C2 category | 08 | 07 | Fascia signage clearly reads 'Bounces Dental Surgery' with independent single-site branding, door appears open/in use, a |
| Bou_034 | (no visible address) | C2 category | 10 | 99 | The shop appears open with lights on and merchandise visible through the windows, but the fascia lacks legible branding  |
| Bou_034 | (no visible address) | C3 ownership | 1 | 9 | The shop appears open with lights on and merchandise visible through the windows, but the fascia lacks legible branding  |
| Bou_034 | (no visible address) | C6 condition | 2 | 1 | The shop appears open with lights on and merchandise visible through the windows, but the fascia lacks legible branding  |
| Bou_035 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'Taste di spice Caribbean Restaurant' with open door, lit interior, and posters displayed, indicating an in |
| Bou_036 | 56 bounces Rd | C6 condition | 2 | 3 | Fascia reads 'Off Licence & Newsagent Bounces Local' with visible interior stock, single-site branding suggests independ |
| Bou_037 | (no visible address) | C2 category | 07 | 08 | Shutter is down but fascia branding 'Pinar Ucar Beauty' with logo is intact and clearly visible, indicating an independe |
| Bou_039 | 40 bounces Rd | C1 occupancy | 1 | 3 | The shopfront shows exposed structural framing, missing glazing panels, boarding, and furniture/fixtures piled outside i |
| Bou_039 | 40 bounces Rd | C2 category | 13 | 99 | The shopfront shows exposed structural framing, missing glazing panels, boarding, and furniture/fixtures piled outside i |
| Bou_039 | 40 bounces Rd | C3 ownership | 1 | 9 | The shopfront shows exposed structural framing, missing glazing panels, boarding, and furniture/fixtures piled outside i |
| Bou_039 | 40 bounces Rd | C6 condition | 2 | 3 | The shopfront shows exposed structural framing, missing glazing panels, boarding, and furniture/fixtures piled outside i |
| Bou_040 | (no visible address) | C6 condition | 2 | 1 | Fascia clearly reads 'OGUI RESTAURANT - AUTHENTIC AFRICAN FOOD' with single-site branding and food photo displays, and t |
| Bou_041 | (no visible address) | C2 category | 14 | 15 | The 'DEV KARGO' fascia is lit and the glazed door is open with signage intact, but the business type (cargo/shipping rel |
| Bou_041 | (no visible address) | C3 ownership | 2 | 1 | The 'DEV KARGO' fascia is lit and the glazed door is open with signage intact, but the business type (cargo/shipping rel |
| CAM_001 | 226 camberwell Rd | C2 category | 11 | 12 | Open shop with 'Money Transfer', 'Pound Plus Store', and business centre signage indicates money transfer/services with  |
| CAM_001 | 226 camberwell Rd | C6 condition | 2 | 1 | Open shop with 'Money Transfer', 'Pound Plus Store', and business centre signage indicates money transfer/services with  |
| CAM_002 | 224 camberwell Rd | C1 occupancy | 4 | 1 | Fascia reads 'Margaret's Cakes of Distinction' with independent branding and no visible defects to the shopfront zone, s |
| CAM_002 | 224 camberwell Rd | C2 category | 04 | 15 | Fascia reads 'Margaret's Cakes of Distinction' with independent branding and no visible defects to the shopfront zone, s |
| CAM_002 | 224 camberwell Rd | C6 condition | 2 | 1 | Fascia reads 'Margaret's Cakes of Distinction' with independent branding and no visible defects to the shopfront zone, s |
| CAM_003 | 222A camberwell Rd | C1 occupancy | 4 | 1 | Fascia reads 'AMA Arthur Marcel Accountancy Ltd, Chartered Certified Accountants' with visible interior activity, indica |
| CAM_003 | 222A camberwell Rd | C6 condition | 2 | 1 | Fascia reads 'AMA Arthur Marcel Accountancy Ltd, Chartered Certified Accountants' with visible interior activity, indica |
| CAM_004 | 220 camberwell Rd | C6 condition | 2 | 1 | Shop is open with lit interior and stocked shelves showing groceries, off-licence products and food/drink signage under  |
| CAM_005 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'Hlikuss Hair' with a salon interior visible through clean intact glazing, indicating an independent hairdr |
| CAM_007 | (no visible address) | C3 ownership | 2 | 9 | A poster for 'Christ Apostolic Church' with active service times indicates current occupancy and religious/community use |
| CAM_008 | 179 camberwell Rd | C6 condition | 1 | 2 | Fascia reads 'Guido's Grill - Restaurante Parrilladas Al Carbon' with single-site branding and open interior, though the |
| CAM_010 | 175 camberwell Rd | C6 condition | 2 | 3 | Fascia reads 'Lashes & Brows' with services listed (lash extensions, brow shaping, waxing, tinting), shop appears open w |
| CAM_013 | (no visible address) | C3 ownership | 2 | 3 | The shop is open with visible trading activity, branded 'Costcutter' fascia indicating a symbol-group convenience chain, |
| CAM_013 | (no visible address) | C6 condition | 2 | 1 | The shop is open with visible trading activity, branded 'Costcutter' fascia indicating a symbol-group convenience chain, |
| CAM_014 | 167 camberwell Rd | C6 condition | 2 | 3 | Fascia reads 'Beauty BY KJ' with wigs, hair accessories and nail extensions signage and displayed mannequin heads indica |
| CAM_015 | 165 camberwell Rd | C6 condition | 3 | 1 | Fascia reads 'Cash Express - Cheques Cashed' with phone number intact and shutter down but no to-let sign, indicating a  |
| CAM_018 | (no visible address) | C3 ownership | 2 | 3 | The unit is a petrol forecourt with an attached SPAR-branded convenience shop, clearly trading with fuel pumps in use an |
| CAM_019 | 108-110 camberwell Rd | C3 ownership | 3 | 1 | Fascia reads 'Premier Learning - English, Maths, Science Tuition' with lit signage and interior visible, indicating an o |
| CAM_020 | (no visible address) | C6 condition | 2 | 3 | Shutter is down but the fascia clearly reads 'MERRIC BARBERS' with barber pole logo and phone number, indicating an occu |
| CAM_021 | (no visible address) | C6 condition | 2 | 1 | Fascia clearly reads 'TAGGS COFFEE CO.' with interior lit, stock visible through glazing, and outdoor seating set up, in |
| CAM_022 | (no visible address) | C6 condition | 2 | 3 | Shutter is down but 'Power Church International' branding and service times remain clearly visible on the fascia banner  |
| CAM_023 | (no visible address) | C2 category | 08 | 07 | Fascia reads 'MJ Beauty Lounge - Barber - Ladies Hair Dressing - Nail Designer - Eye Brows & Lashes' with lit interior a |
| CAM_023 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'MJ Beauty Lounge - Barber - Ladies Hair Dressing - Nail Designer - Eye Brows & Lashes' with lit interior a |
| CAM_025 | 136 camberwell Rd | C1 occupancy | 9 | 1 | The fascia shows only the company name 'Queensbray Ltd' and phone number with no indication of business type, while the  |
| CAM_025 | 136 camberwell Rd | C3 ownership | 9 | 1 | The fascia shows only the company name 'Queensbray Ltd' and phone number with no indication of business type, while the  |
| CAM_026 | 138-140 camberwell Rd | C6 condition | 3 | 1 | Shutter is down but fascia signage for 'All Nations Evangelical Church' with service times remains intact, indicating a  |
| CAM_027 | 142 camberwell Rd | C2 category | 09 | 07 | Shutter is down but 'BARBERS' fascia branding is intact with no to-let board, and the shopfront zone shows no structural |
| CAM_027 | 142 camberwell Rd | C6 condition | 3 | 1 | Shutter is down but 'BARBERS' fascia branding is intact with no to-let board, and the shopfront zone shows no structural |
| CAM_028 | 144 camberwell Rd | C2 category | 08 | 07 | Fascia shows 'TINA NAILS & BEAUTY' with hair/nail salon iconography and phone number, lit interior with salon signage vi |
| CAM_029 | (no visible address) | C1 occupancy | 4 | 1 | The fascia clearly reads 'Drug and Alcohol Service' with the 'Change Grow Live' branding visible, indicating an occupied |
| CAM_029 | (no visible address) | C6 condition | 3 | 1 | The fascia clearly reads 'Drug and Alcohol Service' with the 'Change Grow Live' branding visible, indicating an occupied |
| CAM_030 | 152 camberwell Rd | C6 condition | 2 | 1 | Fascia reads 'BLUSH NAILS & BEAUTY' with lit interior, service listings (Nails, Makeup, Eyelash, Eyebrows, Waxing) and p |
| CAM_031 | 154 camberwell Rd | C6 condition | 2 | 1 | The shop is open with a customer present, fascia reads 'Seehra Supermarket - Grocery, Off Licence, Oyster, Cards' indica |
| CAM_032 | (no visible address) | C6 condition | 2 | 1 | Shutter is down but fascia branding 'NURA NAJAH - Abaya, Hijabs, Perfume, Gifts' is intact with no to-let board, indicat |
| CAM_034 | (no visible address) | C2 category | 01 | 12 | Fascia shows 'Internet Café & Money Transfer' with Dahabshiil branding and Western Union/Ria signage, indicating an occu |
| CAM_034 | (no visible address) | C6 condition | 2 | 1 | Fascia shows 'Internet Café & Money Transfer' with Dahabshiil branding and Western Union/Ria signage, indicating an occu |
| CAM_035 | 162A camberwell Rd | C2 category | 08 | 07 | Fascia reads 'F&H Hair, Nails and Beauty Salon' with open sign lit and interior visible showing trading activity, single |
| CAM_035 | 162A camberwell Rd | C6 condition | 2 | 3 | Fascia reads 'F&H Hair, Nails and Beauty Salon' with open sign lit and interior visible showing trading activity, single |
| CAM_036 | 164 camberwell Rd | C6 condition | 2 | 1 | Fascia reads 'TENNESSEE FRIED CHICKEN' with an 'OPEN' sign visible inside a lit, clean shopfront, indicating an independ |
| CAM_038 | (no visible address) | C2 category | 13 | 10 | Fascia reads 'THE BIKE PROJECT' with bicycle logo and website, glazing intact and clean, indicating an occupied independ |
| CAM_038 | (no visible address) | C3 ownership | 2 | 1 | Fascia reads 'THE BIKE PROJECT' with bicycle logo and website, glazing intact and clean, indicating an occupied independ |
| CAM_039 | 188 camberwell_A_089 | C6 condition | 2 | 1 | Fascia clearly reads 'Camberwell Islamic Centre, Jamat-at-ul Islamiyya of Nigeria (UK)', an independent religious/commun |
| COM_005 | (no visible address) | C1 occupancy | 9 | 1 | Fascia reads 'River Habitat Real Estate Brokers - Residential and Commercial Sales and Lets' with single-site branding a |
| COM_005 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'River Habitat Real Estate Brokers - Residential and Commercial Sales and Lets' with single-site branding a |
| COM_006 | (no visible address) | C6 condition | 2 | 3 | Shutter is down but fascia branding 'Basilico - for the love of pizza' is intact with no to-let board, indicating a temp |
| COM_007 | (no visible address) | C3 ownership | 1 | 9 | The fascia clearly reads 'HUSK COMMUNITY CENTRE' with a logo, the space is open with visible interior activity and no de |
| COM_008 | 641 commercial Rd | C2 category | 04 | 03 | Shutter is down but fascia branding 'FRANK'S CAFE - BREAKFAST-LUNCH-DINNER' remains intact with no to-let board, indicat |
| COM_008 | 641 commercial Rd | C6 condition | 2 | 3 | Shutter is down but fascia branding 'FRANK'S CAFE - BREAKFAST-LUNCH-DINNER' remains intact with no to-let board, indicat |
| COM_009 | 639 commercial Rd | C6 condition | 2 | 1 | The fascia clearly reads 'HAIRDRESSERS' with people visible getting hair services inside, and the shopfront shows no vis |
| COM_011 | (no visible address) | C1 occupancy | 2 | 4 | Fascia reads 'CALLEGARI'S RESTAURANT' with shutters down but no to-let board, indicating a closed but branded independen |
| COM_012 | (no visible address) | C2 category | 99 | 04 | Fascia reads 'CALLEGARI'S RESTAURANT' with security grilles/shutters covering the windows, no to-let sign, and the shopf |
| COM_012 | (no visible address) | C3 ownership | 9 | 1 | Fascia reads 'CALLEGARI'S RESTAURANT' with security grilles/shutters covering the windows, no to-let sign, and the shopf |
| COM_012 | (no visible address) | C6 condition | 2 | 3 | Fascia reads 'CALLEGARI'S RESTAURANT' with security grilles/shutters covering the windows, no to-let sign, and the shopf |
| COM_014 | (no visible address) | C2 category | 02 | 01 | Trading Nisa Local convenience store with staff visible, food imagery on windows, symbol-group branding, and a clean, we |
| COM_014 | (no visible address) | C3 ownership | 2 | 3 | Trading Nisa Local convenience store with staff visible, food imagery on windows, symbol-group branding, and a clean, we |
| COM_015 | 585-593 commercial Rd | C2 category | 11 | 09 | Fascia sign reads 'Tower Hamlets Car Pound' with address and phone number indicating an active council impound/vehicle s |
| COM_015 | 585-593 commercial Rd | C6 condition | 2 | 3 | Fascia sign reads 'Tower Hamlets Car Pound' with address and phone number indicating an active council impound/vehicle s |
| COM_016 | (no visible address) | C3 ownership | 2 | 1 | Fascia and window signage clearly show 'Two Magpies Cafe' with 'Hand-Roasted Coffee' branding, an open, well-maintained  |
| COM_016 | (no visible address) | C6 condition | 2 | 1 | Fascia and window signage clearly show 'Two Magpies Cafe' with 'Hand-Roasted Coffee' branding, an open, well-maintained  |
| COM_017 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'Tech Fix - PHONE & LAPTOP REPAIR SERVICES' with open shopfront, stocked display cases and no chain livery, |
| COM_019 | (no visible address) | C3 ownership | 1 | 9 | The stained glass and stonework clearly display 'Stepney Methodist Church East End Mission' with open doors indicating a |
| COM_019 | (no visible address) | C6 condition | 2 | 1 | The stained glass and stonework clearly display 'Stepney Methodist Church East End Mission' with open doors indicating a |
| COM_020 | 575 commercial Rd | C2 category | 01 | 10 | Trading shopfront with Lyca Mobile branding, stocked shelves and window displays visible, no defects in the clean fascia |
| COM_020 | 575 commercial Rd | C3 ownership | 1 | 3 | Trading shopfront with Lyca Mobile branding, stocked shelves and window displays visible, no defects in the clean fascia |
| COM_020 | 575 commercial Rd | C6 condition | 2 | 1 | Trading shopfront with Lyca Mobile branding, stocked shelves and window displays visible, no defects in the clean fascia |
| COM_026 | 508 commercial Rd | C6 condition | 2 | 1 | Fascia reads 'SPIRITS OF EAST OFF LICENCE' with visible bottle graphics, open shopfront displaying grocery/wine/frozen f |
| COM_028 | 512 commercial Rd | C6 condition | 2 | 1 | Fascia reads 'TAJ MAHAL FRIED CHICKEN & GRILL' with 'KEBABS BURGERS PERI-PERI BIRIYANI CURRY' signage, lights on and men |
| COM_030 | 514 commercial Rd | C2 category | 04 | 05 | Fascia reads 'BUONO PIZZA · BURGER · SALAD' with lit interior and menu boards indicating an independent fast-food/takeaw |
| COM_032 | (no visible address) | C6 condition | 2 | 1 | Fascia clearly reads 'HSR Solicitors' with lit interior visible through windows, single-site branding with no chain live |
| COM_034 | 532-534 commercial Rd | C6 condition | 2 | 1 | The fascia reads 'THE BAKLAVA COMPANY' with 'COFFEE BAKERY DESSERTS' listed, lights on and interior visible with seating |
| COM_041 | 556 commercial Rd | C6 condition | 2 | 1 | The fascia reads 'THE W...' with pub-style bunting and signage typical of a pub, appearing open and in good repair with  |
| COM_042 | (no visible address) | C6 condition | 2 | 1 | The White Swan fascia with BBQ/sports open signage indicates a trading pub/bar with an intact, undamaged frontage and no |
| COM_044 | (no visible address) | C6 condition | 2 | 1 | The shopfront shows 'Sesame' signage with a fascia reading coffee/breakfast/lunch, food displayed on a counter, outdoor  |
| COM_047 | 566 commercial Rd | C1 occupancy | 1 | 4 | Shutter is down but fascia still reads 'CL'S BAR' with no to-let board, indicating a pub/bar closed at capture, with pee |
| COM_049 | 574 commercial Rd | C1 occupancy | 9 | 1 | The fascia shows 'Sailors' branding with a phone number and anchor logo indicating an open, trading business, but the fr |
| COM_049 | 574 commercial Rd | C2 category | 99 | 15 | The fascia shows 'Sailors' branding with a phone number and anchor logo indicating an open, trading business, but the fr |
| COM_049 | 574 commercial Rd | C6 condition | 2 | 3 | The fascia shows 'Sailors' branding with a phone number and anchor logo indicating an open, trading business, but the fr |
| FRA_001 | 242 francis Rd | C2 category | 99 | 11 | Banner reads 'Bengal International' with a charity number and single-site branding, doors appear closed but the unit sho |
| FRA_001 | 242 francis Rd | C6 condition | 2 | 1 | Banner reads 'Bengal International' with a charity number and single-site branding, doors appear closed but the unit sho |
| FRA_003 | (no visible address) | C2 category | 03 | 06 | The 'YARDARM' fascia, festive bunting, 'GOOD TIMES AHEAD' signage, and visible interior with patrons indicate a single-s |
| FRA_004 | 232A francis Rd | C2 category | 08 | 07 | Fascia reads 'TARA Hair & Beauty Salon' with open shutter, posters advertising hair styling/threading services, single-s |
| FRA_004 | 232A francis Rd | C6 condition | 2 | 1 | Fascia reads 'TARA Hair & Beauty Salon' with open shutter, posters advertising hair styling/threading services, single-s |
| FRA_005 | (no visible address) | C2 category | 10 | 15 | Green fascia reads 'Puppydog' with a dog silhouette logo, open door and visible interior stock indicate a trading indepe |
| FRA_005 | (no visible address) | C6 condition | 2 | 1 | Green fascia reads 'Puppydog' with a dog silhouette logo, open door and visible interior stock indicate a trading indepe |
| FRA_006 | (no visible address) | C1 occupancy | 1 | 3 | Scaffolding and protective sheeting cover the frontage indicating refurbishment, while visible signage reading 'E10 Home |
| FRA_007 | 224A francis Rd | C6 condition | 1 | 2 |  |
| FRA_008 | (no visible address) | C3 ownership | 2 | 1 | Fascia reads 'JUST MUNCH - PIZZA, KEBABS, WRAP, BURGERS, PERI PERI, BAGUETTES' with menu boards displayed and open inter |
| FRA_009 | 214 francis Rd | C2 category | 07 | 01 | Shutters are down but the fascia retains legible branding ('...tcher & Grocers', 'MAINTENANCE', '214, FRANCIS ROAD') ind |
| FRA_009 | 214 francis Rd | C6 condition | 2 | 3 | Shutters are down but the fascia retains legible branding ('...tcher & Grocers', 'MAINTENANCE', '214, FRANCIS ROAD') ind |
| FRA_010 | 212 francis Rd | C6 condition | 2 | 1 | The fascia reads 'H&M's trims' with scissors/comb icons and a phone number, a man sits outside with client photos displa |
| FRA_011 | 210 francis Rd | C1 occupancy | 2 | 4 | Shutter is fully closed with no visible branding, only address numbers (210, 210 AB) present, and the brickwork above sh |
| FRA_011 | 210 francis Rd | C6 condition | 2 | 3 | Shutter is fully closed with no visible branding, only address numbers (210, 210 AB) present, and the brickwork above sh |
| FRA_012 | 208 francis Rd | C2 category | 07 | 08 | The open door, staffed interior with a chair and shelving, and the 'Nail Studio' signage indicate an independently brand |
| FRA_012 | 208 francis Rd | C6 condition | 2 | 3 | The open door, staffed interior with a chair and shelving, and the 'Nail Studio' signage indicate an independently brand |
| FRA_013 | (no visible address) | C6 condition | 2 | 1 | The fascia clearly reads 'Munch & Crunch' with pizza, doner, chicken, burger listed and an open door with visible interi |
| FRA_014 | (no visible address) | C1 occupancy | 4 | 1 | Fascia reads 'K. Berberi Law - Immigration Law' indicating a single-site solicitor's office, with blinds/lighting sugges |
| FRA_014 | (no visible address) | C6 condition | 1 | 2 | Fascia reads 'K. Berberi Law - Immigration Law' indicating a single-site solicitor's office, with blinds/lighting sugges |
| FRA_018 | (no visible address) | C6 condition | 2 | 1 | The shopfront shows 'Zeeshan Halal Meat & Groceries' fascia with produce displayed and a person present, indicating an i |
| FRA_019 | 98 francis Rd | C3 ownership | 3 | 1 | Shutter is fully down but the fascia clearly reads 'LEYTON PHARMACY' with NHS logo and no to-let board, indicating a tem |
| FRA_020 | (no visible address) | C3 ownership | 1 | 3 | Store is open with visible produce and stock displayed, fascia reads 'FRESHCO STORE... Off Licence & Groceries' with Lon |
| FRA_020 | (no visible address) | C6 condition | 2 | 1 | Store is open with visible produce and stock displayed, fascia reads 'FRESHCO STORE... Off Licence & Groceries' with Lon |
| FRA_021 | 94 francis Rd | C2 category | 11 | 09 | Fascia reads 'SURGERY' with a phone number and address, someone is visible seated inside near an open door indicating oc |
| FRA_021 | 94 francis Rd | C3 ownership | 9 | 1 | Fascia reads 'SURGERY' with a phone number and address, someone is visible seated inside near an open door indicating oc |
| FRA_022 | (no visible address) | C2 category | 07 | 09 | Shutter is down but fascia branding 'FAIR PRICE MOVERS - MOVING SERVICE' remains intact with no to-let board, indicating |
| FRA_024 | 71 francis Rd | C6 condition | 2 | 1 | The signage clearly reads 'Gurdwara Sikh Temple' indicating an occupied religious/community institution with an intact,  |
| FRA_026 | (no visible address) | C6 condition | 2 | 1 | Shutter is fully closed but fascia branding listing espresso, cappuccino, latte, etc. remains intact with no to-let boar |
| FRA_029 | (no visible address) | C2 category | 04 | 05 | Open door, seating outside, and Korean-themed signage advertising food items indicate a trading independent takeaway/fas |
| FRA_030 | 163A francis Rd | C1 occupancy | 4 | 1 | Fascia reads 'DEAN SULLIVAN' with legible text referencing chartered accountants, small business advisors, tax and compl |
| FRA_032 | 167 francis Rd | C1 occupancy | 4 | 1 | The fascia reads 'COBBLERS' indicating a shoe repair service, with an intact single-site branded frontage and bunting su |
| FRA_032 | 167 francis Rd | C2 category | 15 | 07 | The fascia reads 'COBBLERS' indicating a shoe repair service, with an intact single-site branded frontage and bunting su |
| FRA_036 | (no visible address) | C3 ownership | 2 | 1 | Shopfront is open with visible groceries and shelving, fascia reads 'Francis Road Supermarket - Grocery, Drinks, Medicin |
| FRA_036 | (no visible address) | C6 condition | 2 | 1 | Shopfront is open with visible groceries and shelving, fascia reads 'Francis Road Supermarket - Grocery, Drinks, Medicin |
| FRA_037 | (no visible address) | C2 category | 15 | 03 | Fascia reads 'DREAMHOUSE RECORDS' with 'RECORDS, PINTS, WINE, COCKTAILS & COFFEE' signage, outdoor seating in use, a cof |
| FRA_038 | (no visible address) | C2 category | 03 | 05 | The shopfront is open with a jerk food catering stall, smoker/BBQ drum, and tables set out front indicating active tradi |
| FRA_040 | 183A francis Rd | C2 category | 07 | 03 | The fascia and awning both read 'Blue Tit' with visible interior seating and lighting indicating a trading independent c |
| FRA_040 | 183A francis Rd | C3 ownership | 3 | 1 | The fascia and awning both read 'Blue Tit' with visible interior seating and lighting indicating a trading independent c |
| FRA_041 | (no visible address) | C3 ownership | 3 | 1 | The fascia shows 'ESTATES EAST' branding with an estate agency logo, screens displaying property listings in the window, |
| HAT_003 | (no visible address) | C2 category | 11 | 09 | Fascia reads 'Precious Child Contact Services' with a logo, glazing shows the same branding and interior signage, indica |
| HAT_004 | (no visible address) | C3 ownership | 3 | 1 | The fascia reads 'Chingford and Woodford Green Labour Party' with 'Vote Labour' posters displayed in the windows, indica |
| HAT_005 | 9 hatch lane | C3 ownership | 2 | 1 | Shutter is down but fascia clearly displays 'SOLICITORS', KPL branding, website and email address with no to-let board p |
| HAT_006 | (no visible address) | C3 ownership | 3 | 1 | Fascia reads 'Landlord Certificates' with phone number and website, indicating an occupied, single-site professional cer |
| HAT_007 | 13 hatch lane | C2 category | 07 | 99 | Shutter is fully closed but fascia branding 'PERRY OWEN' with phone number and unit number is intact with no to-let boar |
| HAT_010 | (no visible address) | C2 category | 01 | 09 | Shutters are down and covered in graffiti but 'POST OFFIC[E]' branding remains clearly visible on the fascia with no to- |
| HAT_010 | (no visible address) | C6 condition | 2 | 1 | Shutters are down and covered in graffiti but 'POST OFFIC[E]' branding remains clearly visible on the fascia with no to- |
| HAT_011 | (no visible address) | C3 ownership | 2 | 3 | Fascia clearly reads 'JENNINGS bet' with betting promotional posters (Price Boost) in the windows, consistent branding i |
| HAT_012 | (no visible address) | C6 condition | 2 | 1 | The shop is open with fruit and veg displayed and trading evident, fascia shows independent branding 'Hatch Lane Food Ce |
| HAT_014 | (no visible address) | C2 category | 05 | 15 | Fascia reads 'SHACK no.14' with lit interior, displayed items and an open storefront suggesting a trading independent bu |
| HAT_016 | (no visible address) | C3 ownership | 2 | 3 | The fascia displays 'Well Pharmacy' branding with NHS services signage, an open interior with visible shelving and staff |
| HAT_016 | (no visible address) | C6 condition | 2 | 1 | The fascia displays 'Well Pharmacy' branding with NHS services signage, an open interior with visible shelving and staff |
| HAT_017 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'Harry's fishnchips' with 'Tradition and Quality' tagline, doors open with interior visible and no chain li |
| HAT_018 | 24 hatch lane | C2 category | 09 | 07 | The fascia reads 'B.A.P GLASS & Maintenance' with signage indicating uPVC windows/doors, glass repairs, and window/door  |
| HAT_020 | (no visible address) | C2 category | 10 | 07 | Fascia reads 'DNA MOBILES & COMPUTERS' with 'UNLOCKING REPAIRS' signage and lit interior showing phone/computer accessor |
| HAT_020 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'DNA MOBILES & COMPUTERS' with 'UNLOCKING REPAIRS' signage and lit interior showing phone/computer accessor |
| HAT_021 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'Hatch Pharmacy' with NHS services signage and an open trading interior with retail shelving, single-site b |
| HAT_023 | (no visible address) | C6 condition | 2 | 1 | William Hill corporate fascia livery with betting promotional posters (free bet offers) in window, shopfront intact and  |
| HAT_024 | 38 hatch lane | C6 condition | 2 | 1 | The fascia reads 'Adams & Sons Bedding Specialist' with 'Beds' repeated and beds visible through the windows, indicating |
| HAT_025 | 40 hatch lane | C3 ownership | 3 | 1 | Fascia clearly reads 'DRY CLEANERS - REPAIRS & ALTERATIONS' with contact number, indicating an independent, trading pers |
| HAT_025 | 40 hatch lane | C6 condition | 2 | 1 | Fascia clearly reads 'DRY CLEANERS - REPAIRS & ALTERATIONS' with contact number, indicating an independent, trading pers |
| HAT_028 | 46 hatch lane | C6 condition | 2 | 1 | Shutter is down but the fascia clearly reads 'Laws The Bakers' with an intact awning and phone number, indicating an occ |
| HAT_029 | (no visible address) | C3 ownership | 3 | 1 | Fascia reads 'Summit London Ltd - Specialist Refurbishment Building Contractors' with phone/website, indicating an occup |
| HAT_029 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'Summit London Ltd - Specialist Refurbishment Building Contractors' with phone/website, indicating an occup |
| HAT_030 | (no visible address) | C2 category | 02 | 01 | The shopfront is trading with visible convenience-store shelving and stock, branded 'Premier' which is a recognisable sy |
| HAT_030 | (no visible address) | C3 ownership | 2 | 3 | The shopfront is trading with visible convenience-store shelving and stock, branded 'Premier' which is a recognisable sy |
| HAT_030 | (no visible address) | C6 condition | 2 | 1 | The shopfront is trading with visible convenience-store shelving and stock, branded 'Premier' which is a recognisable sy |
| LAD_004 | (no visible address) | C3 ownership | 3 | 1 | Fascia reads 'Marsh & Parsons' with property listings displayed in the window, indicating a trading estate agent with si |
| LAD_005 | (no visible address) | C6 condition | 2 | 1 | Open glazed frontage with visible interior seating/counter and single-site fascia branding 'pulp & steam' indicates an i |
| LAD_006 | 114 ladbroke Rd | C3 ownership | 3 | 1 | Fascia reads 'CHANA CHEMIST' with NHS and pharmacy signage indicating an occupied, independent pharmacy with an intact,  |
| LAD_007 | (no visible address) | C3 ownership | 1 | 3 | The shopfront shows an open door, illuminated OPEN sign, and shelves stocked with newspapers and snacks, with a red oval |
| LAD_007 | (no visible address) | C6 condition | 2 | 1 | The shopfront shows an open door, illuminated OPEN sign, and shelves stocked with newspapers and snacks, with a red oval |
| LAD_010 | (no visible address) | C3 ownership | 3 | 1 | The fascia reads 'DRUCE' with property listings displayed in the window, indicating a trading estate agent with single-s |
| LAD_012 | 142 ladbroke Rd | C2 category | 03 | 04 | Fascia reads 'ARTISAN EATERY LADBROKE GROVE' with single-site branding, a CLOSED sign in the door but OPEN sign visible  |
| LAD_015 | (no visible address) | C3 ownership | 2 | 1 | Shopfront shows an open, trading takeaway with 'Chicken Valley Peri Peri' fascia, illuminated menu boards, and customers |
| LAD_016 | 150 ladbroke Rd | C6 condition | 2 | 1 | Fascia reads 'Tech Repairs & Ladbroke Vapes - We Buy We Sell We Repair' with phone/device stock in windows, single-site  |
| LAD_020 | 181 ladbroke Rd | C3 ownership | 3 | 1 | The fascia clearly displays 'John Nodes 181 Funeral Service' with an open, well-maintained shopfront showing no signs of |
| LAD_022 | 175 ladbroke Rd | C6 condition | 2 | 1 | The fascia reads 'WEST 9 FOOD & WINE - GROCERY - OFF LICENCE - TOBACCO - LOTTERY - OYSTER' with an open, trading storefr |
| LAD_023 | (no visible address) | C3 ownership | 3 | 1 | Shutter is down but the fascia clearly reads 'SPIVACK CHEMIST' with NHS & Private signage, indicating an independent pha |
| LAD_023 | (no visible address) | C6 condition | 3 | 1 | Shutter is down but the fascia clearly reads 'SPIVACK CHEMIST' with NHS & Private signage, indicating an independent pha |
| LAD_024 | (no visible address) | C2 category | 04 | 01 | Fascia reads 'mark.t' with 'FOOD HALL' signage and posters advertising food items, glazing intact and shutter open showi |
| LAD_025 | (no visible address) | C3 ownership | 3 | 1 | The fascia reads 'MOMO'S - JAPANESE & KOREAN STREET FOOD' with an open, lit interior showing customers and food displays |
| LAD_026 | (no visible address) | C3 ownership | 3 | 1 | The fascia clearly reads 'Planet Pizza' with 'Takeaway & Delivery' and 'Free Delivery' signage, indicating an occupied,  |
| LAD_026 | (no visible address) | C6 condition | 2 | 1 | The fascia clearly reads 'Planet Pizza' with 'Takeaway & Delivery' and 'Free Delivery' signage, indicating an occupied,  |
| LAD_028 | (no visible address) | C6 condition | 2 | 1 | Shutter is down and covered in graffiti but the fascia above clearly reads 'Mowgli Coffee' with 'Serving Ladbroke Grove  |
| LAD_029 | (no visible address) | C2 category | 02 | 01 | Fascia reads 'NISA LOCAL SUPERMARKET, OPEN 24 HOURS' indicating an occupied, trading symbol-group convenience store with |
| LAD_029 | (no visible address) | C3 ownership | 2 | 3 | Fascia reads 'NISA LOCAL SUPERMARKET, OPEN 24 HOURS' indicating an occupied, trading symbol-group convenience store with |
| LAD_030 | (no visible address) | C2 category | 04 | 07 | Fascia reads 'PC GARAGE' with 'SALE - PURCHASE - REPAIR - RECYCLE - PRINT' and an open shopfront with visible stock and  |
| LAD_031 | (no visible address) | C6 condition | 2 | 3 | Fascia reads 'COSMETIC cave' with beauty branding indicating an open cosmetics/health & beauty shop, while the shopfront |
| LAD_032 | (no visible address) | C2 category | 10 | 07 | Fascia reads 'PC GARAGE' with 'SALE-PURCHASE-REPAIR-RECYCLE-PRINT' indicating a single-site computer repair/service shop |
| LAD_032 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'PC GARAGE' with 'SALE-PURCHASE-REPAIR-RECYCLE-PRINT' indicating a single-site computer repair/service shop |
| LAD_035 | (no visible address) | C3 ownership | 2 | 3 | The fascia clearly shows 'Winkworth' branding, an estate agent's phone number, and property listings displayed in the wi |
| LAD_037 | (no visible address) | C6 condition | 2 | 1 | The fascia reads 'W11 Builders Merchants - Hardware, Electrics, Homeware, Plumbing, Gardening, Ironmongery' with stocked |
| LAD_038 | (no visible address) | C3 ownership | 2 | 1 | The fascia reads 'THE CHOPSTIX EXPRESS' with 'CHINESE TAKEAWAY' clearly stated, single-site branding, open interior visi |
| LAD_038 | (no visible address) | C6 condition | 2 | 1 | The fascia reads 'THE CHOPSTIX EXPRESS' with 'CHINESE TAKEAWAY' clearly stated, single-site branding, open interior visi |
| LAD_039 | (no visible address) | C2 category | 09 | 12 | Paddy Power fascia with standardized corporate green/teal livery and betting promotional posters visible in windows indi |
| OLD_001 | (no visible address) | C6 condition | 2 | 1 | Fascia reads 'JINAL NEWSAGENT LOTTO OYSTER PAYPOINT OFF LICENCE GROCERY' with open door, lit interior and stocked shelve |
| OLD_003 | 92 oldhill St. | C2 category | 05 | 01 | Fascia reads 'Hoffman's Fish & Delicatessen' with visible interior stock and lit shop, indicating an independent fishmon |
| OLD_005 | (no visible address) | C2 category | 01 | 03 | The unit shows a lit interior with visible seating and people through glazing, suggesting a trading cafe with independen |
| OLD_007 | 72 oldhill St. | C2 category | 10 | 07 | Fascia reads 'Mobile Unlimited' with phone repair/rental signage in window, single-site branding with no chain livery, a |
| OLD_011 | (no visible address) | C1 occupancy | 3 | 1 | Fascia partially reads 'Health Centre' with 'City and H...' suggesting a public/institutional health facility, and the s |
| OLD_011 | (no visible address) | C2 category | 99 | 11 | Fascia partially reads 'Health Centre' with 'City and H...' suggesting a public/institutional health facility, and the s |
| OLD_012 | 23 oldhill St. | C2 category | 10 | 15 | Shutter is down but the fascia and shutter both display intact 'Craft' branding with a phone number and no to-let board, |
| OLD_013 | (no visible address) | C2 category | 07 | 14 | Fascia shows 'DROR CAR S...' with phone numbers and a minicab/service poster indicating an occupied independent car serv |
| OLD_013 | (no visible address) | C6 condition | 2 | 3 | Fascia shows 'DROR CAR S...' with phone numbers and a minicab/service poster indicating an occupied independent car serv |
| OLD_014 | (no visible address) | C2 category | 10 | 15 | Shutter is down but the 'L&G DISPOSABLES' fascia signage remains intact with no to-let board, and the white fascia wall  |
| OLD_015 | (no visible address) | C6 condition | 2 | 1 | The shopfront shows an occupied, trading unit with 'apeeling' branding, imagery of fruit/veg platters and prepared food, |
| OLD_017 | 35-37 oldhill St. | C6 condition | 2 | 1 | Fascia reads 'Indig's Homestyle Bakery' with lit interior, visible counter and stock evident, single-site branding sugge |
| OLD_019 | 43b oldhill St. | C6 condition | 2 | 1 | Fascia clearly reads 'Tudor Green Flowers & Gifts' with an 'OPEN' sign visible in the window, single-site branding, and  |
| OLD_020 | 45 oldhill St. | C6 condition | 2 | 1 | Fascia reads 'SO REAL - THE REAL TASTE OF NATURE' with a tree logo suggesting a single-site food/produce shop, shutter o |
| OLD_021 | (no visible address) | C2 category | 11 | 01 | Shutter is up with produce/shelving visible through the window and 'So Real - The Real Taste of Nature' fascia branding  |
| OLD_021 | (no visible address) | C6 condition | 1 | 2 | Shutter is up with produce/shelving visible through the window and 'So Real - The Real Taste of Nature' fascia branding  |
| OLD_023 | (no visible address) | C3 ownership | 3 | 1 | The fascia clearly reads 'Pharmacy' and 'Green Light Pharmacy' with prescriptions signage, single-site independent brand |
| OLD_024 | (no visible address) | C1 occupancy | 1 | 3 | The shopfront's lower windows are covered with translucent/whitewashed boarding and a printed notice is taped to the gla |
| OLD_024 | (no visible address) | C2 category | 11 | 99 | The shopfront's lower windows are covered with translucent/whitewashed boarding and a printed notice is taped to the gla |
| OLD_024 | (no visible address) | C3 ownership | 1 | 9 | The shopfront's lower windows are covered with translucent/whitewashed boarding and a printed notice is taped to the gla |
| OLD_024 | (no visible address) | C6 condition | 2 | 3 | The shopfront's lower windows are covered with translucent/whitewashed boarding and a printed notice is taped to the gla |
| OLD_025 | 57 oldhill St. | C2 category | 07 | 10 | Shutter is open with visible printing shop interior, posters and stock in windows, single-site fascia branding 'Europalm |
| OLD_025 | 57 oldhill St. | C6 condition | 2 | 1 | Shutter is open with visible printing shop interior, posters and stock in windows, single-site fascia branding 'Europalm |
| OLD_028 | (no visible address) | C2 category | 07 | 10 | Shutter is down but the fascia clearly reads 'Roth Clothing - Your number one menswear shop' with no to-let sign, indica |
| OLD_028 | (no visible address) | C6 condition | 2 | 1 | Shutter is down but the fascia clearly reads 'Roth Clothing - Your number one menswear shop' with no to-let sign, indica |
