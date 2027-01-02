#!/usr/bin/env python3
"""Source of release/bom/bom.csv and of the one order, human/orders/order-03-one-order.md (T-0022, T-0086, T-0102, T-0119, T-0120).

  python3 lanes/bom/build_bom.py                   rebuild bom.csv and the one order page, print the totals
  python3 lanes/bom/build_bom.py --check           fail if bom.csv or the order page does not match this register (CI)
  python3 lanes/bom/build_bom.py --changes REF [TO]
        print what changed in the parts lists since the register at git ref REF (to TO, or to this register):
        lines added, dropped, and lines whose part, seller, quantity, price, order or `required` changed, with the
        old and new totals per order and overall. Reads the old bom.csv with `git show`; no network, writes nothing.

`required` is yes (needed), if-not-owned, optional, or owned: Tyler already has the part, so it is never bought and
is left out of every total (S-001, S-028, S-029: his CanaKit Pi 4 kit, human/orders/order-01-bench.md, "Tyler's notes").

Every row's price was read on the vendor page on its date_verified: DATE, unless the row is in READ_ON.
A part with no price read on a page does not get a row; it is named in UNPRICED and printed with the machine total.
The column `use` says machine, bench only or owned (T-0102); the machine total is the sum of the machine rows.
CI runs --check (.github/workflows/bom.yml), so a register edit without a rebuilt bom.csv fails.
"""
import argparse, csv, io, subprocess, sys, pathlib
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP

DATE = "2026-12-04"
# Rows read again, or first read, on a later day (T-0077, T-0086 and T-0136 on 2026-12-05; see lanes/bom/findings/T-0136.md;
# T-0102 on 2026-12-09 through the bom-prices workflow, lanes/bom/findings/T-0102.md). A row added by T-0102 whose page
# refuses the CI runner keeps the date of the finding that read it.
READ_ON = {i: "2026-12-05" for i in ("S-011", "S-015", "S-020", "S-021", "S-022", "S-024", "S-025", "S-026",
                                     "F-001", "F-003", "F-004", "F-005", "S-044", "S-048")}
READ_ON.update({"S-047": "2026-12-11"})
READ_ON.update({i: "2026-12-09" for i in ("S-023", "S-045", "S-046", "S-049", "S-050", "S-051", "S-052", "S-053",
                                          "S-054", "S-055")})
# T-0143 on 2026-12-09 (the screen and its wiring), lanes/bom/findings/T-0143.md.
READ_ON.update({i: "2026-12-09" for i in ("S-043", "S-056", "S-057", "S-059", "F-006")})
# T-0204 on 2026-12-10: the wiring lines and the re-reads (lanes/bom/findings/T-0204.md). A page read through a stored
# copy of unknown date carries the day it was read and says so in its stock note.
READ_ON.update({i: "2026-12-10" for i in ("S-020", "S-044", "S-048", "S-058", "S-060", "S-061", "S-062", "S-063", "S-064",
                                          "S-065", "S-066", "S-067", "S-068", "S-069")})
# T-0205 on 2026-12-11: the small mechanical parts and S-047's re-read (lanes/bom/findings/T-0205.md).
READ_ON.update({i: "2026-12-11" for i in ("F-007", "F-008", "F-009", "F-010", "F-011", "F-012", "F-014", "F-015",
                                          "F-016", "S-070", "S-071", "S-072", "S-073", "S-074", "S-075", "S-076")})
# T-0231 on 2026-12-11: the bench subset's two new lines (lanes/bom/findings/T-0231.md).
READ_ON.update({i: "2026-12-11" for i in ("S-078", "S-079")})
# T-0232 on 2026-12-11: the cover loop (lanes/bom/findings/T-0232.md). S-042's US price is T-0178's DigiKey read of
# 2026-12-10: DigiKey's US page refuses both readers, and its stock was read again on DigiKey's Canadian page.
READ_ON.update({"S-042": "2026-12-10"})
READ_ON.update({i: "2026-12-11" for i in ("S-041", "S-077", "S-080")})
# T-0236 on 2026-12-11: the photo station's matte mid-grey spool (lanes/bom/findings/T-0236.md).
READ_ON.update({"S-081": "2026-12-11"})
# T-0266 on 2026-12-13: S-081 re-read through CI (price_urls.txt gained its line); S-002's box contents on the maker's page.
READ_ON.update({"S-081": "2026-12-13"})
# T-0285 on 2026-12-22: ADR-0016 C7's screws, F-013's swap to M3 x 12, and the rows that cover the rest, read again
# (lanes/bom/findings/T-0285.md). F-001 and F-004 came back as stored copies, so they keep their 2026-12-05 date.
READ_ON.update({i: "2026-12-22" for i in ("F-003", "F-005", "F-006", "F-011", "F-017", "F-018", "F-019", "F-020",
                                          "F-021")})
# T-0320 on 2026-12-22: C7 as T-0286 corrected it (F-013's swap to a socket head, the washers F-022 and F-023) and C8's plain
# lift nut in S-021 (lanes/bom/findings/T-0320.md). S-024 came back as a stored copy of unknown date, so it keeps 2026-12-05.
READ_ON.update({i: "2026-12-22" for i in ("S-021", "F-022", "F-023")})
# T-0337: ADR-0016 C7 items 8 and 9 (lanes/bom/findings/T-0337.md). F-024 was read on its page by T-0318 on 2026-12-22 and was not
# readable again; the rest were read on 2026-12-23. F-013 (M3 x 12) left with the bridge's old tongue: its ID is not used again.
READ_ON.update({"F-024": "2026-12-22"})
READ_ON.update({i: "2026-12-23" for i in ("F-025", "F-026", "F-027", "S-082")})
# T-0410: the shim under the reach's idlers (ADR-0016 Amendment 3 C9 item 4, lanes/bom/findings/T-0410.md).
READ_ON["F-028"] = "2026-12-24"
READ_ON["F-029"] = "2026-12-30"
# T-0423: the two cable chains (lanes/bom/findings/T-0423.md).
READ_ON.update({i: "2026-12-24" for i in ("S-039", "S-083")})
# T-0214: eight lines moved to a seller already in the order (lanes/bom/findings/T-0214.md). S-081's Zoro page
# was read by T-0236 on 2026-12-11.
# T-0284: the plug lead and the tape are new; the lever connectors and the 24 AWG wire read again (lanes/bom/findings/T-0284.md).
READ_ON.update({i: "2026-12-25" for i in ("S-058", "S-068", "S-084", "S-085")})
READ_ON.update({i: "2026-12-25" for i in ("F-001", "S-009", "S-043", "S-053", "S-057", "S-070", "S-079")})
READ_ON["S-081"] = "2026-12-11"
# T-0469: the filament (lanes/bom/findings/T-0469.md). F-002 (100 low-profile M5 x 12, $8.39) left in the same task: nothing drawn
# uses one, and the one bench step that named it takes an F-020. Its ID is not used again.
READ_ON.update({i: "2026-12-26" for i in ("S-086", "S-087")})
# T-0350: the thread locker (lanes/bom/findings/T-0350.md).
READ_ON["S-088"] = "2026-12-26"
# T-0502 on 2026-12-29 (lanes/bom/findings/T-0502.md): the pages CI answers, read by `read_prices.py --register`, and the pages that refuse
# it, read by the session. A row whose page came back refused, as a script page or as an older stored copy keeps its earlier date.
READ_ON.update({i: "2026-12-29" for i in (
    # through CI
    "S-001", "S-028", "S-029", "S-002", "S-004", "S-030", "S-010", "S-013", "S-016", "S-008", "S-034", "S-035", "S-021", "S-022", "S-023",
    "S-025", "S-039", "S-083", "F-001", "S-041", "S-045", "S-046", "S-049", "S-050", "S-051", "S-053", "S-054", "S-055", "S-043", "S-056",
    "S-058", "S-059", "S-060", "S-061", "S-062", "S-063", "S-065", "F-028", "S-070", "S-079", "S-077", "S-080", "S-085", "S-086", "S-087",
    "S-076",
    # through the session's page reader
    "S-003", "S-005", "S-006", "S-012", "S-014", "S-015", "S-017", "S-018", "S-026", "S-031", "S-032", "S-042", "S-044", "S-047", "S-048",
    "S-052", "S-057", "S-066", "S-067", "S-068", "S-071", "S-072", "S-074", "S-075", "S-078", "F-012")})
# T-0533 on 2026-12-29 (lanes/bom/findings/T-0533.md): twelve rows moved to a seller whose page opens, and S-081 read on its own page.
# S-069 and F-014 to F-016 came back only as stored copies that are older or undated, so they keep their dates.
READ_ON.update({i: "2026-12-29" for i in ("S-011", "S-020", "S-024", "S-033", "S-073", "S-081", "F-004", "F-007", "F-008", "F-009", "F-010")})
READ_ON["S-064"] = "2026-12-19"   # the date of the stored copy that was read
# T-0534: the pump and the valve with published 24 V ratings, and the valve's fittings (lanes/mech/findings/T-0534.md).
READ_ON.update({i: "2026-12-29" for i in ("S-007", "S-089", "S-090")})
# T-0565: the resistor for the pump's speed wire (lanes/bom/findings/T-0565.md).
READ_ON["S-091"] = "2026-12-30"
# T-0600: the barb for the second way of the air tube at the pick head (read by T-0594).
READ_ON["S-092"] = "2026-12-31"
# T-0612: the window panes' clear PETG, through CI.
READ_ON["S-093"] = "2027-01-01"
# T-0618: the jumper wires that lengthen the screen's power lead (lanes/elec/findings/T-0618.md).
READ_ON["S-094"] = "2027-01-01"
# T-0540 on 2026-12-29 (lanes/bom/findings/T-0540.md): the rows due by 2027-01-25, each on its seller's page with no stored-copy note.
# S-069 moved to the maker's shop. S-088's page came back only as a copy of 2026-10-04, older than its read, so it keeps 2026-12-26.
READ_ON.update({i: "2026-12-29" for i in (
    "S-069", "F-014", "F-015", "F-016", "S-064", "F-003", "F-005", "F-006", "F-011", "F-017", "F-018", "F-019", "F-020", "F-021", "F-022",
    "F-023", "F-024", "F-025", "F-026", "F-027", "S-082", "S-009", "S-084")})
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "release" / "bom" / "bom.csv"
REL = "release/bom/bom.csv"
REQUIRED = ("yes", "if-not-owned", "optional", "owned")
COUNTED = REQUIRED[:3]                 # owned lines are never bought, so no total includes them
COLS = ["id", "part", "qty", "unit_price_usd", "line_total_usd", "vendor", "vendor_part_no", "url",
        "date_verified", "stock_note", "order", "required", "use", "used_in", "substitute"]

# What each row is for (T-0102). machine: bought for the finished machine (it may also serve a bench test first);
# bench only: a bench test, a comparison, a fallback or a tool, not in the machine; owned: Tyler has it already.
# A row not named here is "machine".
USE = {
    "S-001": "owned", "S-028": "owned", "S-029": "owned",            # Tyler's CanaKit Pi 4 (4 GB), card and supply
    "S-030": "bench only",   # B-001 clips its strips; the machine's have soldered leads, a clip has no room in the photo station (T-0478)
    "S-003": "bench only",   # B-001 compares two cameras; S-002 is the one drawn in the machine
    "S-006": "bench only", "S-008": "bench only", "S-009": "bench only",   # B-002 step 16 comparisons (C-03)
    "S-010": "bench only",   # ADR-0019: the machine's sensor is S-049, which has plugs; B-002 uses S-049 too (T-0161, T-0231)
    "S-079": "bench only",   # B-001 step 20's USB-C meter, a tool (T-0146, T-0231)
    "S-022": "bench only",   # fallback screw for B-002 stage 2
    "S-031": "bench only",   # alternative splitter; S-014 is the one drawn
    "S-092": "bench only",   # goes into the machine only if B-002's TH-P10 fails with the 4 mm tube at the head (T-0600)
    "S-091": "bench only",   # goes into the machine only if B-002 step 3 ends in state C (T-0565)
    "S-034": "bench only",   # calipers, a tool
    "S-035": "bench only",   # T-0194 dropped 22 AWG from the machine; B-002 still wires its bench switch with it (T-0204)
    "S-075": "bench only",   # the M5 tap, a tool like the calipers (T-0205)
    "S-082": "bench only",   # the M3 tap for the lift plate's two holes, a tool (T-0337)
}

# id, part, qty, unit price, vendor, vendor pn, url, stock note, order, required, used in, substitute
R = [
 ("S-001", "Raspberry Pi 4 Model B, 2 GB (C-01)", 1, "67.50", "PiShop.us", "SC0193",
  "https://www.pishop.us/product/raspberry-pi-4-model-b-2gb/", "in stock; limit 1 per order", "none", "owned", "B-001; B-002",
  "4 GB at PiShop.us $100.00 https://www.pishop.us/product/raspberry-pi-4-model-b-4gb/"),
 ("S-028", "microSD card 32 GB with Raspberry Pi OS (SanDisk)", 1, "19.95", "PiShop.us", "",
  "https://www.pishop.us/product-category/raspberry-pi/sd-cards/", "add-to-cart shown; speed class not shown", "none", "owned", "B-001; B-002",
  "any 16 GB or larger card already owned"),
 ("S-029", "Raspberry Pi USB-C power supply 5.1 V 3 A, North American plug (C-02, C-05)", 1, "16.00", "SparkFun", "TOL-15448",
  "https://www.sparkfun.com/products/15448", "in stock", "none", "owned", "B-001; B-002", "any official Pi 4 supply"),
 ("S-002", "Raspberry Pi Camera Module 3, standard lens", 1, "32.95", "SparkFun", "SEN-21331",
  "https://www.sparkfun.com/raspberry-pi-camera-module-3.html", "in stock; the 200 mm ribbon cable comes with it: the maker's page gives 'Ribbon cable length: 200mm' and speaks of 'the standard cable supplied with the camera' [verified: https://www.raspberrypi.com/products/camera-module-3/, 2026-12-13]; SparkFun's page does not list the box contents (read 2026-12-13)", "O-003", "yes", "B-001", "same module from another approved reseller"),
 ("S-003", "Raspberry Pi Camera Module 3 Wide", 1, "38.50", "PiShop.us", "527-1",
  "https://www.pishop.us/product/raspberry-pi-camera-module-3-wide/", "'IN STOCK' (read 2026-12-29); moved from SparkFun, 'Out of stock' the same day (T-0502)", "O-003", "yes", "B-001",
  "SparkFun SEN-21332 $45.05, a seller already in the order, 'Out of stock' 2026-12-29 https://www.sparkfun.com/raspberry-pi-camera-module-3-wide-angle.html; Adafruit 5658 $38.50, 'Out of stock' 2026-12-29 https://www.adafruit.com/product/5658"),
 ("S-004", "5 V COB LED strip, 5 mm wide, 4000 K, Ra>90, 8 W/m, cut every 25 mm, 5 m roll", 1, "12.98", "superlightingled", "FSLCOB-XINSUN-320DW5",
  "https://www.superlightingled.com/5mm-thin-dimmable-white-5v-battery-powered-cob-led-strip-light-320-chips-m-p-6582.html",
  "various options in stock; ships from China", "O-003", "yes", "B-001", "none found with CRI 90, 5 V and a short cut; see finding T-0022"),
 ("S-030", "2-pin solderless COB strip connector with 15 cm lead (5 mm strip): for B-001 only, the machine's strips have soldered leads (T-0478)", 3, "1.29", "superlightingled", "",
  "https://www.superlightingled.com/5mm-thin-dimmable-white-5v-battery-powered-cob-led-strip-light-320-chips-m-p-6582.html",
  "listed as an accessory on the strip page", "O-003", "yes", "B-001", "solder two wires to the strip pads"),
 ("S-005", "Bellows suction cup Schmalz 10.01.06.00086 (FSGA 11 SI-55 M5-AG; 13 mm max dia, 1.5 folds, silicone, M5)", 2, "15.19", "Zoro", "G911938482",
  "https://www.zoro.com/schmalz-bellow-suction-cup-15-10010600086/i/G911938482", "stock not shown on page", "O-003", "yes", "B-002",
  "same part, Automation Distribution https://automationdistribution.com/schmaltz-fsga-11-si-55-m5-ag (price only in cart)"),
 ("S-007", "Vacuum pump, 24 V DC, 0.17 A, brushless diaphragm, 1.1 L/min, -40 kPa, Kamoer KVP04-1.1-24 (61 x 27 x 27 mm): red to plus, never the other way round", 1, "75.20", "iColorPro", "KVP04-1.1-24",
  "https://www.icolorpro.com/products/kvp04-1-1-24-ink-pump", "'Add to cart', no stock count (read by the session; the CI runner gets 403). Voltage, vacuum and flow are this page's; current, life and size are the maker's sheets' (lanes/mech/findings/T-0534.md). It replaces Opulo's v4 pump, whose maker publishes no voltage. Tube size and plug are not stated: B-002 step 1 measures them", "O-003", "yes", "B-002; machine: vacuum",
  "the same pump at electronicscomp.com (India), Rs 1,900 before tax, 2 in stock (read 2026-12-29) https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump; Amazon B096JR3569 is the 24 V version too (price not readable); the 12 V version of the same pump does not do"),
 ("S-089", "Air valve, 3-way, normally closed, 24 V DC, 0.67 W, 28 in Hg vacuum to 105 psi, #10-32 ports, 18 in wire leads, Clippard EV-3-24 (22 mm across, 40 mm tall): cup to pump when powered, cup to open air when not", 1, "41.18", "AHE", "EV-3-24 (CP14280C)",
  "https://aheinfo.com/product/clippard-ev-3-24-elec-valve/", "'Call to Check Availability'; 'Typical Factory Lead Time (If No Stock): 1 - 2 Weeks Estimated'; not shipped to California or abroad, not returnable (read by the session; the CI runner gets 403)", "O-003", "yes", "B-002; machine: vacuum",
  "Hyspeco EV-3-24 $39.59, 'Backordered' (read 2026-12-29) https://www.hyspeco.com/itemdetail/EV-3-24; M-EV-3-24 is the same valve with M5 ports; not SMC VT307V (24 V, 4 W): 54.5 x 33.2 x 29.5 mm does not fit its place"),
 ("S-090", "Push-in fitting, #10-32 male to 5/32 in (4 mm) tube, SMC KQ2H03-32A: the valve's two ports", 3, "3.39", "Zoro", "G5000931",
  "https://www.zoro.com/smc-male-adapter-532-in-tubexunf-kq2h03-32a/i/G5000931/", "no stock wording on the page; 'Possible to use in vacuum to -100 kPa' on Automation Distribution's page of the same part", "O-003", "yes", "B-002; machine: vacuum",
  "Automation Distribution, pack of 10, $16.10, 11,383 in stock (read 2026-12-29) https://automationdistribution.com/smc-kq2h03-32a-pack-of-10/"),
 ("S-010", "Pressure sensor breakout, MPRLS 0-25 psi absolute, I2C", 1, "29.95", "Adafruit", "3965",
  "https://www.adafruit.com/products/3965", "65 in stock", "O-003", "optional",
  "no bench test since T-0161 (the rig uses S-049 with S-050); kept as an optional spare sensor that needs a soldered header (T-0231)",
  "same part at Mouser 485-3965 (USD price not read)"),
 ("S-011", "Polyurethane tube 4 mm OD x 2.5 mm ID, 100 ft, white, U 5/32-2.5 (radius of curvature 10 mm; max vacuum -29.5 in Hg; Shore A 95; C-126, C-219, T-0533)", 1, "11.55", "Pneumatic Depot", "U 5/32-2.5(100F W)",
  "https://pneumaticdepot.com/u-5-32-2-5-100f-w.html", "'In stock', 39 left (read through CI 2026-12-29); its 10 mm is what ADR-0016's tube rule was drawn for; moved from Zoro, whose page no reader could open again (T-0533)", "O-003", "yes", "B-002; machine vacuum line",
  "Zoro Select PU04MAR, red, 100 ft, $28.59, bend radius 1/4 in, a seller already in the order (read 2026-12-05) https://www.zoro.com/zoro-select-tubing-poly-4mm-od-200-psi-red-pu04mar/i/G0334485/; SMC TU0425G4-20, 20 m, $11.47 at Motion 04576996, but quote-only ('This product requires a Quote Request', read 2026-12-05) https://www.motion.com/products/sku/04576996; not Zoro 1PBR3 (rated 15.9 mm bend radius, 'Not Rated for Vacuum')"),
 ("S-012", "Push-in fitting, M5 male to 4 mm tube, SMC KQ2H04-M5A", 2, "1.79", "Zoro", "G5001026",
  "https://www.zoro.com/smc-push-fit-adapter-fitting-push-to-connect-x-male-metric-4mm-tube-od-5-mm-pipe-size-brass-kq2h04-m5a/i/G5001026/",
  "stock not shown on page", "O-003", "yes", "B-002",
  "NITRA MS4M-M5 5-pack $8.00 105 available; vacuum-rated on its cutsheet https://www.automationdirect.com/adc/shopping/catalog/pneumatic_components/push-to-connect_r-thread_pneumatic_fittings_(thermoplastic)/male_straight_(hex_body)/ms4m-m5"),
 ("S-013", "Silicone tube 3 mm ID x 5 mm OD, 1 m", 2, "2.50", "Adafruit", "4661",
  "https://www.adafruit.com/products/4661", "25 in stock", "O-003", "yes", "B-002", "any 3 mm ID soft silicone tube"),
 ("S-014", "Push-in union tee, 4 mm, SMC KQ2T04-00A (splitter if the pump ports take 4 mm tube)", 2, "3.25", "Zoro", "G5047743",
  "https://www.zoro.com/smc-union-tee-4mm-tubextube-kq2t04-00a/i/G5047743/", "stock not shown on page", "O-003", "yes", "B-002",
  "SMC KQ2U04-00A wye $5.15 https://www.zoro.com/smc-push-fit-wye-fitting-push-to-connect-x-push-to-connect-x-push-to-connect-4mm-tube-od-plastic-kq2u04-00a/i/G5048224"),
 ("S-031", "Barbed vacuum tee assortment 1/8 to 3/8 in, Motormite 47328 (splitter if the ports need soft tube)", 1, "7.15", "Zoro", "G9327426",
  "https://www.zoro.com/motormite-hard-vacuum-tubing-connector-assortment-47328-47328/i/G9327426/", "stock not shown on page", "O-003", "yes", "B-002",
  "Eldon James T0-2-BN 1/8 in tee 10-pack $11.29 https://www.zoro.com/eldon-james-tee-nylon-barbed18in-pk10-t0-2-bn/i/G0455217"),
 ("S-015", "Contact switch, Omron/Aratas D2F-01FL-D (hinge lever, gold contacts, solder lugs)", 10, "3.82", "Mouser", "653-D2F-01FLD",
  "https://www.mouser.com/ProductDetail/Omron-Electronics/D2F-01FL-D?qs=u4%252BeTlRBLCTNsINgPCvsPQ%3D%3D", "275 in stock, 'Can Ship Immediately' (read 2026-12-29); $3.82 each from 1 to 24: the break at 10 ($2.96, read 2026-12-05) is gone, the next is $3.71 at 25; 'A tariff of 7% may be applied'; the hinge lever operates at 0.25 N max (Omron D2F data sheet): the 0.74 N finding T-0077 took from Mouser is the pin plunger's (T-0129)", "O-003", "yes",
  "B-002 (cup, Z home); machine: cup, X, Y and Z home, three tray switches, wall end (8, T-0071); 2 spares",
  "Newark 89C4452 $3.07 each at 10, duties and tariffs included, 693 in stock (page summary, 2026-12-29): $7.50 less for ten, but one more parcel https://www.newark.com/omron-electronic-components/d2f-01fl-d/microswitch-lever-spdt-0-1a-250vdc/dp/89C4452"),
 ("S-016", "Plunger spring, Lee Spring CI 010D 13 S316: 3.05 mm OD, 38.1 mm free, 0.4 lb/in (0.07 N/mm), 316 stainless", 2, "9.21", "Lee Spring", "CI 010D 13 S316",
  "https://www.leespring.com/compression-specific/291511", "stock not shown on page; price is for 1-19", "O-003", "yes", "B-002",
  "RS PRO 821-251 (the T-0054 choice): UK only, export by quotation"),
 ("S-017", "Control board, BIGTREETECH SKR Mini E3 V3.0", 1, "35.95", "ZYLtech", "CMP-SKI-MINIE3",
  "https://www.zyltech.com/genuine-skr-mini-e3-v3-0-control-board-3d-printer-control-board-by-bigtree-tech", "in stock; ships from Houston", "O-003", "yes", "B-002",
  "maker's shop $52.99, ships from China https://biqu.equipment/products/bigtreetech-skr-mini-e3-v2-0-32-bit-control-board-for-ender-3?view=quick_view"),
 ("S-018", "24 V 3.75 A 90 W desktop adapter, Mean Well GST90A24-P1M (5.5 x 2.5 mm plug; no mains cord)", 1, "30.80", "Mouser", "709-GST90A24-P1M",
  "https://www.mouser.com/ProductDetail/MEAN-WELL/GST90A24-P1M?qs=V113mesSgrh2Q0V5eYIB5A%3D%3D", "1351 can ship immediately", "O-003", "yes", "B-002",
  "Mean Well GST120A24-P1M $44.70, 21 in stock https://www.jameco.com/z/GST120A24-P1M-MEAN-WELL-Power-Supply-Regulated-Desktop-Power-Adapter-24V-5A-120W-2-5mm-Plug_2223646.html"),
 ("S-032", "Mains cord, NEMA 5-15P to IEC C13, 18 AWG, 6 ft, Volex 17249 10 B1 (C-02)", 1, "5.86", "Mouser", "686-17249",
  "https://www.mouser.com/c/wire-cable/cable-assemblies/ac-power-cords/?plug=NEMA+5-15P&receptacle=IEC-320-C13&wire+gauge+-+awg=18+AWG", "3512 in stock", "O-003", "if-not-owned", "B-002",
  "any desktop-PC or monitor power cord"),
 ("S-033", "DC power jack 2.5 x 5.5 mm to screw terminals", 2, "2.99", "eBay (Parts Express)", "item 222860740551 (MPN 335-373)",
  "https://www.ebay.ca/itm/222860740551", "the same part from the same firm's own eBay shop: 'More than 10 available', ships from Springboro, Ohio, $8.95 economy shipping to a US address (read 2026-12-29; the page says last updated 2026-12-26). The firm's own shop answers every reader with a script page (T-0533)", "O-003", "yes", "B-002",
  "Parts Express direct, $0.77, 785 in stock (read 2026-12-04, not readable since) https://parts-express.com/2.5-x-5.5mm-Power-Jack-to-Screw-Terminals-335-373; Velleman CD018-1, $1.49 plus a 20 % tariff at Jameco 2227233, 232 in stock (read 2026-12-25): 'Max. current: 4 Amps' and a right-angle body, so not a drop-in for the wall that grips this one https://www.jameco.com/z/CD018-1-Velleman-2-5mm-x-5-5mm-Female-DC-Plug-to-Screw-Terminal-Single-_2227233.html"),
 ("S-006", "Comparison cup, 16 mm bellows, silicone, M5: SMC ZPT16BS-B5 (C-03)", 1, "14.36", "SMC Pneumatics", "ZPT16BS-B5",
  "https://www.smcpneumatics.com/ZPT16BS-B5.html", "86 available to ship", "O-003", "optional", "B-002 step 16", "none"),
 ("S-008", "Comparison pump, 4.5 V, ZR370-02PM (C-03)", 1, "7.95", "Adafruit", "4699",
  "https://www.adafruit.com/product/4699", "in stock", "O-003", "optional", "B-002 step 16", "none"),
 ("S-009", "Comparison valve, 6 V 3-way, DFRobot DFR0866 (C-03)", 1, "4.00", "Mouser", "426-DFR0866",
  "https://www.mouser.com/ProductDetail/DFRobot/DFR0866?qs=7D1LtPJG0i2ZE1p1nuYT5w%3D%3D", "129 in stock, 'Can Ship Immediately'; 'A tariff of 30% may be applied if shipping to the United States' (at most $1.20)", "O-003", "optional", "B-002 step 16",
  "the maker's shop, $4.00 (the row until T-0214, read 2026-12-04) https://www.dfrobot.com/product-2373.html; RobotShop RB-Dfr-1079 $5.11, tariffs included, 'In stock, 6 units' (read 2026-12-25) https://www.robotshop.com/products/dfrobot-6v-2-position-3-way-air-valve-arduino"),
 ("S-034", "Digital calipers 150 mm, 0.01 mm resolution (C-08)", 1, "19.95", "SparkFun", "TOL-10997",
  "https://www.sparkfun.com/6-digital-calipers.html", "'In stock' beside its own price (read through CI 2026-12-29); the 'Backorder' seen before stands on other products in the page's menu", "O-003", "optional", "B-003; B-004; B-002", "any 150 mm calipers reading 0.01 or 0.02 mm"),
 ("S-035", "Hook-up wire, 22 AWG stranded, six 25 ft spools (bench wiring only: the machine uses no 22 AWG since T-0194)", 1, "25.95", "SparkFun", "PRT-11375",
  "https://www.sparkfun.com/hook-up-wire-assortment-stranded-22-awg.html", "'In stock' beside its own price (read through CI 2026-12-29); the 'Backorder' seen before stands on other products in the page's menu", "O-003", "optional", "B-002", "any thin stranded wire already owned"),
 # Lift axis and motors (T-0086; listed as O-002 until T-0120), for B-002 stage 2 and the machine (ADR-0016).
 ("S-020", "T8 lead screw, 8 mm lead (4-start, 2 mm pitch), 200 mm, stainless, no nut; cut to 175 mm for the machine (ADR-0016 Amendment 3 C8, T-0374)", 1, "7.99", "ServoCity", "3501-0804-0200",
  "https://www.servocity.com/3501-series-lead-screw-8mm-lead-4-start-200mm-length/", "'InStock' in the page data (read through CI 2026-12-29); the maker's own shop, moved from RobotShop, whose US page could not be read again (T-0533)", "O-003", "yes",
  "B-002 stage 2; machine lift",
  "the same screw at RobotShop RB-Sct-2402, $7.99, 4 units on 2026-12-10, a seller already in the order https://robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-200mm-length; 250 mm RB-Sct-2329 $8.99 On Demand https://www.robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-250mm-length; 400 mm RB-Sct-2183 $11.99 On Demand https://robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-400mm-length"),
 ("S-021", "Traveling nut for TR8x8(P2), plain brass, 8 mm lead, flange with four M3 threaded holes, 12 g: the lift nut, flange on its arm's top and barrel down (ADR-0016 Amendment 3 C8; a spring-loaded nut is too long to fit)", 1, "9.95", "Pololu", "2688",
  "https://www.pololu.com/product/2688", "'There are 80 units in stock for immediate shipment' (the item's supply-outlook page, count dated 22 December 2026; the product page says 'backorders allowed'); $8.97 each at 10; its outline is an image nobody has read, so caliper it before the arm is printed (C8)", "O-003", "yes", "B-002 stage 2; machine lift",
  "the same nut at Robot Italy, 342688, EUR 5.36 with VAT, 'Low stock', ships from Italy (stored copy of 2026-12-22) https://robot-italy.com/en/products/2688-traveling-nut-for-tr8-8-p2-threaded-rods; any other plain T8 x 8 flange nut inside C8's limits fits, but one with plain 3.5 mm holes needs four M3 nuts as well"),
 ("S-022", "T8 leadscrew, 2 mm lead, 400 mm, with nut (fallback if B-002 steps 19-20 fail)", 1, "19.99", "VXB", "",
  "https://vxb.com/products/400mm-long-lead-screw-and-a-nut", "stock not shown; add-to-cart shown; 5-10 business days to process (re-read by T-0136)", "O-003", "optional", "B-002 stage 2 fallback", "none read"),
 ("S-023", "2020 V-slot extrusion, 1.5 m bar, silver; cut by hand (ADR-0027; T-0205 kept hand cutting and T-0266 restated it: OpenBuilds cuts to order with no fee printed, but its standard lengths' prices could not be read, so no seller sells these lengths cut at a read price): bar 1 = track rail 543 + top rail 543 + mast column 236, bar 2 = the two add-on rails 216 + 216 (C-127)", 2, "22.00", "Printed Solid", "V-Rail 2020 1.5 m",
  "https://www.printedsolid.com/products/v-slot-extrusion", "In stock, 'Last Chance', title '(EOL)': end-of-life; ships from Delaware (re-read through CI by T-0102)", "O-003", "yes",
  "B-002 stage 2 (column); machine track rail, mast, top rail, add-on rails",
  "cut to order, price not readable (T-0266, 2026-12-13): OpenBuilds cuts V-slot in whole millimetres to +/-1 mm, but the buyer adds 'the closest length to your desired cut (a length longer than what you need)' to the cart and notes the cuts at checkout, allowing '5mm per cut' and '100mm is the shortest'; no fee is printed, and 'custom length' rails 'are not eligible for returns' (stored copy of unknown date, read 2026-12-13) https://support.openbuilds.com/support/solutions/articles/65000167794-custom-cuts-and-tapping. The standard lengths' prices could not be read: the rail page's stored copy shows one price, $3.29, with no length or unit, and no length options (read 2026-12-13) https://us.openbuilds.com/v-slot-20x20-linear-rail; through CI none of us.openbuilds.com, openbuildspartstore.com or support.openbuilds.com resolves (bom prices run 49145045245, 2026-12-13); pre-cut in fixed steps only: Bulk-Man 3D on eBay, 100-1500 mm in 50 mm steps, $16.28/ea, ships from China (stored copy of 2026-10-25, read 2026-12-11) https://ebay.com/itm/125445516093, which has none of 543, 236 or 216 mm; ZYLtech's pre-cut 2020 is T-slot, not V-slot, in 300-2000 mm steps, $5.94 up https://www.zyltech.com/2020-t-slot-aluminum-extrusion-pre-cut-lengths-300mm-2000mm"),
 ("S-024", "V-slot gantry kit 20 mm: plate, 4 solid V-wheel kits, 4 low profile M5 x 25 screws, 2 plain and 2 eccentric 6 mm spacers, which the design rests on (lift carriage and track cart; ADR-0016 C7, T-0286)", 2, "24.99", "VXB", "SUPPORT-PLATE-SET-BLACK",
  "https://vxb.com/products/black-2020-aluminum-extrusion-v-slot-gantry-suppor", "'InStock' (read through CI 2026-12-29); '5-10 business days to process'. The page lists the whole kit: plate 3 x 65.5 x 65.5 mm, 4 black V wheels, 2 aluminium and 2 eccentric spacers of 6 mm, 4 low profile screws 25 mm, 4 M5 nuts, 4 shims; it gives no wheel size, no wheel material and no hole places, but its photographs show the drawn hole pattern, with two more holes in the middle row (looked at through CI 2026-12-29; B-002 step 45 measures the plate; the wheels are drawn 23.9 x 10.2 mm). Moved from OpenBuilds, 'Unavailable' on every read since 2026-12-04 (T-0533)", "O-003", "yes", "B-002 stage 2 (lift); machine lift carriage and track cart",
  "VXB SUPPORT-PLATE-SET-WHITE, the same kit with white wheels, $24.99, 'InStock' (read through CI 2026-12-29) https://vxb.com/products/black-2020-aluminum-extrusion-v-slot-gantry-plate-set-w-white-wheels; OpenBuilds 1195-Set, the kit first registered, $31.99, 'Unavailable' https://us.openbuilds.com/v-slot-gantry-kit-20mm; Maker Store USA bundle, $34.72, 'Insufficient stock', its plain spacers 1/4 in (read 2026-12-29) https://makerstore.cc/product/v-slot-20mm-gantry-bundle-2/; 3D Printing USA, the same 65 x 65 x 3 mm kind of plate with 24 mm POM V-wheels, $23.99, 'OutOfStock' in the page data (read through CI 2026-12-29) https://3dprintingusa.com/products/openbuilds-v-slot-gantry-plate-for-2020-extrusion-with-24mm-pom-v-wheels; or RobotShop Canada RM-PRCA-1GP, CAD 32.95, 'In stock (3 units)' (read 2026-12-22) https://ca.robotshop.com/products/3d-printing-canada-usa-3d-printing-canada-openbuilds-v-slot-gantry-plate-2020-extrusion-with-24mm-pom-v-wheels. EITHER IS A PLATE WITH WHEELS, NOT A KIT: neither page lists axle screws or spacers, so buy with each plate 4 low profile M5 x 25 (Zoro G014476096, 50 pack $33.99, head height not shown and 1.5 mm wanted, read 2026-12-22 https://www.zoro.com/boltsandnutscom-m5-080-socket-head-cap-screw-low-profile-plain-18-8-stainless-steel-25-mm-length-50-pk-m5c25lshcsa2d-50/i/G014476096/), 2 eccentric spacers 6 mm (FarmBot, $2.00 each, read 2026-12-22 https://farm.bot/products/eccentric-spacers) and 2 plain aluminium spacers 6 mm long, M5 bore, 10 mm outside (OpenBuilds 10 pack, price not readable https://openbuildspartstore.com/aluminum-spacers-10-pack/?revpage=4)"),
 ("S-025", "Flexible shaft coupler 5 mm to 8 mm", 2, "4.95", "Adafruit", "1176",
  "https://www.adafruit.com/product/1176", "In stock (re-read by T-0136)", "O-003", "yes", "B-002 stage 2; machine lift",
  "ServoCity clamping coupler $5.99 https://www.robotshop.com/products/servocity-flexible-clamping-shaft-coupler-5mm-8mm"),
 ("S-026", "Stepper motor NEMA 17, StepperOnline 17HS19-2004S1 (59 Ncm, 2 A, 42 x 42 x 48 mm, 5 mm shaft, 1 m cable): the lift only (ADR-0016 Amendment 3 and ADR-0027 gave the reach and the track their own motors, S-048 and S-047). Its shaft is cut to 15.5 mm (C8, T-0374), so it cannot be returned afterwards: try the motor first", 1, "13.09", "StepperOnline", "17HS19-2004S1",
  "https://omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-and-connector.html", "US warehouse 'In stock' 41, China 4699 (re-read by T-0136); price is $9.62 + $3.47 US-stock surcharge; the seller still sells S1, S2 is its separate full-D-cut listing", "O-003", "yes",
  "B-002 stage 2 (lift); machine lift (1)", "none read"),
 # T-0423: links that open, because a motor's cable goes in with its plug on; each loop has its own size (T-0406).
 ("S-039", "Cable chain whose links open along the outer radius, igus E2.10.10.018.0: 10 x 10 mm inside, 15 x 17.4 mm outside, bend radius R18, pitch 20 mm; 1 m, 50 links (track loop: 30 links, 600 mm)", 1, "38.00", "igus", "E2.10.10.018.0",
  "https://www.igus.com/product/series-E2-10", "'Generally ships within 2-3 weeks', no count shown (read through CI too); $0.76 a link, $38.00 for the page's default, which is 50 links [derived]; shipping not included; outside size from TME's page for the same part", "O-003", "yes", "machine: track loop",
  "the same part, 1 m, at TME (Poland), $31.03 net, '4 in TME stock' (read 2026-12-24) https://www.tme.com/us/en-us/details/e2.10.10.018.0/cable-chains/igus/; its twin that opens along the inner radius, E2i.10.10.018.0, 1 m, $33.34, '7 in TME stock' https://www.tme.com/us/en-us/details/e2i.10.10.018.0/cable-chains/igus/"),
 ("S-083", "Cable chain whose crossbars are split along the outer radius, igus E04.07.015.0: 7 x 7 mm inside, 10 x 13 mm outside, bend radius R15, pitch 16.7 mm, one cable up to 4.5 mm; 1 m, 60 links (mast loop: 13 links, 217 mm)", 1, "31.20", "igus", "E04.07.015.0",
  "https://www.igus.com/product/series-E04", "'Generally ships within 2-3 weeks', 'InStock' in the page's data, no count shown (read through CI too); $0.52 a link, $31.20 for the page's default, which is 60 links [derived]; shipping not included; outside size from igus's 2025 catalogue", "O-003", "yes", "B-002 (step 54, the mast loop on the rig); machine: mast loop",
  "closed links, so wires go in one by one before their plugs are on: uxcell a16072900ux0336, 7 x 7 mm, 10 x 14 mm outside, R15, 1 m, $9.30, 'In stock, ready to ship', 'can not open', pitch not stated (read 2026-12-24) https://www.harfington.com/products/p-1094372"),
 ("F-001", "Drop-in tee nut M5 for 20-series extrusion with a 6 mm slot, spring ball, sold singly", 25, "0.17", "KB-3D", "2020M5RI",
  "https://kb-3d.com/store/extrusion-framing/252-t-nut-drop-inroll-in-20-series-6mm-slot-width-m5-threads-1657989339400.html", "'In stock 2988 Items' (read through CI 2026-12-25); 'Fits any 20mm aluminum extrusion with 6mm slot widths', V-slot not named: try one in the rail first", "O-003", "yes", "B-002 stage 2; machine: the mast in the cart bridge's foot (2, T-0248)",
  "Rat Rig HW1031NK, made for V-slot, 25 pack $5.24, in stock (the row until T-0214, read 2026-12-05) https://us.ratrig.com/drop-in-tee-nuts.html; 3D Printing USA 10-pack $3.99 (read 2026-12-05: 'Prices in USD'; stock unclear, 'Notify me when available' shown) https://3dprintingusa.com/products/m5-drop-in-t-nuts-for-v-slot-20-series-10-pack"),
 ("F-003", "Socket head cap screw M3 x 0.5 x 10 mm, DIN 912, 316 stainless, 50 pack: the lift motor under the cart bridge's shelf on F-022 washers (3, ADR-0016 C7; motor holes 'M3 depth 4.5 min', C-220), the lift nut to its arm (4, C8), the pick head's cage (2, T-0392) and the beam on the left column (2, T-0408)", 1, "3.89", "Zoro", "G3276777 (Zoro Select M55050.030.0010)",
  "https://zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-10-mm-length-50-pk-m550500300010/i/G3276777", "stock not shown on page", "O-003", "yes",
  "B-002 stage 2 (the lift rig, 10); machine: lift motor to the bridge's 6 mm shelf (3), lift nut to its arm (4), pick head cage (2), beam on the left column (2)",
  "Zoro Select M3 x 8 button head 18-8 50 pack $2.15, M51030.030.0008 (read 2026-12-05; for a motor flange of 4 mm or less) https://zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-8-mm-length-50-pk-m510300300008/i/G9681196"),
 ("F-004", "Socket head cap screw M3 x 0.5 x 16 mm, DIN 912, 18-8 stainless, 50 pack: through-bolts for printed parts into a captive nut (C-220), and the root block's two upper screws into the lift plate's own tapped holes (2, ADR-0016 C7 item 8)", 1, "3.56", "Monster Bolts", "SHCS - SA2 M03 x 016.0050",
  "https://monsterbolts.com/products/socket-cap-a2-m3", "available, 50 in the pack (read through CI 2026-12-29); ships from Milton, Florida; moved from Zoro, whose page no reader could open again (T-0533)", "O-003", "yes",
  "B-002 stage 2 (P-008 to P-010); machine: track motor mount to the cart bridge's lug (2, T-0248), root block to the lift plate (2, T-0318), loop arm to the track motor mount (2, T-0406)",
  "Zoro G5339582 (Zoro Select M51050.030.0016), $3.39 (read 2026-12-05, its page not readable since) https://www.zoro.com/zoro-select-m3-050-socket-head-cap-screw-socket-plain-18-8-stainless-steel-16-mm-length-50-pk-m510500300016/i/G5339582/; Zoro Select M3 x 6 DIN 912 18-8 50 pack $1.39, M51050.030.0006 (read 2026-12-05; for thin clamps only) https://www.zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-6-mm-l-50-pk-m510500300006/i/G6209637/"),
 ("F-005", "Thin hex nut M3 x 0.5, DIN 439B, A2 stainless, 5.5 mm across flats, 1.8 mm high, 100 pack: captive nuts in printed parts (C-220)", 1, "4.19", "Zoro", "G1843031 (Zoro Select M51090.030.0001)",
  "https://zoro.com/zoro-select-thin-hex-nut-m3-050-a2-stainless-steel-not-graded-plain-180-mm-ht-100-pk-m510900300001/i/G1843031", "stock not shown on page", "O-003", "yes",
  "B-002 stage 2 (P-008 to P-010); machine: pick head cage (2), cart bridge's lug (2), beam on the left column (2, T-0408), loop arm (2, T-0406)",
  "Newport Fasteners M3 DIN 934 full nut, 2.4 mm high, A4, 100 pack $26.99, 104702-PR-100 (read 2026-12-05) https://www.zoro.com/newport-fasteners-hex-nut-m3-05-stainless-steel-not-graded-plain-240-mm-ht-100-pk-104702-pr-100/i/G206310320/"),
 # Machine parts decided after O-002 (T-0102).
 ("S-041", "Disc magnets 6 x 3 mm, N48, pack of 50 (ADR-0018 covers 32, ADR-0016 Amendment 4 trays 6, ADR-0005 Amendment 2 one sensing magnet per cover 8: 46 used at three columns; 56 at four, a second pack)", 1, "10.99", "Apex Magnets", "M6X3MMDI",
  "https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets", "'In stock' (read through CI 2026-12-11 by T-0232; 10+ packs $10.66 each)", "O-003", "yes",
  "B-002 steps 23-25 and 31-32 (a tray pair) and 43-44 (eight sensing magnets, loose); machine: covers, trays and the cover sensors", "none read"),
 ("S-044", "Pinion, KHK SS1-20A: module 1, 20 teeth, 5 mm bore, steel (ADR-0027 track drive)", 1, "19.85", "Zoro", "G604669976",
  "https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976", "$19.85 /ea, no stock wording on the page (re-read 2026-12-10 by T-0204 from a search result; Zoro refuses the CI runner)", "O-003", "yes",
  "machine: track cart", "same gear at IBSPOT $27.21 'In Stock', ships from Japan, $11.99 shipping (read through CI by T-0102, 2026-12-09) https://ibspot.com/products/small-hara-gear-khk-spur-gear-ss1-20a"),
 ("S-045", "Reach rail, LDO MGN7H-1R-150: 150 mm MGN7 rail with one H carriage (ADR-0016 Amendment 3, T-0164); preload class not named on the page", 1, "20.99", "West3D", "LDO0391",
  "https://west3d.com/products/mgn7h-1r-150-linear-rails-with-carriages", "'in stock' (read through CI by T-0102); no Z0/Z1 named on the page", "O-003", "yes",
  "machine: reach", "PBC Linear MR07-0150-1 $60.68 (plain bearing; read by T-0164, 2026-12-05) https://pbclinear.com/products/mr07-0150-1"),
 ("S-046", "Beam flat, Starrett 53981: 3/32 x 1-1/4 x 18 in precision ground O-1 tool steel (T-0164)", 1, "38.11", "Mutual Screw", "53981",
  "https://mutualscrew.com/products/3-32-x-1-1-4-x-18-precision-ground-flat-stock-aisi-o-1-oil-hardened-steel_53981", "InStock in the page data (read through CI by T-0102)", "O-003", "yes",
  "machine: reach beam", "no 3/32 in mild-steel flat was found at a read price (T-0205, 2026-12-11); the nearest are 1018 cold-finished 1/8 x 1-1/4 x 12 in at Zoro $9.49 but sold in twos ($18.98), 0.8 mm thicker than the band allows (finding T-0164) https://www.zoro.com/zoro-select-carbon-steel-flat-bar-0125-12-l-cf10181251250-12/i/G914811126/, and 1018 cold-rolled 1/16 x 1-1/4 x 24 in $24.39, half the thickness https://www.zoro.com/zoro-select-carbon-steel-bar-24-l-1-14-w-11645240/i/G102645533/"),
 ("S-047", "Stepper motor NEMA 17, StepperOnline 17HS15-1504S1 (45 Ncm, 1.5 A, 42 x 42 x 39 mm, 1 m leads): the track motor (ADR-0027, T-0166); order this exact SKU", 1, "9.13", "StepperOnline", "17HS15-1504S1",
  "https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-cable-connector-17hs15-1504s1",
  "China 'In stock', 24; no other warehouse is listed (this page itself, stored copy of 2026-12-29 09:48 UTC, T-0502). On 2026-12-11 the X1 itself (42 x 42 x 40 mm, 1 m pin connector, $9.13) showed China 3,821 in stock, US 'Backorder' 0, Germany 15", "O-003", "yes",
  "B-002 (step 53, a bin floor's heat); machine: track cart", "17HS15-1504S-X1, the seller's same-series motor with a 1 m pin connector and a 40 mm body (cad draws 39), $9.13, China stock https://www.omc-stepperonline.com/17hs15-1504s-x1.html; not 17HS15-1504S, which is 42 Ncm and 'Discontinued' (read 2026-12-11)"),
 ("S-048", "Stepper motor NEMA 11, StepperOnline 11HS20-0674S (12 Ncm, 0.67 A, 28 x 28 x 51 mm): the reach motor (ADR-0016 Amendment 3)", 1, "13.90", "StepperOnline", "11HS20-0674S",
  "https://omc-stepperonline.com/nema-11-bipolar-1-8deg-12ncm-17oz-in-0-67a-6-2v-28x28x51mm-4-wires.html",
  "$10.27 + $3.63 from US stock: 'United States In stock Stock: 23 Local stock +$3.63', China 299 (re-read 2026-12-10 by T-0204; the CI runner gets a script challenge)", "O-003", "yes",
  "machine: reach", "$10.27 from China stock, same page"),
 ("S-049", "Vacuum sensor with plugs, SparkFun Qwiic MicroPressure SEN-16476 (MPRLS0025PA00001A; replaces S-010 in the machine, ADR-0019)", 1, "37.95", "SparkFun", "SEN-16476",
  "https://www.sparkfun.com/products/16476", "price read through CI by T-0102; stock not readable from the page's static text", "O-003", "yes",
  "B-002 stage 1 (T-0161); machine: vacuum line", "none read"),
 ("S-050", "Qwiic to female-socket cable, 4-pin, 150 mm, SparkFun CAB-17261 (the sensor to the Pi, ADR-0019)", 2, "1.95", "SparkFun", "CAB-17261",
  "https://www.sparkfun.com/flexible-qwiic-cable-female-jumper-4-pin.html", "price read through CI by T-0102; stock not readable", "O-003", "yes",
  "B-002 stage 1 (T-0161); machine: vacuum sensor", "Adafruit 4397 $0.95, out of stock (read by T-0087)"),
 ("S-051", "Joint contacts, Adafruit 5467 DIY magnetic connector, straight, 6 pins, 2.2 mm pitch; 'comes with two halves' (ADR-0027; one pair at every joint, the tower's included: N + 1, four in the MVP, ICD-02 section 6)", 4, "13.00", "SB Components (UK)", "A5467 (Adafruit 5467)",
  "https://shop.sb-components.co.uk/products/diy-magnetic-connector-straight-6-contact-pins-2-2mm-pitch", "'In stock', no count shown, priced in dollars for a US address (read through CI 2026-12-29); ships from the UK, GBP 10 to 24, US duty is paid on delivery https://shop.sb-components.co.uk/pages/delivery; no current rating published. No US seller has four: Adafruit 'Out of stock'; DigiKey 0, 1 expected 2027-03-01; Mouser 485-5467 0, 302 on order, expected 2027-03-15; RS 74426378 $7.95 on back order, 'approximately 3 weeks'; Jameco 1 (all 2026-12-29)", "O-003", "yes",
  "B-002 step 44 (the four pairs, joined so they still go into the machine); machine: base joints", "Adafruit 5467 itself, $7.95, as soon as it is back: a seller already in the order https://www.adafruit.com/product/5467; The Pi Hut ADA5467 GBP 7.70, 'Only 4 units left', exactly the four needed (read through CI 2026-12-29; ships from the UK, US duty paid at checkout) https://thepihut.com/products/diy-magnetic-connector-straight-6-contact-pins-2-2mm-pitch; Attend 303D-D080M02 $6.92 at DigiKey (read by T-0071; DigiKey refuses the CI runner) https://www.digikey.com/en/products/detail/attend-technology/303D-D080M02/21650138"),
 ("S-052", "GT2 pulley, 16 teeth, 5 mm bore, for 6 mm belt (reach drive, ADR-0016 Amendment 3)", 1, "1.95", "ZYLtech", "",
  "https://www.zyltech.com/2gt-gt2-timing-belt-pulley-16-teeth/", "'In Stock' (read through CI by T-0102; the runner got a script challenge on 2026-12-11); the listing's flange and hub sizes are not read, and cad's model (cad/bought/gt2_16t.py) takes its overall 15 x 11 x 11 mm from Solarbotics 14400, the substitute (T-0205)", "O-003", "yes",
  "machine: reach motor", "BC Robotics ROB-070 CAD 2.00, In Stock, ships from Canada https://bc-robotics.com/shop/gt2-timing-pulley-16-tooth/; Solarbotics 14400, the part cad draws: 16T GT2, 5 mm bore, 7 mm tooth width, two M3 set screws, '1.5 x 1.1 x 1.1 cm', CAD 8.39, 'In stock (can be backordered)' (read 2026-12-11) https://www.solarbotics.com/product/14400/"),
 ("S-053", "Flanged ball bearing F623-2RS, 3 x 10 x 4 mm, sold singly (reach idlers: six used, two per idler, T-0164; rubber seals where the F623ZZ drawn has metal shields, same size, T-0214)", 8, "0.79", "West3D", "RAI0581",
  "https://west3d.com/products/f623-2rs-flange-ball-bearing", "'InStock' in the page data (read through CI 2026-12-25); the page gives 3, 10 and 4 mm and not the flange: caliper it against the 11.5 x 1.0 mm drawn", "O-003", "yes",
  "machine: reach idlers", "VXB F623ZZ, pack of 10, $39.99 (the row until T-0214, read 2026-12-09) https://vxb.com/products/f623zz-flanged-ball-bearing-3x10x4mm-shielded-chro; KB-3D F623-2RS $1.09 each, in stock (read through CI 2026-12-25) https://kb-3d.com/store/magnets-bearings/168-3x10x4-flanged-metric-ball-bearing-f623-2rs-6440891415288.html; EZO F623 at Zoro (Zoro refuses the CI runner; price not read) https://www.zoro.com/ezo-ball-bearing-01181in-dia-49-lb-flanged-f623hzzp6mc3srl/i/G2403110"),
 ("S-054", "Ball bearing MR52ZZ, 2 x 5 x 2.5 mm (top-rail roller, ADR-0016 Amendment 2: two)", 2, "9.99", "VXB", "MR52ZZ-1",
  "https://vxb.com/products/mr52zz-bearing-2x5x2-5mm-miniature-shielded", "InStock in the page data (read through CI by T-0102); sold one per SKU MR52ZZ-1 [assumed from the SKU]", "O-003", "yes",
  "machine: top-rail roller", "none read"),
 ("S-055", "Female JST XH-style cable, 2-pin, 15 cm (pre-crimped pigtails at the board's 2-pin sockets, ADR-0019 section 3: six)", 6, "1.95", "Pololu", "1164",
  "https://www.pololu.com/product/1164", "page shows 'backorders allowed', stock not shown (read through CI by T-0102)", "O-003", "yes",
  "B-002 stage 2 (setup M: the valve to FAN0, the regulator to FAN1); machine: board end of switch and fan leads", "Adafruit 4872 2-pin cable matching pair $0.95, In stock (read through CI by T-0102) https://www.adafruit.com/product/4872"),
 # The machine's screen and its wiring (T-0143; ADR-0025, T-0142, T-0052, T-0144).
 ("S-043", "Raspberry Pi Touch Display 2, 5-inch portrait, 720 x 1280, capacitive touch, SC1975 (ADR-0025); box: 'Two ribbon cables, GPIO power cable, eight M2.5 mounting screws'", 1, "58.00", "Adafruit", "6408 (SC1975)",
  "https://www.adafruit.com/product/6408", "'30 in stock' (read through CI 2026-12-25); maker's list price $40 (raspberrypi.com). Tyler owns a 4 GB Pi 4, so ADR-0025's 4 GB fallback is moot for his build; a builder with no Pi buys the 4 GB (S-001's substitute)", "O-003", "yes",
  "B-001 Part C steps 17-20 (T-0146); machine: screen on the tower front (T-0144 frame)",
  "PiShop.us 1534-2, $54.95, 'IN STOCK' (the row until T-0214, read 2026-12-09) https://www.pishop.us/product/RPi-Display2-5; SparkFun LCD-29427 $53.95, whose page says both 'In stock' and 'Backorder' (read 2026-12-25) https://www.sparkfun.com/raspberry-pi-touch-display-2-5-portrait.html; other maker: Waveshare 5inch DSI LCD, 800 x 480 capacitive, driver-free on Pi 4, DSI cable 12 cm in box, $39.99 (stock not shown; outline not stated) https://www.waveshare.com/product/raspberry-pi/displays/5inch-dsi-lcd.htm"),
 ("S-056", "Flex cable for Raspberry Pi camera or display, 18 in / 457 mm x 16 mm (T-0142: the boxed cable is for a Pi on the screen's back; the route is 377 mm, T-0144)", 2, "2.50", "Adafruit", "1730",
  "https://www.adafruit.com/products/1730", "In stock; 'Order now to ship today'", "O-003", "yes", "B-001 Part C steps 18-19 (T-0146); machine: screen to the Pi's DSI socket",
  "Adafruit 1731, 610 mm, $2.95 https://www.adafruit.com/products/1731 (price read 2026-12-05 by T-0142)"),
 ("S-057", "DC-DC converter 24 V to 5 V, Mean Well DDR-15G-5: 9-36 V in, 5 V 3 A, 15 W, DIN-rail case, 4000 V isolation (lights' regulator on FAN1, ADR-0012, T-0052)", 1, "20.50", "Jameco", "2275871 (DDR-15G-5)",
  "https://www.jameco.com/z/DDR-15G-5-MEAN-WELL-15W-DIN-Rail-Type-DC-DC-Converter-9-to-36VDC-Input-5V-3A-Output_2275871.html", "'262 ship on Jan. 4', 'An additional 21% tariff charge applies' (read 2026-12-29); screw terminals, AWG 18 to 14 (Mean Well manual, ADR-0019)", "O-003", "yes", "machine: 5 V for the light strip",
  "Mouser 709-DDR-15G-5, a seller already in the order: $20.10, 3,393 in stock, 'A tariff of 30% may be applied', but only a stored copy of 2026-10-26 could be read (2026-12-25, again 2026-12-29) https://www.mouser.com/en/ProductDetail/MEAN-WELL/DDR-15G-5?qs=r5DSvlrkXmJh7kL7WR1h5g%3D%3D; TRC Electronics $26.27, 304 in stock (the row until T-0214, read 2026-12-09) https://www.trcelectronics.com/products/mean-well-ddr-15g-5; potted 5 V modules with flying leads were all unsuitable on 2026-12-09: Envistia F35J5A4L-ADJ 8-35 V adjustable $9.39 'Sold out'; Super Bright LEDs LVC-12V5 $6.99 but 8-22 V in; DFRobot DFR0884 $8.50 at DigiKey, 24 V maximum (no margin, T-0052), figures from a page summary"),
 ("S-058", "Lever connector, WAGO 221-412, 2-conductor, 24-12 AWG, 4 mm2 (no-solder joins, ADR-0019 decision 3: 29 always, 39 at most)", 40, "0.463", "Del City", "907051 (WAGO 221-412)",
  "https://www.delcity.net/store/wire-connectors-quick-splices/wago-connectors/221-lever-nut-2-conductor/", "'IN STOCK', '(1 MIN)'; $0.463 each at 1+, $0.437 at 250+ (read through CI and in a session 2026-12-25)", "O-003", "yes",
  "B-002 step 36 (the pull test); machine: every no-solder join but the lights' (ADR-0019 section 3)",
  "WAGO 221-412K007-000 10-piece at Home Depot $7.47 ('75¢ /unit', stored copy of 2026-12-09, read 2026-12-10) https://www.homedepot.com/p/334552890; same 10 pk at Zoro G121729399 $9.59 https://www.zoro.com/wago-2-port-lever-wire-connector-10-pk-221-412k007-000/i/G121729399/"),
 ("S-059", "USB 2.0 cable, A to Micro-B, 0.8 m, reversible ends (Pi to the SKR Mini E3 V3.0, Micro-B, T-0052; the board's jumper printed SW_USB stays off)", 1, "5.50", "SparkFun", "CAB-15428",
  "https://sparkfun.com/products/15428", "In stock (from a page summary)", "O-003", "yes", "B-002 stage 2 (setup L); machine: Pi to control board",
  "Adafruit 592 A to Micro-B 1 m $2.95, 'Out of stock' https://www.adafruit.com/products/592; L-com CSMUAMICB-05M 500 mm $21.63 at DigiKey (summary) https://www.digikey.com/en/products/detail/l-com/CSMUAMICB-05M/21289477"),
 ("F-006", "Thread-forming screw M3-0.5 x 8 mm, pan head, Torx, zinc plated, 100 pack ('often used in plastic'): screen frame to the tower, four (T-0144), board tray, the lift's stop (T-0253) and the two deck plates, six (T-0311)", 2, "8.15", "Zoro", "G714476198 (M3C08SDPHTFSZ-100)",
  "https://www.zoro.com/boltsandnutscom-thread-forming-screw-m3-05-x-8-mm-zinc-plated-pan-head-torx-drive-100-pk-m3c08sdphtfsz-100/i/G714476198", "stock not shown; 'Sold in multiples of 2 pks for $16.30'", "O-003", "yes",
  "machine: screen frame (4), board tray (6: the board on it 4, the tray to the floor 2, T-0183, T-0412), the lift's stop bin_tower_stop (2, T-0253), deck plates bin_deck_pi and bin_deck_board (6, T-0311)", "Newport Fasteners M3-1.57 x 8 Torx pan head 'Thread Forming Screws for Plastics', 1000 pack $244.99 https://www.zoro.com/newport-fasteners-m3-157-x-8-mm-zinc-plated-steel-pan-head-torx-drive-1000-pk-612786-1000/i/G615707759/"),
 # The machine's wiring (T-0204; ADR-0019 as revised by T-0194, ICD-02 section 8).
 ("S-060", "Lever connector, WAGO 221-413, 3-conductor, 24-12 AWG, 4 mm2 (W09: the regulator's output to the two strips' leads, ADR-0019; and the pump's speed wire if B-002 step 3 joins it, ICD-02 section 8)", 4, "0.573", "Del City", "907061 (WAGO 221-413)",
  "https://www.delcity.net/store/wire-connectors-quick-splices/wago-connectors/221-lever-nut-3-conductor/", "'IN STOCK', '(1 MIN)' ; $0.573 at 1 (price and stock read through CI 2026-12-29)", "O-003", "yes",
  "B-002 step 3 (states B and C); machine: lights' 5 V joins (2), the pump's speed wire in state B or C (1)", "WAGO 221-413 50-box at Home Depot $18.62 ('37¢ /unit', stored copy of 2026-12-10) https://www.homedepot.com/p/WAGO-3-Wire-Lever-Nut-50-Box-60267606/318072947"),
 ("S-091", "Resistor, 10 kOhm, 1/4 W, 5 %, leaded, thick leads, bag of 20 (the pump's speed wire to plus, state C of ICD-02 section 8)", 1, "1.50", "SparkFun", "PRT-14491",
  "https://sparkfun.com/products/14491", "In stock; the lead's thickness is not given, only 'thick-lead versions'", "O-003", "yes",
  "B-002 step 3 (state C; stage 2's switch count if it slips); machine: only if B-002 step 3 ends in state C",
  "Adafruit 2784, 25 for $0.75, 'In stock' (read 2026-12-30), but '0.4mm thick wires', thinner than the 24 AWG (0.51 mm) a lever connector takes: fold the lead double https://www.adafruit.com/products/2784"),
 ("S-092", "Barb fitting, M5 male, for soft tube, SMC M-5AU-4, pack of 10 (the air tube's second way at the pick head: a link of S-013 goes over it)", 10, "0.67", "SMC Pneumatics", "M-5AU-4",
  "https://www.smcpneumatics.com/M-5AU-4.html", "101 to ship that day; sold in packs of 10", "O-003", "yes",
  "B-002 step 18 (TH-P10, the head with a silicone link); machine: only if TH-P10 fails with the 4 mm tube", "none"),
 ("S-061", "Inline ATO/ATC fuse holder, Del City 78325: black with red 18 Ga leads, 10 A, 32 V (ADR-0019 decision 1; leads of 4 in, 102 mm, each by the maker's family page, 75 mm needed, ICD-02 section 8)", 1, "1.294", "Del City", "78325",
  "https://www.delcity.net/store/fuses-fuse-accessories/holders-circuit-taps/atc-ato-blade/inline-without-led/78325/", "'IN STOCK', '(1 MIN)'; $1.294 at 1 (read 2026-12-10; stock also through CI)", "O-003", "yes",
  "machine: 24 V positive lead at the jack (W01)", "Del City 78324, the same holder with 20 Ga leads, 5 A: too small for the 18 AWG runs, not a substitute; none read"),
 ("S-062", "ATO blade fuse 4 A 32 V, pink, Littelfuse 0287004.U (287 series, ADR-0019 decision 1), sold in tens", 10, "0.265", "Del City", "78045 (Littelfuse 0287004.U)",
  "https://www.delcity.net/store/fuses-fuse-accessories/taps/ato-atc/blade-atc-ato/78045/", "'IN STOCK'; 'Order in Multiples Of 10EA', $0.265 each at 10+ (read 2026-12-10; stock also through CI)", "O-003", "yes",
  "machine: the fuse (1) and two spares (ADR-0019)", "Littelfuse 0287004.PXCN, the same fuse in Littelfuse's pack numbering: 4 A, 32 V (RS 787-4158, Farnell 2137126; US price not read)"),
 ("S-063", "Pre-crimped JST XH-style 5-pin cable, single-ended, 200 mm, UL1007 24 AWG, BXCONN XH5P-24AWG-200-A1T (the Z-probe header's pigtail, W13 + W14, ADR-0019)", 5, "0.1746", "LCSC", "C53413417",
  "https://www.lcsc.com/product-detail/C53413417.html", "'InStock', 35 (read through CI 2026-12-29; it was 65 on 2026-12-10); minimum order not read, so 5 are bought, the multiple LCSC's sibling listing C47018671 states; ships from China", "O-003", "yes",
  "machine: board's Z-probe header to the cup and wall-end pairs", "hanxia HX XHB2.54-5P DT 200 mm 24 AWG single-ended, LCSC C47018671, $0.1573 at 5+, 60 in stock (read through CI 2026-12-10; XHB is JST's locking variant: its fit on the board's XH header is not checked) https://www.lcsc.com/product-detail/C47018671.html"),
 ("S-064", "Stepper motor cables, 4 pcs, 2 m, XH2.54 4-pin to 6-pin, white female terminals (ADR-0019: one per motor, three used)", 1, "29.66", "Newegg (PISKEKAT)", "9SIB38FKCG4253",
  "https://www.newegg.com/p/0PY-012A-002J8", "no stock wording; marketplace seller, 'Shipped by PISKEKAT'; the title calls the 6-pin end 'XH2.0' while the motors' socket is a 2.0 mm 6-pin whose family the motor pages do not name (read live 2026-12-29; Newegg refuses the CI runner)", "O-003", "yes",
  "B-002 (step 54, one in the mast loop); machine: lift, track and reach motors to the board", "same 4 pcs 2 m cable at Newegg seller TongHeQiaoShop, $27.70 on a stored copy of 2026-12-10 https://www.newegg.com/p/2VH-02UF-00084; R REIFENG's at NeweggBusiness, $31.80, 'Ships from United States' (read 2026-12-29; whether it sells to a person without a business account is not read) https://www.neweggbusiness.com/product/product.aspx?item=9b-2vh-02jp-005c5; partsbuilt's 1 m PH6 to XH2.54 cable (price not read) https://partsbuilt.com/cable-stepper-motor-ph-to-xh2-54-4-pin-1-meter"),
 ("S-065", "Female/female jumper wires, 20 x 150 mm, 28 AWG (7 x 36 AWG): socket jumpers at the Pi to the tray pairs (W21 to W23, six used, one end cut and folded into a 221-412)", 1, "1.95", "Adafruit", "1950",
  "https://www.adafruit.com/products/1950", "'In stock' (read through CI 2026-12-10)", "O-003", "yes",
  "machine: Pi header to the tray switch pairs", "Adafruit 266, 40 x 150 mm F/F https://adafruit.com/products/266 (price not read); the Freenove kit's jumpers Tyler owns (B-001)"),
 ("S-094", "Female/male jumper wires, strip of 10 x 300 mm, 28 AWG (7 x 36 AWG), 0.1 in contacts: two lengthen the screen's own power lead to the Pi (W19, T-0618)", 1, "1.95", "Adafruit", "5018",
  "https://www.adafruit.com/products/5018", "'In stock' (read 2027-01-01); 'a strip of 10 (1 piece each of ten rainbow colors)'", "O-003", "yes",
  "B-001 Part C step 18, if the screen's lead is short; machine: the screen's power lead to the Pi's pins 2 and 6",
  "Adafruit 1952, the same in a strip of 20, $3.95, 'In stock' (read 2027-01-01) https://www.adafruit.com/products/1952; SparkFun PRT-09385, 10 x 12 in, 26 AWG, $4.95, 'In stock' (read 2027-01-01) https://www.sparkfun.com/jumper-wires-premium-12-m-f-pack-of-10.html"),
 ("S-066", "Silicone wire 18 AWG, red, 3 m, Lynxmotion AWG18-RED-3M (every 24 V positive run, ADR-0019 decision 2: about 3 m)", 2, "2.38", "RobotShop", "RB-Gog-57",
  "https://www.robotshop.com/products/red-silicon-wire-awg18-3m", "'In stock, 4 units' (stock from a page summary); USD in the page metadata; strand count not stated (read 2026-12-10; RobotShop refuses the CI runner)", "O-003", "yes",
  "machine: 24 V positive runs and the regulator's 5 V output", "Remington Industries 18UL1429STRRED25, 25 ft, 19/30 strand, $28.15 at Zoro G407452669 https://zoro.com/remington-industries-18-awg-gauge-ul1429-stranded-hook-up-wire-150v-00660-diameter-red-25-ft-length-18ul1429strred25/i/G407452669"),
 ("S-067", "Silicone wire 18 AWG, black, 3 m, Lynxmotion AWG18-BLACK-3M (every 24 V negative run, ADR-0019 decision 2: about 3 m)", 2, "2.34", "RobotShop", "RB-Gog-51",
  "https://www.robotshop.com/products/black-silicon-wire-awg18-3m", "'In stock, 63 units' (stock from a page summary); USD in the page metadata; strand count not stated (read 2026-12-10)", "O-003", "yes",
  "machine: 24 V negative runs and the regulator's 5 V output", "Consolidated 18 AWG stranded black 25 ft, 16 x 30, $6.98 at Parts Express 101-720 (stored copy of unknown date, read 2026-12-10) https://parts-express.com/Consolidated-Stranded-18-AWG-Hook-Up-Wire-25-ft.-Black-UL-Ra-101-720"),
 ("S-068", "Silicone wire 24 AWG, black, 3 m, Lynxmotion AWG24-BLACK-3M, 1.51 mm OD (switch and signal pairs, fixed or moving, ADR-0019 decision 2: 23.9 m in eleven pairs, one colour, and the light strips' leads, 1.4 m, T-0478; must have 26 strands or more, ICD-02 section 8: the page gives no count, so count them on arrival)", 9, "1.45", "RobotShop", "RB-Gog-52",
  "https://www.robotshop.com/products/black-silicon-wire-awg24-3m", "'In stock, 50 units' (stock from a page summary); USD in the page metadata; 'Price includes Tariffs (in USA)'; strand count not stated, nor on the red one's page (read 2026-12-25)", "O-003", "yes",
  "B-002 (step 54, three of the machine's pairs); machine: switch and signal pairs (labels carry the meaning, so one colour)", "Pololu 2630 / 2632, 24 AWG black / red, 60 ft, UL1007, 11 strands (not fine-strand), $10.95 each, no stock wording (read 2026-12-10) https://www.pololu.com/product/2630; SparkFun's silicone 24 AWG PRT-13077 is retired (404 through CI, 2026-12-10)"),
 ("S-069", "Self-laminating wrap-around cable labels, US Letter sheets for a laser printer, 25 sheets / 800 labels, Mr-Label LA500070 (ADR-0019 section 5: 46 labels, W01 to W23 at both ends)", 1, "24.99", "Mr-Label", "LA500070",
  "https://mr-label.com/product/mr-label-self-laminating-wrap-around-cable-labels-us-letter-sheets-letter-sheet-laser-printer-only-for-wire-marking-identification", "'InStock' in the page data, no count; the 25-sheet choice is LA500070 at $24.99 (read through CI 2026-12-29); shipping cost not shown before the cart; label 57.2 x 25.4 mm, print area 25.4 x 19.1 mm, for cables from 6.1 to 12.1 mm: on our thinner pairs the white area laps over itself, so print the text in one line at its edge next to the clear part; moved from the same maker's eBay listing, whose page no reader could open live (T-0540)", "O-003", "yes",
  "machine: both ends of every lead", "the same LA500070 from the maker on eBay, $34.29 with free US shipping (the row until T-0540, a stored copy of unknown date) https://ebay.com/itm/144401842492; Brady LAT-48-361-1 LaserTab self-laminating, 1 x 0.5 in, 9 sheets, $74.59 at Zoro G008583274 https://www.zoro.com/brady-lasertab-self-lam-polyester-lbls-1-in-h-x-05-in-w-white-clear-9pk-lat-48-361-1/i/G008583274/"),
 # The small mechanical parts (T-0205): fasteners, pins, belt, shim, feet, glue, compound, tap, ties. Read 2026-12-11 on
 # the seller's page by this run's page reader (Zoro refuses the CI runner) or through CI (ServoCity, Adafruit); Zoro
 # pages show no stock wording, so every Zoro line is on "Re-read before ordering" through S-005's line.
 ("F-007", "Socket head cap screw M2 x 0.4 x 5 mm, DIN 912, 18-8 stainless, 50 pack: reach rail to the beam (10) and pick head mount to the rail carriage (4), M2 x 5 by T-0202; the pad screw behind the top rail (1, T-0328); the joint frames' struts, two each (6, T-0332)", 1, "3.17", "Monster Bolts", "SHCS - SA2 M02 x 005.0050",
  "https://monsterbolts.com/products/m2-socket-head-cap-screws-stainless-steel-a2-18-8", "available, 50 in the pack (read through CI 2026-12-29); ships from Milton, Florida; moved from Zoro, whose page no reader could open again (T-0533)", "O-003", "yes",
  "machine: reach rail (10), carriage (4), top rail's pad screw (1), three joint frames' struts (6)", "Zoro G1075934 (Zoro Select M55050.020.0005), $4.95 in 316 (read 2026-12-11, its page not readable since) https://www.zoro.com/zoro-select-m2-040-socket-head-cap-screw-socket-plain-316-stainless-steel-5-mm-length-50-pk-m550500200005/i/G1075934; Foreverbolt FB3MSHCS245P50, M2 x 5 316, 50 pack $16.69 https://www.zoro.com/foreverbolt-m2-040-socket-head-cap-screw-socket-nl-19-316-stainless-steel-5-mm-length-50-pk-fb3mshcs245p50/i/G215821084/"),
 ("F-008", "Socket head cap screw M2 x 0.4 x 10 mm, DIN 912, 18-8 stainless, 50 pack: pick head switch (2), Z home cradle (2, drawn as button heads: T-0205 buys socket heads), pick head cage (1), the cart's wall-end switch (2, T-0305), the X home switch (2, T-0373), the reach's home switch (2, T-0417), the mast loop's foot (2, T-0406), the camera on its posts (4, T-0478)", 1, "4.31", "Monster Bolts", "SHCS - SA2 M02 x 010.0050",
  "https://monsterbolts.com/products/m2-socket-head-cap-screws-stainless-steel-a2-18-8", "available, 50 in the pack (read through CI 2026-12-29); ships from Milton, Florida; moved from Zoro, whose page no reader could open again (T-0533)", "O-003", "yes",
  "B-001 (the camera, 4), B-002 (the pick head, 3); machine: pick head (3), Z home cradle (2), wall-end switch (2), X home switch (2), reach home switch (2), mast loop's foot (2), camera (4)", "Zoro G5333447 (Zoro Select M51050.020.0010), $4.29 (read 2026-12-11, its page not readable since) https://zoro.com/zoro-select-m2-040-socket-head-cap-screw-plain-stainless-steel-10-mm-length-50-pk-m510500200010/i/G5333447; Zoro Select M55050.020.0010, the same in 316, 50 pack $5.49 https://zoro.com/zoro-select-m2-040-socket-head-cap-screw-plain-stainless-steel-10-mm-length-50-pk-m550500200010/i/G0312042"),
 ("F-009", "Hex nut M2 x 0.4, A2 stainless, DIN 934 (1.6 mm high), 50 pack: pick head (3, T-0060), Z home cradle (2, T-0182), the wall-end switch (2, T-0305), the X home switch (2, T-0373), the reach's home switch (2, T-0417) and the mast loop's foot (2, T-0406)", 1, "1.86", "Monster Bolts", "Nuts - D934 SA2 M02.0050",
  "https://monsterbolts.com/products/nuts-din934-a2", "available, 50 in the pack (read through CI 2026-12-29); ships from Milton, Florida; moved from Zoro, whose page no reader could open again (T-0533)", "O-003", "yes",
  "B-002 (the pick head, 3); machine: pick head (3), Z home cradle (2), wall-end switch (2), X home switch (2), reach home switch (2), mast loop's foot (2)", "Zoro G5327156 (Zoro Select M51080.020.0001), $2.25 (read 2026-12-11, its page not readable since) https://zoro.com/zoro-select-hex-nut-m2-040-a2-stainless-steel-not-graded-plain-160-mm-ht-50-pk-m510800200001/i/G5327156"),
 ("F-010", "Socket set screw M2 x 0.4 x 8 mm, cup point (ISO 4029 / DIN 916), 18-8 stainless, 10 pack: the tray noses that press the hidden switches (M2 x 8, T-0228)", 1, "3.76", "Monster Bolts", "Set - SA2 M02 x 008.0010",
  "https://monsterbolts.com/products/socket-set-cup-a2-m2", "available, 10 in the pack (read through CI 2026-12-29); ships from Milton, Florida; moved from Zoro, whose page no reader could open again (T-0533)", "O-003", "yes",
  "B-002 step 31 (the tray's nose); machine: tray noses (3)", "Zoro G9977091 (Zoro Select M51260.020.0008), $10.79 for 100 (read 2026-12-11, its page not readable since) https://www.zoro.com/zoro-select-set-screw-m2-x-040mm-8mm-l-pk100-m512600200008/i/G9977091; Newport Fasteners 878208-100, DIN 916 M2 x 8 A2-70, 100 pack $125.99 https://www.zoro.com/newport-fasteners-socket-set-screw-cup-point-din-916-m2-04-x-8mm-stainless-steel-a2-70-hex-socket-100pk-878208-100/i/G206333961/"),
 ("F-011", "Phillips flat (countersunk) machine screw M2.5 x 0.45 x 6 mm, 18-8 stainless, 100 pack (DIN 965 form): the back pair of the reach motor's face screws (ADR-0016 C7)", 1, "4.49", "Zoro", "G9903750 (Zoro Select M51300.025.0006)",
  "https://www.zoro.com/zoro-select-m25-045-x-6-mm-phillips-flat-machine-screw-plain-18-8-stainless-steel-100-pk-m513000250006/i/G9903750/", "no stock wording on the page", "O-003", "yes",
  "machine: reach motor mount, back pair (2)", "Aspen Fasteners M2.5 x 6 DIN 7991 hex-socket flat head, A4 (price not read) https://www.aspenfasteners.com/m2-5-0-45-x-6mm-din-7991-iso-10642-metric-flat-head-socket-cap-screws-a4-stainless-steel/"),
 ("F-012", "Thread-cutting screw for plastic, M2.5 x 6 mm, pan head, Torx, zinc, 25 pack: the Pi (4) and the vacuum sensor (2) into printed bosses (T-0183)", 1, "10.15", "Zoro", "G0661936 (Zoro Select 1PY19)",
  "https://www.zoro.com/zoro-select-thread-cutting-screw-m25-x-6-mm-trivalent-clear-chromate-zinc-steel-pan-head-torx-drive-25-pk-1py19/i/G0661936/", "no stock wording on the page", "O-003", "yes",
  "machine: Pi (4), vacuum sensor (2)", "Zoro Select M2.5 x 5 of the same screw, 25 pack https://www.zoro.com/zoro-select-thread-cutting-screw-m25-x-5-mm-trivalent-clear-chromate-zinc-steel-pan-head-torx-drive-25-pk-1py16/i/G2697012/ (price not read)"),
 ("F-017", "Phillips flat (countersunk) machine screw M2.5 x 0.45 x 10 mm, 18-8 stainless, 100 pack (ISO 7046 / DIN 965, head 4.7 x 1.5 mm): the reach motor mount's flange to the root block (2, ADR-0016 C7)", 1, "4.99", "Zoro", "G9903629 (Zoro Select M51300.025.0010)",
  "https://zoro.com/zoro-select-m25-045-x-10-mm-phillips-flat-machine-screw-plain-18-8-stainless-steel-100-pk-m513000250010/i/G9903629", "no stock wording on the page", "O-003", "yes",
  "B-002 stage 2 (step 54); machine: reach motor mount's flange (2)", "The same in 316, DIN 965, 50 pack $2.79 but 'Sold in multiples of 5 pks for $13.95' (read 2026-12-22) https://www.zoro.com/zoro-select-m25x045-x-10-mm-phillips-flat-machine-screw-passivated-stainless-steel-50-pk-32-mpf-25-10/i/G316462049/"),
 ("F-018", "Thin hex nut M2.5 x 0.45, DIN 439B, 18-8 stainless, 5 mm across flats, 1.6 mm high, 50 pack: in the root block's slots, behind the reach motor mount's flange (2, ADR-0016 C7)", 1, "2.99", "Zoro", "G2041155 (Zoro Select JN9X00250-050P1)",
  "https://www.zoro.com/zoro-select-jam-nut-m25-045-gr-a2-ss-plain-pk50-6cb38/i/G2041155/", "no stock wording on the page", "O-003", "yes",
  "B-002 stage 2 (step 54); machine: reach motor mount's flange (2)", "Ampg NUT930M2.5C, full nut ISO 4032, 2 mm high, 316, $5.29 each, 'Sold in multiples of 2 for $10.58' (read 2026-12-22) https://www.zoro.com/ampg-hex-nut-m25-045-316-stainless-steel-not-graded-plain-2-mm-ht-nut930m25c/i/G6296241/"),
 ("F-019", "Socket head cap screw M2.5 x 0.45 x 6 mm, DIN 912, black oxide steel, 100 pack (head 4.5 x 2.5 mm): the front pair of the reach motor's face screws (2, ADR-0016 C7)", 1, "4.25", "Zoro", "G1272765 (Zoro Select M07000.025.0006)",
  "https://www.zoro.com/zoro-select-m25-045-cylindrical-socket-head-cap-screw-6-mm-l-100-pk-m070000250006/i/G1272765/", "no stock wording on the page", "O-003", "yes",
  "machine: reach motor mount, front pair (2)", "Accu SSCF-M2.5-6-A2, stainless (price not read) https://accu-components.com/us/metric-cap-head-screws/3804-SSCF-M2-5-6-A2"),
 ("F-020", "Socket head cap screw M5 x 0.8 x 20 mm, DIN 912, 18-8 stainless, 50 pack (head 8.5 x 5 mm): the mast in the cart bridge's foot, into two F-001 tee nuts, on F-023 washers (2, T-0248, T-0286)", 1, "3.79", "Zoro", "G5346853 (Zoro Select M51050.050.0020)",
  "https://www.zoro.com/zoro-select-m5-080-socket-head-cap-screw-socket-plain-18-8-stainless-steel-20-mm-length-50-pk-m510500500020/i/G5346853/", "no stock wording on the page", "O-003", "yes",
  "B-002 step 36 (j) and stage 2 (the rig's printed parts to tee nuts); machine: mast to the cart bridge (2)", "Zoro Select SC22050200-14-100P1, the same in zinc plated steel, 100 pack $11.69 (read 2026-12-22) https://www.zoro.com/i/G0690383/"),
 ("F-021", "Socket head cap screw M3 x 0.5 x 8 mm, DIN 912, 18-8 stainless, 50 pack (head 5.5 x 3 mm): the track motor to its printed mount (4, T-0190), 4.8 mm of plate under the head", 1, "1.29", "Zoro", "G5337324 (Zoro Select M51050.030.0008)",
  "https://zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-8-mm-length-50-pk-m510500300008/i/G5337324", "no stock wording on the page", "O-003", "yes",
  "machine: track motor mount (4)", "Zoro Select M55050.030.0008, the same in 316, 50 pack (price not read) https://www.zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-8-mm-length-50-pk-m550500300008/i/G0770752/"),
 ("F-022", "Flat washer M3, DIN 125-1A, 18-8 stainless, 50 pack: 7 mm outside, as C7 assumes, 3.38 inside, 0.45 to 0.55 thick: under the lift motor's three screws (3, ADR-0016 C7, T-0286), the root block's two M3 x 16 (2, T-0358) and the beam's two M3 x 10 (2, T-0408)", 1, "1.39", "Zoro", "G5355725 (Zoro Select M51420.030.0001)",
  "https://zoro.com/zoro-select-flat-washer-for-screw-size-m3-stainless-steel-plain-finish-50-pk-m514200300001/i/G5355725", "no stock wording on the page", "O-003", "yes",
  "B-002 stage 2 (the lift rig, 8); machine: lift motor to the bridge's shelf (3), root block to the lift plate (2), beam on the left column (2)", "Zoro Select M55420.030.0001, the same in 316, 50 pack $1.59 (read 2026-12-22) https://zoro.com/zoro-select-flat-washer-for-screw-size-m3-stainless-steel-plain-finish-50-pk-m554200300001/i/G5323647"),
 ("F-023", "Flat washer M5, DIN 125-1A, 18-8 stainless, 50 pack: 10 mm outside, as C7 assumes, 5.48 inside, 0.9 to 1.1 thick: under the mast's two screws in the bridge's foot (2, ADR-0016 C7, T-0286)", 1, "1.59", "Zoro", "G5355752 (Zoro Select M51420.050.0001)",
  "https://zoro.com/zoro-select-flat-washer-for-screw-size-m5-stainless-steel-plain-finish-50-pk-m514200500001/i/G5355752", "no stock wording on the page", "O-003", "yes",
  "B-002 stage 2 (the lift rig, 4); machine: mast to the cart bridge (2)", "Midwest Fastener 55152, 10 mm outside, 100 pack $6.99 but 'Sold in multiples of 2 pks for $13.98' (read 2026-12-22) https://www.zoro.com/midwest-fastener-flat-washer-for-screw-size-m5-18-8-stainless-steel-100-pk-55152/i/G902519461/; not a DIN 9021 washer, 15 mm outside, which the 10.5 mm counterbore refuses"),
 ("F-024", "Button head socket cap screw M4 x 0.7 x 10 mm, ISO 7380, black oxide steel, 100 pack (head 7.6 x 2.2 mm): the root block's lip to the bought lift plate's own 5.1 mm holes (2, ADR-0016 C7 item 8)", 1, "5.89", "Zoro", "G2651367 (Zoro Select M07151.040.0010)",
  "https://www.zoro.com/zoro-select-m4-070-button-socket-head-cap-screw-10-mm-l-100-pk-m071510400010/i/G2651367", "no stock wording on the page (read by T-0318, 2026-12-22)", "O-003", "yes",
  "B-002 stage 2 (the lift rig, 2); machine: root block to the lift plate (2)", "Newport Fasteners 599094-100, the same size in zinc plated alloy steel, 100 pack $48.99 (read 2026-12-23) https://www.zoro.com/newport-fasteners-m4-070-socket-head-cap-screw-zinc-plated-alloy-steel-10-mm-length-100-pk-599094-100/i/G206344271/"),
 ("F-025", "Hex nut M4 x 0.7, 18-8 stainless, 7 mm across flats, 3.2 mm high, 50 pack: behind the lift plate, on F-024 (2, ADR-0016 C7 item 8)", 1, "1.15", "Zoro", "G5337595 (Zoro Select M51080.040.0001)",
  "https://www.zoro.com/zoro-select-hex-nut-m4-070-18-8-stainless-steel-not-graded-plain-320-mm-ht-50-pk-m510800400001/i/G5337595", "no stock wording; price read on Zoro's M4 nut listing (https://www.zoro.com/kbmt/m4-hex-nut/), the page itself by T-0318 on 2026-12-22 at the same price", "O-003", "yes",
  "B-002 stage 2 (the lift rig, 2); machine: root block to the lift plate (2)", "Zoro Select M55080.040.0001, the same in 316, 50 pack $3.79 (read 2026-12-23) https://www.zoro.com/zoro-select-hex-nut-m4-070-316-stainless-steel-not-graded-plain-320-mm-ht-50-pk-m550800400001/i/G1304152/"),
 ("F-026", "Button head socket cap screw M5 x 0.8 x 20 mm, ISO 7380, 18-8 stainless, 50 pack (head 9.5 x 2.8 mm, 3 mm key): the cart bridge's stem through the bought cart plate's own middle hole, nothing drilled (1, ADR-0016 C7 item 9)", 1, "3.59", "Zoro", "G1777072 (Zoro Select M51030.050.0020)",
  "https://www.zoro.com/zoro-select-m5-080-socket-head-cap-screw-button-plain-18-8-stainless-steel-20-mm-length-50-pk-m510300500020/i/G1777072", "no stock wording on the page", "O-003", "yes",
  "machine: cart bridge to the cart plate (1)", "Zoro Select M07151.050.0020, the same in zinc plated steel, 100 pack (price not read) https://www.zoro.com/zoro-select-m5-080-socket-head-cap-screw-button-zinc-plated-steel-20-mm-length-100-pk-m071510500020/i/G2651227; not F-020, whose 5 mm head does not fit under the bins"),
 ("F-027", "Hex nut M5 x 0.8, DIN 934, A2 stainless, 8 mm across flats, 4 mm high, 50 pack: in the pocket of the cart bridge's stem, on F-026 (1, ADR-0016 C7 item 9)", 1, "2.69", "Zoro", "G5337832 (Zoro Select M51080.050.0001)",
  "https://www.zoro.com/zoro-select-hex-nut-m5-080-a2-stainless-steel-not-graded-plain-4-mm-ht-50-pk-m510800500001/i/G5337832/", "no stock wording on the page", "O-003", "yes",
  "machine: cart bridge to the cart plate (1)", "none read"),
 ("F-028", "Shim ring 3 x 5 x 0.5 mm, DIN 988, stainless, 50 pack: under each of the reach's three idlers, against the bearing's inner ring only (3, ADR-0016 Amendment 3 C9 item 4); an M3 washer (F-022) is too wide and rubs on the shield", 1, "5.89", "KB-3D", "SS-3505-50",
  "https://kb-3d.com/store/inserts-fasteners-adhesives/3009-3x5x05mm-shim-ring-washer-pack-of-50-din988-1635423113345.html", "'In stock 57 Items', 'Ready To Ship'; the title and the body say 3 x 5 x 0.5 mm, a hidden page description says 5 x 7: check the size on the cart", "O-003", "yes",
  "machine: reach idlers (3)", "VXB's 3 x 5 kit, 40 pieces of which 10 are 0.5 mm, A2 stainless, $49.98, from a seller already in the order https://vxb.com/products/shim-washers-stainless-steel-3x5-precision-spacer"),
 ("F-029", "Flat head machine screw #6-32 x 1/4 in, 82 degree countersunk, Phillips #2, fully threaded, 18-8 stainless, 100 pack (head 6.05 to 6.65 mm across, up to 2.1 high): the valve to the board deck from below, its heads flush, the track chain passes 0.6 mm under them (2, T-0541)", 1, "3.29", "Zoro", "G2598915 (Zoro Select U51300.013.0025)",
  "https://www.zoro.com/zoro-select-6-32-x-14-in-phillips-flat-machine-screw-plain-18-8-stainless-steel-100-pk-u513000130025/i/G2598915/", "no stock wording on the page", "O-003", "yes",
  "machine: valve to the board deck (2)", "Albany County Fasteners, the same size sold singly at about $0.03, a parcel of its own (read 2026-12-30) https://www.albanycountyfasteners.com/Phillips-Flat-Head-Machine-Screw-6-32-Stainless-p/1700000.htm; not a pan or button head, which the chain would meet"),
 ("F-014", "Dowel pin 3 x 10 mm, A4 stainless, 10 pack: the reach's tip idler pin, pressed through the flat (T-0168)", 1, "3.19", "Zoro", "G3411759 (Zoro Select M55580.030.0010)",
  "https://www.zoro.com/i/G3411759/", "no stock wording on the page", "O-003", "yes",
  "machine: reach tip idler (1)", "Zoro Select M39070.030.0010, plain steel, 50 pack $5.19 https://www.zoro.com/i/G3424657/"),
 ("F-015", "Dowel pin 3 x 16 mm, A4 stainless, 10 pack: the reach's two corner idler pins (T-0168)", 1, "3.35", "Zoro", "G3411725 (Zoro Select M55580.030.0016)",
  "https://www.zoro.com/i/G3411725/", "no stock wording on the page", "O-003", "yes",
  "machine: reach corner idlers (2)", "Zoro Select M39070.030.0016, plain steel, 50 pack $4.79 https://www.zoro.com/i/G3424620/"),
 ("F-016", "Dowel pin 2 x 10 mm, stainless (grade A1 on the page), 10 pack: the top-rail roller's axle, DIN 6325 drawn (ADR-0016 Amendment 2, T-0147)", 1, "2.75", "Zoro", "G3414148 (Zoro Select M51580.020.0010)",
  "https://zoro.com/zoro-select-pin-stainless-steel-a2-2mm-dia-pk10-m515800200010/i/G3414148", "no stock wording on the page; the slug says A2, the page's grade A1", "O-003", "yes",
  "machine: top-rail roller (1)", "Zoro Select M39078.020.0010, hardened steel, 25 pack $4.95 https://www.zoro.com/i/G3423631/"),
 ("S-070", "GT2 timing belt, 2 mm pitch, 6 mm wide, Gates LL-2GT-6 RF (reinforced), sold per 100 mm and cut to the length ordered, so 50 make 5 m: the reach's open loop, 470 mm, 235 teeth (T-0168; ADR-0016 Amendment 3 C9)", 50, "0.49", "West3D", "GAT0072",
  "https://west3d.com/products/gates-gt2-open-belt-ll-2gt-6-6mm-wide-voron-v0-v1-v2-switchwire", "'InStock' in the page data, 7,885 units on the shop's belt page (read through CI 2026-12-25); 'quantity of 10 = 1000mm'; a cut belt cannot be returned", "O-003", "yes",
  "B-002 (the belt weighed and heard, its clamp pulled: steps 46 to 48); machine: reach belt", "goBILDA 3426-0006-0005, 5 m, $14.99 at ServoCity (the row until T-0214, read 2026-12-11) https://www.servocity.com/2mm-pitch-gt2-timing-belt-6mm-width-5-meter-cut-length/; GT2 6 mm belt by the metre at 3D Printing Canada, CAD 4.95 a metre, ships from Canada https://3dprintingcanada.com/products/gt2-6mm-timing-belt-1-metre; Adafruit 1184 is 'No longer stocked' (T-0204)"),
 ("S-071", "Shim stock, 0.020 in (0.51 mm) cold-rolled low-carbon steel, full hard, 6 x 100 in roll, Precision Brand 16590: the strip under the reach rail, about 150 x 7 mm, the rail's width (ADR-0016 Amendment 3; cad/parts/beam_root.py)", 1, "12.15", "Zoro", "G2764221 (Precision Brand 16590)",
  "https://www.zoro.com/precision-brand-shim-stock-roll-cold-low-steel-00200-in-16590/i/G2764221/", "no stock wording on the page", "O-003", "yes",
  "machine: reach rail shim", "Precision Brand 16585, the same 0.020 in, two 6 x 25 in pieces, $13.19 https://zoro.com/precision-brand-shim-stock-cold-low-stl-00200-in-pk2-16585/i/G3104997"),
 ("S-072", "Rubber bumper feet, pack of 4, about 8 mm across and 4 mm tall, Adafruit 550: the pump's four feet in their printed collars (T-0089; T-0183 drew 10 x 5 mm feet, a size nobody looked up)", 2, "0.95", "Mouser", "485-550",
  "https://www.mouser.com/ProductDetail/Adafruit/550?qs=GURawfaeGuDZ2HUJ4kae7A%3D%3D", "70, 'Can Ship Immediately' (read 2026-12-29); moved from Adafruit, 'Out of stock' the same day (T-0502)", "O-003", "yes",
  "machine: pump feet (4)", "the same pack at its maker, Adafruit 550, $0.95, 'Out of stock' 2026-12-29 https://www.adafruit.com/products/550"),
 ("S-073", "Instant adhesive (cyanoacrylate) gel, Loctite Super Glue Gel 1255800, two packs of 2 tubes of 0.07 oz (sold in pairs of packs): the twelve printed magnet keepers in the top rail (T-0124), the cover magnets and the five window panes (T-0612)", 2, "4.59", "Zoro", "G4436890 (Loctite 1255800)",
  "https://www.zoro.com/loctite-glue-gel-007-oz-tube-2-pk-1255800/i/G4436890/", "no stock wording on the page; sold in multiples of 2 packs (read 2026-12-29)", "O-003", "yes",
  "machine: magnet keepers and seats, window panes", "Gorilla 7820002, 2 tubes of 0.1 fl oz, $4.49 on Zoro (read 2026-12-11, its page not readable since) https://www.zoro.com/gorilla-glue-instant-adhesive-super-glue-gel-series-01-fl-oz-tube-2-pk-7820002/i/G911934866/, or $6.59 at Good's Store, available (read through CI 2026-12-29) https://goodsstores.com/products/high-strength-gorilla-super-glue-gel-2-pk-7820002; Loctite 235495 super glue gel 2 g, $2.29 each but sold in fours ($9.16) https://zoro.com/loctite-2-gm-super-glue-cyanoacrylate-super-glue-gel-235495/i/G7781535"),
 ("S-074", "Retaining compound, Loctite 641 (bearing fit, medium strength), 10 ml bottle: a drop on each idler pin under its bearings (ADR-0016 Amendment 3 C6, T-0203)", 1, "38.69", "Zoro", "G6219927 (Loctite 233546)",
  "https://www.zoro.com/loctite-retaining-compound-641-1700-psi-10ml-233546/i/G6219927", "no stock wording on the page", "O-003", "yes",
  "machine: reach idler pins (3)", "the same 10 ml bottle from Farnell 1370135 (price not read in USD) https://il.farnell.com/loctite/641-10ml/loctite-641-bearing-10ml-bottle/dp/1370135"),
 ("S-088", "Reusable thread locker, Vibra-Tite VC-3 Threadmate, 5 ml tube, comes off with hand tools: the five screws of ADR-0016 C7 items 8 and 9, all through or beside printed plastic. Brush it on the screw's thread and let it DRY before the screw goes in (30 minutes at least, better overnight): wet, its solvent attacks PETG, and a liquid Loctite can crack plastic (T-0350)", 1, "6.69", "Zoro", "G6282127 (Vibra-Tite 21305)",
  "https://www.zoro.com/vibra-tite-reusable-threadlocker-vibra-tite-vc-3-red-high-liquid-016-fl-oz-tube-21305/i/G6282127/", "no stock wording on the page", "O-003", "if-not-owned",
  "machine: cart bridge (1 x F-026), root block (2 x F-004), its lip (2 x F-024)", "the same 21305 at JD Industrial Supply, $6.49, 'In stock', a parcel of its own (read 2026-12-29) https://www.jdindustrialsupply.com/products/vibra-tite-vc-3; Loctite 222MS low strength, 10 ml, $19.75, on the metal threads only and wiped off the plastic https://www.zoro.com/loctite-threadlocker-222ms-10ml-bottle-purple-135333/i/G2703802/"),
 ("S-075", "Hand tap M5 x 0.8, HSS, 4-flute taper (tap drill 4.2 mm), Drill America T/AT5X.8: cuts the M5 threads in the printed plunger's ports (T-0060); a tool", 1, "8.69", "Zoro", "G1857100 (Drill America T/AT5X.8)",
  "https://zoro.com/drill-america-m5x8-hss-metric-4-flute-taper-hand-tap-tap-thread-size-m5-x-08-tat5x8/i/G1857100", "no stock wording on the page", "O-003", "yes",
  "B-002 (the head's two M5 ports, before the cup and fitting); tool: M5 ports of the pick head plunger", "Kodiak 5510945 M5 x 0.8 HSS hand tap $10.15 https://www.zoro.com/kodiak-cutting-tools-m5x08-high-speed-steel-standard-hand-tap-metric-5510945/i/G8575159/"),
 ("S-082", "Hand tap M3 x 0.5, high speed steel, 3-flute taper (tap drill 2.5 mm), Drill America DWTT3X.5: cuts two threads in the bought 3 mm aluminium lift plate (ADR-0016 C7 item 8); a tool", 2, "5.35", "Zoro", "G1847687 (Drill America DWTT3X.5)",
  "https://www.zoro.com/drill-america-m3-x-5-hss-3-flute-taper-tap-dwtt3x5/i/G1847687/", "no stock wording on the page; 'Sold in multiples of 2 for $10.70'", "O-003", "if-not-owned",
  "tool: the lift plate's two M3 holes", "Drill America DWTCS3X.5P, a carbon steel plug tap, $2.15 but 'Sold in mult. of 5 for $10.75' (read on a listing, 2026-12-23) https://www.zoro.com/drill-america-m3-x-5-carbon-steel-3-flute-plug-tap-dwtcs3x5p/i/G922702782/"),
 ("S-076", "Cable ties, 4 in long, 3/32 in wide, 18 lb, black UV-resistant nylon 6/6, 100 pack, Gardner Bender 46-104UVB: the tee through its 3 x 12 mm deck slots (T-0183; the valve has screws, T-0541), the wires at their connectors, the cables and the tube along the lift and the cart (T-0443), and the four ends of the two cable chains, two loops each: a loop at the track chain is two ties hooked together (T-0406, T-0423)", 1, "3.75", "Zoro", "G4879826 (Gardner Bender 46-104UVB)",
  "https://www.zoro.com/gardner-bender-cable-tie-4-in-l-1316-in-max-bundle-dia-black-nylon-66-18-lb-strength-100-pk-46-104uvb/i/G4879826/", "no stock wording on the page", "O-003", "yes",
  "B-002 (the belt's test pieces, 4; the mast loop's ends, 4); machine, by the guide's steps: tee (2), USB cable (1), wires at the lever connectors (18), cable chains' ends (12), cables along the lift and the cart (12), the motor cables' coil (1)", "Monoprice 5755, 4 in, 100 pack $0.83 but sold in nines ($7.47), width not stated https://www.zoro.com/monoprice-cable-tie-4-in-l-black-nylon-18-lb-strength-100-pk-5755/i/G8788766/"),
 # The photo station's polarisers and B-001's power meter (T-0231; T-0208, T-0146).
 ("S-078", "Polarising film, two 3 x 3 in (76 mm) squares, United Scientific PLF030 (crossed polarisers, ADR-0013 Amendment 1: two 5 x 75 mm strips cut from one square for the strips' seats, a lens piece from the other; 'linear' not stated by the seller)", 1, "14.59", "Zoro", "G6394343 (MFR PLF030)",
  "https://www.zoro.com/united-scientific-polarizing-film-3x-3-pk-2-plf030/i/G6394343/", "price read 2026-12-11; stock not shown on page; listed '$7.30/ea', pack of 2", "O-003", "yes",
  "B-001 Part A (steps 7, 7b, 7d); machine: photo station, over both strips and the lens",
  "Edmund Optics 29-494, 100 x 100 mm linear polarising film XP42-40, 0.40 mm, crossed transmission < 0.004 %, $47.75, '2 In Stock' (read 2026-12-11 through a page summary) https://www.edmundoptics.com/p/100-x-100mm-linear-polarizing-film-xp42-40/52988/"),
 ("S-079", "USB-C inline power meter with OLED, Adafruit 6271 Mini OLED USB C Power Analyzer: volts, amps, watts, mAh, and records the maximum current (4-30 V, 0-12 A)", 1, "14.95", "Adafruit", "6271",
  "https://www.adafruit.com/product/6271", "'In stock' (read through CI and in a session 2026-12-25); peak-current record and ranges read on Core Electronics' page for the same product", "O-003", "optional",
  "B-001 Part C step 20 (the Pi's peak 5 V current)", "the same meter at Jameco 2884231, $19.55 (the row until T-0214, read 2026-12-11) https://www.jameco.com/z/6271-Adafruit-Industries-Mini-OLED-USB-C-Power-Analyzer_2884231.html; any USB-C inline meter that records peak current; without one B-001 step 20 records only get_throttled"),
 # The cover loop (ADR-0005 Amendment 2, ICD-02 section 6; T-0232).
 ("S-042", "Cover reed sensor, Littelfuse 59010-1-T-02-F: 3 x 9 mm over-moulded reed, normally open, class T (10-15 AT), 300 mm of 30 AWG PTFE leads, untinned (ADR-0005 Amendment 2: one per cover, 2N + 2 = 8 in the MVP, two spare)", 10, "9.629", "DigiKey", "59010-1-T-02-F-ND",
  "https://www.digikey.com/en/products/detail/littelfuse-inc/59010-1-T-02-F/59010-1-T-02-F-ND/1237229",
  "$9.629 each at 10, $11.03 at 1, 'In-Stock: 308', factory lead time 31 weeks (US page through a page summary, 2026-12-29; it was 345 on 2026-12-10; the page refuses the CI runner)", "O-003", "yes",
  "B-002 steps 43-44 (the eight reeds, then into the machine); machine: cover loop, one per lid and back cover", "Newark 34M0786, the same part, $9.44 each at 10, 145 in stock (page summary, 2026-12-29) https://www.newark.com/littelfuse/59010-1-t-02-f/reed-proximity-sensor-4-5mm-175vdc/dp/34M0786; LCSC C17300566, the same part, $13.1543, 6 in stock: four short (read through CI 2026-12-11) https://www.lcsc.com/product-detail/C17300566.html; SparkFun COM-10601 insulated reed $3.50 (read through CI 2026-12-11; 20-25 AT, 16 mm long, no distance published: re-run lanes/elec/scripts/cover_sensor.py and lengthen four seat types first) https://www.sparkfun.com/reed-switch-insulated.html; not Future Electronics (0 in stock, minimum 500, 31 weeks, read 2026-12-11)"),
 ("S-077", "Stranded hook-up wire, 28 AWG, black, 90 ft (27 m) spool, Pololu 2610 (PCX): 7 x 0.127 mm strands, 1.2 mm OD, UL 1007 (the cover loop, ICD-02 section 6: 10.80 m at three columns and 0.2 m of bridges, 13.45 m and 0.25 at four)", 1, "9.95", "Pololu", "2610",
  "https://www.pololu.com/product/2610", "'InStock' in the page data, no count shown (read through CI 2026-12-11); specification from the page's table (read 2026-12-11)", "O-003", "yes",
  "B-002 steps 43-44 (about 2 m, or thin wire you own); machine: the cover loop's wires (ICD-02 section 6, W15)", "Remington Industries 28UL1429STRBLA100, 28 AWG, 100 ft, at Zoro (price not read) https://zoro.com/remington-industries-28-awg-gauge-ul1429-stranded-hook-up-wire-150v-00360-diameter-black-100-ft-length-28ul1429strbla100/i/G807454041"),
 ("S-080", "Heat-shrink pack, Adafruit 344: four 6 in pieces each of 3/32, 1/8, 3/16, 1/4, 3/8 and 1/2 in, 2:1 polyolefin (the 3/32 in over 12 joints: the back reeds' six and the six where the plugs' leads meet the bases' wires; the ten lid-reed joints and the plugs' other six take tape, S-085; ICD-02 section 6)", 1, "4.95", "Adafruit", "344",
  "https://www.adafruit.com/products/344", "'65 in stock' (read through CI 2026-12-11)", "O-003", "yes",
  "machine: cover loop joints: back reeds (6), plugs to the bases' wires (6)", "Adafruit 4559, 280 pre-cut 45 mm pieces, 2 to 12 mm, $9.95, 'In stock' (read through CI 2026-12-11) https://www.adafruit.com/product/4559"),
 ("S-084", "Plug lead for the cover loop, Molex 2181130204: PicoBlade 1.25 mm, 2 pins, socket one end and plug the other, 28 AWG, 425 mm; each is cut in two and makes the plug at one joint frame's foot (3 in the MVP, 1 an added column, ICD-02 section 6, T-0362)", 4, "3.18", "DigiKey", "900-2181130204-ND (Molex 2181130204)",
  "https://www.digikey.com/en/products/detail/molex/2181130204/14309353", "$3.18, no quantity break shown, as the US page of its four-pin sister lists it (https://www.digikey.com/en/products/detail/molex/2181130404/14309312, read 2026-12-25 through a page summary, and the same $3.18 there on 2026-12-26 and 2026-12-29; the part's own US page could not be opened on any of the days); 'In-Stock: 852' on DigiKey's South African page each time; minimum not stated", "O-003", "yes",
  "machine: cover loop, the plug at each joint frame's foot (3)", "Molex 2181130201, the same lead at 150 mm, $3.07, none in stock (read by T-0362, 2026-12-23): its plug end would be too short for the base's 325 mm https://www.digikey.com/en/products/detail/molex/2181130201/14309219"),
 ("S-085", "Polyimide tape, 0.5 in (12.7 mm) x 108 ft (33 m), SparkFun PRT-25578: two turns round each switch lug (16), each lid-reed joint (10) and the plugs' other joints (6), and the wires in their grooves (ICD-02 sections 6 and 8; C-1432; thickness and adhesive not on the page, 0.07 mm assumed)", 1, "9.99", "SparkFun", "PRT-25578",
  "https://www.sparkfun.com/polyimide-tape-5.html", "$9.99 through CI on 2026-12-25; 'In stock' read in a session by T-0400 on 2026-12-24 (the CI log shows no stock line for it)", "O-003", "yes",
  "machine: switch lugs, cover loop joints, wires held in their grooves", "Adafruit 3057, 1 cm x 33 m, adhesive on one side, $4.95 but 'Out of stock' (through CI 2026-12-25) https://www.adafruit.com/product/3057; Bertech KPT-1/2 at Zoro, 0.5 in x 36 yd, 2.5 mil in all with silicone adhesive, $21.19 (read 2026-12-25) https://www.zoro.com/bertech-high-temperature-kapton-tape-1-mil-thick-12-in-wide-x-36-yards-long-amber-ul-recognized-kpt-12/i/G509844546/"),
 # The photo station's matte mid-grey (ICD-06 section 1a; T-0208, T-0236).
 # Every other print's filament (T-0469). The number of spools is the slicer's grams (T-0506): filament_kg().
 ("S-086", "PLA filament, black, 1.75 mm, 1 kg spool, Jessie Premium PLA: every printed piece but the grey ones (S-081), the five black PETG ones (S-087) and the clear window panes (S-093). The number of spools is counted from a slicer's grams: the order page's spares line says how", 6, "24.99", "Printed Solid", "PS-JPLA-Bl-175",
  "https://www.printedsolid.com/products/jessie-pla-1-75mm-x-1kg-black", "'In stock' and $24.99, through CI on 2026-12-26; a 'Holiday Sale: 15% off every Jessie spool' was on that day and is not counted", "O-003", "yes",
  "machine: every PLA print but the grey ones; B-001 (the stand's box) and B-002 (the pick head's pieces, the posts, a tray)",
  "Bambu Lab PLA Basic, $22.99 a 1 kg spool, $16.99 each at 6 or more (read through CI 2026-12-09, a seller the order does not have) https://us.store.bambulab.com/pages/bambu-filament; any other 1.75 mm PLA of one colour does as well"),
 ("S-087", "PETG filament, black, 1.75 mm, 1 kg spool, Jessie Premium PETG: the five pieces near motors and the control board (RK-11): cart_bridge, bin_board_tray, loop_arm, reach_motor_mount, mast_loop_foot; 156 cm3 in all, which one spool holds even printed solid", 1, "24.99", "Printed Solid", "016627551030",
  "https://www.printedsolid.com/products/jessie-premium-petg-1-75mm-x-black", "'In stock' and $24.99, through CI on 2026-12-26; the same sale, not counted", "O-003", "yes",
  "machine: cart bridge, board tray, reach motor mount, loop arm, mast loop foot; B-002 step 54 prints the reach motor mount and the mast loop foot first",
  "the same PETG in White or Gun Metal Grey, $24.99, 'In stock' (same page and read); Zoro's Creality PETG-1-175-BK is discontinued (read 2026-12-26) https://www.zoro.com/creality-petg-filament-175-mm-black-3d-printer-filament-1kg-spool-22-lbs-petg-1-175-bk/i/G903553952/"),
 # The window panes' clear PETG (T-0612). Its one piece is clear because it is looked through; black PLA would close the window.
 ("S-093", "PETG filament, clear, 1.75 mm, 1 kg spool, Jessie Premium PETG Clear: the five window panes (bin_window), and the panes of every column added later; nothing else is printed in it", 1, "24.99", "Printed Solid", "016627551009",
  "https://www.printedsolid.com/products/jessie-premium-petg-1-75mm-x-clear", "'In stock' and $24.99, through CI on 2027-01-01", "O-003", "yes",
  "machine: window panes",
  "any clear or 'transparent' 1.75 mm PETG, also a part-used spool or a sample of 60 g: Printed Solid's Jessie R.E.M.I. Grade PETG Clear, 'Crystal clarity', $29.99, 'In stock' (read through CI 2027-01-01) https://www.printedsolid.com/products/jessie-remi-grade-petg-1-75mm-x-clear-1kg; Creality CR-PETG Transparent, 1 kg, $27.65 at Zoro, no stock wording (read 2027-01-01) https://www.zoro.com/creality-plastic-filament-3d-printer-cr-petg-transparent/i/G304203401/"),
 ("S-081", "PLA filament, matte mid-grey, 1.75 mm, one 1 kg spool, Creality CR-PLA Matte Grey: the one grey of ICD-06 section 1a, for the input/output bin, whose pocket walls stand round the card in the picture, and B-001's two card rests", 1, "31.69", "Zoro", "G306598512 (Creality CR-PLA Matte Grey)",
  "https://www.zoro.com/creality-3d-printer-filament-gray-cr-pla-matte-grey/i/G306598512", "no stock wording; read 2026-12-11 by T-0236; its grey level is not published, as the last spool's was not: B-001 A9 checks it", "O-003", "yes",
  "B-001 Part A (P-001's grey rests, photo_station_frame and photo_station_frame_wide); machine: the input/output bin (bin_shell_io), which holds position 7's walls",
  "Polymaker PolyTerra Fossil Gray, 1 kg cardboard spool, $21.94 at U.S. Plastic 86929, 'In Stock' (the row until T-0214, read 2026-12-13) https://www.usplastic.com/catalog/item.aspx?itemid=151741; Bambu Lab PLA Matte Nardo Gray refill (no spool: needs a reusable spool on the A1), A01-D0-1.75-1000-SPLFREE, GigaParts $15.99 'VIP Price' with an 'After Mail-In Rebate' note, 'In stock' (read 2026-12-11) https://www.gigaparts.com/bambu-lab-pla-matte-nardo-gray-3d-printer-filament-1-75mm-1kg-refill-a01-d0-1-75-1000-splfree.html"),
]

# Machine parts that are decided but have no row, because no price was read on a seller's page on a known date (T-0102).
# They are named in the machine total, never estimated. (what, quantity, why there is no row, who closes it)
# Empty since T-0469: the filament has rows (S-086, S-087), and the cord's slot is closed by a printed bung, not a grommet
# (`bin_cord_bung`, T-0412).
UNPRICED = []


def rows():
    for (i, part, qty, price, vendor, pn, url, stock, order, req, used, sub) in R:
        yield dict(id=i, part=part, qty=qty, unit_price_usd=price, line_total_usd=str((D(price) * qty).quantize(D("0.01"), ROUND_HALF_UP)), vendor=vendor,
                   vendor_part_no=pn, url=url, date_verified=READ_ON.get(i, DATE), stock_note=stock, order=order, required=req,
                   use=USE.get(i, "machine"), used_in=used, substitute=sub)

def render():
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLS, lineterminator="\n")
    w.writeheader()
    for r in rows():
        w.writerow(r)
    return buf.getvalue()

def parse(text):
    """bom.csv text to a list of row dicts (all values strings)."""
    return list(csv.DictReader(io.StringIO(text)))


def totals(rows):
    """{order: {required: total}} over counted lines, each order with an "all" key, plus an "overall" order."""
    t = defaultdict(lambda: defaultdict(D))
    for r in rows:
        if r["required"] in COUNTED:
            for o in (r["order"], "overall"):
                t[o][r["required"]] += D(r["line_total_usd"])
                t[o]["all"] += D(r["line_total_usd"])
    return t


USES = ("machine", "bench only", "owned")       # every use the summary prints a total for


def uncounted(rows):
    """Warnings for rows whose `required` or `use` value no total counts (T-0204). A known `owned` line is left out
    on purpose and is not warned about; an unknown value would silently drop the row from every total."""
    out = []
    for r in rows:
        if r.get("required") not in REQUIRED:
            out.append(f"WARNING: {r.get('id')} has required={r.get('required')!r}, counted in no total "
                       f"(known: {', '.join(REQUIRED)})")
        if r.get("use") not in USES:
            out.append(f"WARNING: {r.get('id')} has use={r.get('use')!r}, counted in no total (known: {', '.join(USES)})")
    return out


# --------------------------------------------------------------------------------------------------------------------
# What one more 1 x 2 column costs (T-0205; Tyler's O-5, ADR-0027). Bought parts at the register's read prices, in two
# ways: the share of what the one order already buys, and what buying for that column alone costs (whole packs). The
# printed mass is the slicer's (T-0506).
MANIFEST = ROOT / "cad" / "manifest.lock.json"
PLA_PER_KG = D(next(r[3] for r in R if r[0] == "S-086"))      # one 1 kg spool at its row's read price
PRINT_WASTE = D("1.10")      # failed prints, purge lines and supports [assumed]
# Grams a piece takes are the slicer's (cad/sliced.json: Bambu Studio's own presets, run by cad/print_slice.py, T-0473). A piece
# changed since keeps its figure scaled by its volume; only a piece never sliced is guessed, from these two.
SLICED = ROOT / "cad" / "sliced.json"
DENSITY = {"S-086": 1.24, "S-081": 1.24, "S-087": 1.27, "S-093": 1.27}      # g/cm3 [assumed]
PRINT_FILL = 0.55            # printed mass / solid mass [derived: cad/sliced.json, the machine's black pieces together, 2026-12-28]
GREY_IN_MACHINE = ("bin_shell_io",)      # printed in the grey spool S-081: the bin that holds position 7, round the card (ICD-06 section 1a)
CLEAR_IN_MACHINE = ("bin_window",)      # printed in the clear PETG spool S-093: the panes one looks through (T-0612)
GREY_ON_BENCH = ("photo_station_frame", "photo_station_frame_wide")      # B-001: the rests are grey, the stand's box black
# The magnets (S-041, 6 x 3 mm, 50 a pack), counted per place [derived from the cited decision; T-0266]:
MAG_COVER_PAIRS = 2                  # two magnet pairs hold each cover (ADR-0018 "How a cover is held")
MAG_COVERS_MVP = 8                   # a back cover and a lid plate per column, the tower lid, the cap lid (ADR-0018 table: 8)
MAG_TRAYS_MVP = 3                    # one magnet pair per tray (ADR-0016 Amendment 4 D2), three trays
MAG_SENSING_PER_COVER = 1            # one sensing magnet per cover over its reed, 2N + 2 (ADR-0005 Amendment 2)
MAG_PACK = 50
MAG_USED = 2 * MAG_COVER_PAIRS * MAG_COVERS_MVP + 2 * MAG_TRAYS_MVP + MAG_SENSING_PER_COVER * MAG_COVERS_MVP   # 46
MAG_PER_COLUMN = (2 * MAG_COVER_PAIRS + MAG_SENSING_PER_COVER) * 2   # its lid plate and back cover: 10 (no tray: T-0192)
# (register id, quantity per column, what one unit of the row's price buys, unit word, how many the one order already
# uses or None, why). With a count already used, the column's share is the whole packs it adds beyond the one order's
# (S-041: 46 + 10 = 56 is over a pack of 50, so a second pack); without, it is the pro-rata share of what is bought.
ADDON_BOUGHT = [
    ("S-023", D("432"), D("1500"), "mm", None, "two rail pieces, track 216 + top 216 mm, of a 1,500 mm bar (ADR-0027)"),
    ("S-051", D("1"), D("1"), "pair", None, "one joint contact pair: one per joint, N + 1 (ICD-02 section 6)"),
    ("S-041", D(MAG_PER_COLUMN), D(MAG_PACK), "magnet", D(MAG_USED),
     f"{MAG_PER_COLUMN} magnets, 8 holding the column's lid and back cover and 2 sensing: {MAG_USED} used at three columns, "
     f"{MAG_USED + MAG_PER_COLUMN} at four [derived: ADR-0018, ADR-0005 Amendment 2; T-0178], over the one order's pack of {MAG_PACK}"),
    ("S-042", D("2"), D("1"), "reed", None, "two reed sensors, the column's lid and back cover (ADR-0005 Amendment 2): the one order's "
     "two spares are this pair, so the one order already holds a fourth column's reeds"),
    ("S-077", D("2.70"), D("27.4"), "m", None, "2.70 m of 28 AWG loop wire, six wires of 2.65 m and two bridges of 25 mm (ICD-02 section 6), of a 27.4 m spool"),
    ("S-084", D("1"), D("1"), "lead", None, "one plug lead for the plug at the post's foot (ICD-02 section 6, T-0362): the one order's spare is this one"),
]
# (cad part, pieces per column, why) [derived: lanes/cad/RECORD.md decision 3's per-MVP counts over three columns]
# A part whose price for a column bought alone is not its row's price (a quantity break), read on the row's page.
ALONE_UNIT = {"S-042": D("11.03")}   # [verified: DigiKey 59010-1-T-02-F-ND, $11.03 at 1, 2026-12-10, finding T-0178]
ADDON_PRINTED = [
    ("bin_shell", 2, "two storage bins"), ("bin_base", 1, "the plain base"), ("bin_lid", 1, "the lid"),
    ("bin_back", 1, "the back cover"), ("bin_window", 2, "a window per bin"), ("bin_clip", 3, "three wedge clips"),
    ("bin_keeper", 4, "four magnet keepers"), ("bin_frame", 1, "the joint frame (P-031, T-0251)"),
    ("bin_strut", 1, "its strut (P-033, T-0332)"),
    ("bin_reed_holder", 1, "the back reed's holder (T-0308)"),
]
# Every other PLA piece of the first build, the starter and the cap [derived: demo/cad_positions.json wall.units, 2026-12-22,
# T-0320], with the assembly prop. The add-on column's pieces are ADDON_PRINTED. What is
# left out is named in PRINTED_LEFT_OUT. A new printed piece in cad needs a line in one of the three: printed_gaps() fails --check.
STARTER_PRINTED = {
    "beam_root": 1, "bin_back": 1, "bin_back_first": 1, "bin_base_board": 1, "bin_base_pi": 1, "bin_clip": 6, "bin_cord_bung": 1,
    "bin_deck_board": 1, "bin_deck_pi": 1, "bin_frame": 2, "bin_keeper": 8, "bin_lid": 1, "bin_lid_first": 1, "bin_plug": 3,
    "bin_reed_holder": 2, "bin_shell": 2, "bin_shell_cam": 1, "bin_shell_io": 1, "bin_strut": 2, "bin_tower": 1, "bin_tower_base": 1, "bin_tower_lid": 1,
    "bin_tower_stop": 1, "bin_tower_top": 1, "bin_tray": 3, "bin_window": 3, "lens_film_cap": 1, "lens_film_ring": 1, "mast_cap": 1, "peel_post_2_5": 2, "pick_head": 1,
    "pick_head_mount": 1, "pick_head_plunger": 1, "screen_frame": 1, "track_motor_mount": 1,
    "bin_cap": 1, "bin_cap_base": 1, "bin_cap_lid": 1, "bin_cap_top": 1, "bin_prop": 1,
}
# Pieces of cad's manifest that are not PLA of the first build, and why (T-0337).
PRINTED_LEFT_OUT = {
    "bin_board_tray": "PETG: S-087", "cart_bridge": "PETG: S-087",
    "reach_motor_mount": "PETG: S-087", "loop_arm": "PETG: S-087", "mast_loop_foot": "PETG: S-087",
    "photo_station": "B-001's stand, its box, in black: S-086", "photo_station_frame": "B-001's stand, in the grey spool S-081",
    "photo_station_frame_wide": "B-001's stand, in the grey spool S-081",
    "peel_post_2": "B-002's other post heights, printed for the bench only", "peel_post_3": "B-002's other post heights, printed for the bench only",
    "rig_pocket": "P-005, B-002's test pocket, printed for the bench only",
    "rig_lip_0": "P-006, B-002's lip inserts, printed for the bench only", "rig_lip_0_5": "P-006, B-002's lip inserts, printed for the bench only",
    "rig_lip_1": "P-006, B-002's lip inserts, printed for the bench only",
    "rig_handle": "P-007, the handle of B-002's hand rig, printed for the bench only",
    "rig_bracket": "P-008, B-002's lift rig, printed for the bench only", "rig_foot": "P-010, B-002's lift rig, printed for the bench only",
    "rig_deck": "P-010, B-002's lift rig, printed for the bench only", "rig_stop": "P-010, B-002's lift rig, printed for the bench only",
    **{p: "P-009, B-002's shuttle, printed for the bench only" for p in (
        "rig_shuttle", "rig_key", "rig_spacer_1", "rig_spacer_1_5", "rig_spacer_2", "rig_spacer_2_5", "rig_spacer_3_5", "rig_bay", "rig_bay_tail", "rig_tray")},
    "pocket_study": "a bench study of the pocket's lead-in (T-0057), not a piece of the machine",
    "sample_tray": "the toolchain's first sample (T-0012), not a piece of the machine",
    "retriever_envelope": "the space the retriever sweeps, a drawing aid that is never printed",
}
# What the bench tests print from the bought spools and the machine does not keep: {piece: how many}. cad/print_set.py --check
# holds it to the plan's plates. The post heights the machine does not take are B-002's, a pair of each.
BENCH_PRINTED = {"photo_station": 1, "photo_station_frame": 1, "photo_station_frame_wide": 1, "pick_head_mount": 1, "rig_pocket": 2, "rig_handle": 1,
                 "rig_lip_0": 2, "rig_lip_0_5": 2, "rig_lip_1": 2, "rig_bracket": 1, "rig_foot": 1, "rig_deck": 1, "rig_stop": 1,
                 "rig_shuttle": 1, "rig_key": 1, "rig_spacer_1": 1, "rig_spacer_1_5": 1, "rig_spacer_2": 1, "rig_spacer_2_5": 1, "rig_spacer_3_5": 3,
                 "rig_bay": 1, "rig_bay_tail": 1, "rig_tray": 1,
                 **{p: 2 for p in PRINTED_LEFT_OUT if p.startswith("peel_post_")}}
ADDON_NOT_PRICED = [
    "the two window panes in clear PETG (S-093), under 25 g: the one order's spool has them over",
    "two M2 x 5 screws (F-007) for the strut: the one order's pack has them over",
    "four heat-shrink sleeves (S-080): the one order's pack has them over",
    "polyimide tape (S-085) for its four taped joints and its wires: the one order's roll has it over",
]


def printed_gaps(manifest=None):
    """Messages for pieces of cad's manifest in none of ADDON_PRINTED, STARTER_PRINTED and PRINTED_LEFT_OUT, for a piece both
    counted and left out, and for a listed piece the manifest does not have. [] = clean (T-0337)."""
    import json
    drawn = set(json.loads(MANIFEST.read_text()) if manifest is None else manifest)
    counted = {p for p, _, _ in ADDON_PRINTED} | set(STARTER_PRINTED)
    out = [f"{p}: in cad's manifest, in no printed list (count it in ADDON_PRINTED or STARTER_PRINTED, or say why not in "
           f"PRINTED_LEFT_OUT)" for p in sorted(drawn - counted - set(PRINTED_LEFT_OUT))]
    out += [f"{p}: both counted and left out" for p in sorted(counted & set(PRINTED_LEFT_OUT))]
    out += [f"{p}: listed here, not in cad's manifest" for p in sorted((counted | set(PRINTED_LEFT_OUT)) - drawn)]
    return out


def filament(piece):
    """The register row of the spool a printed piece takes."""
    if PRINTED_LEFT_OUT.get(piece, "").startswith("PETG"):
        return "S-087"
    if piece in CLEAR_IN_MACHINE:
        return "S-093"
    return "S-081" if piece in GREY_IN_MACHINE + GREY_ON_BENCH else "S-086"


def plastic(piece):
    """What the slicer must be told: PLA or PETG."""
    return "PETG" if filament(piece) in ("S-087", "S-093") else "PLA"


def in_machine():
    """{printed piece: how many the first build holds}, every filament."""
    out = dict(STARTER_PRINTED)
    for p, n, _ in ADDON_PRINTED:
        out[p] = out.get(p, 0) + n
    out.update({p: 1 for p, why in PRINTED_LEFT_OUT.items() if why.startswith("PETG")})
    return out


def _print_data():
    import json
    return json.loads(MANIFEST.read_text()), json.loads(SLICED.read_text())["pieces"]


def piece_grams(piece, man, pieces):
    """(grams, how) of one print: how is '' as sliced, '~' scaled by volume since the piece or its plastic changed, or never sliced."""
    got = pieces.get(piece)
    if got and got["stl_sha256"] == man[piece]["stl_sha256"] and got.get("plastic", plastic(piece)) == plastic(piece):
        return got["g"], ""
    if got and got.get("volume_mm3"):
        return got["g"] * man[piece]["volume_mm3"] / got["volume_mm3"], "~"
    return man[piece]["volume_mm3"] / 1000 * DENSITY[filament(piece)] * PRINT_FILL, "~"


def filament_kg():
    """{row: kg the machine and the bench tests take}, without waste."""
    man, pieces = _print_data()
    out = dict.fromkeys(DENSITY, 0.0)
    for counts in (in_machine(), BENCH_PRINTED):
        for p, n in counts.items():
            if p in man:                        # a name cad does not draw is printed_gaps()'s to report
                out[filament(p)] += piece_grams(p, man, pieces)[0] * n / 1000
    return out


def spools(kg):
    """1 kg spools for that much printed filament, with PRINT_WASTE."""
    import math
    return math.ceil(kg * float(PRINT_WASTE))


def spool_gaps(kg=None):
    """Messages for a filament row with fewer spools than its prints take. [] = clean (T-0506)."""
    have = {r["id"]: r["qty"] for r in rows()}
    return [f"{i}: {have[i]} on the parts list, {spools(k)} needed for {k:.2f} kg of prints and a tenth for waste"
            for i, k in sorted((kg or filament_kg()).items()) if spools(k) > have[i]]


def filament_spares():
    """The filament rows' spares lines, from the slicer's grams."""
    have = {r["id"]: r["qty"] for r in rows()}
    man, pieces = _print_data()
    out = {}
    for i, k in filament_kg().items():
        n, waste = have[i], k * float(PRINT_WASTE)
        said = (f"about {k:.1f} kg printed, {waste:.1f} with" if k >= 1 else f"about {k * 1000:.0f} g printed, {waste * 1000:.0f} with")
        out[i] = (f"{n} spool{'s' if n > 1 else ''} for {said} a tenth for failed prints and purge [derived: a slicer's grams per piece, "
                  f"cad/sliced.json; the tenth is assumed]: the rest is the spare")
        if i == "S-086":
            bin_g = piece_grams("bin_shell", man, pieces)[0]
            out[i] += (f". Print a storage bin first and weigh it: the slicer says {bin_g:.0f} g, and the spools reach while it is "
                       f"at most {int(bin_g * n / waste)} g. If it is heavier, order one more")
    return out


def addon_kit():
    """(lines, share, alone, grams): one add-on column's parts; `share` at the one order's prices, `alone` in packs."""
    import math
    by_id = {r["id"]: r for r in rows()}
    lines, share, alone = [], D(0), D(0)
    for i, qty, of, unit, used, why in ADDON_BOUGHT:
        r = by_id[i]
        pack = D(r["unit_price_usd"])
        if used is None:
            s = (pack * qty / of).quantize(D("0.01"), ROUND_HALF_UP)
            how = (f"{qty:g} at {_unit(pack)} each" if of == 1 else f"{qty:g} {unit} of a {of:g} {unit} {_unit(pack)} row")
        else:
            more = math.ceil((used + qty) / of) - math.ceil(used / of)
            s = (pack * more).quantize(D("0.01"), ROUND_HALF_UP)
            how = f"{more} more pack{'s' if more != 1 else ''} of {of:g} at {_unit(pack)}"
        a = (ALONE_UNIT.get(i, pack) * math.ceil(qty / of)).quantize(D("0.01"), ROUND_HALF_UP)
        share, alone = share + s, alone + a
        lines.append(f"{i}  {why}: {how} = ${s}; ${a} bought alone")
    man, pieces = _print_data()
    black = [x for x in ADDON_PRINTED if filament(x[0]) == "S-086"]           # the panes are clear: ADDON_NOT_PRICED
    grams = D(str(sum(piece_grams(p, man, pieces)[0] * n for p, n, _ in black))).quantize(D("1"))
    bought = spools(float(grams) / 1000)
    pla = (grams / 1000 * PLA_PER_KG).quantize(D("0.01"), ROUND_HALF_UP)
    lines.append(f"PLA  {', '.join(f'{n} x {p}' for p, n, _ in black)}: about {grams} g "
                 f"printed [derived: cad/sliced.json]: ${pla} at ${PLA_PER_KG}/kg ({bought} spool{'s' if bought > 1 else ''}, ${PLA_PER_KG} each, bought alone, a tenth for waste in it)")
    return lines, share + pla, alone + PLA_PER_KG * bought, grams


def machine_total():
    """Read prices times bought quantities of every row whose use is machine (T-0102)."""
    m = [r for r in rows() if r["use"] == "machine"]
    return sum(D(r["line_total_usd"]) for r in m), m

def summary():
    rs = list(rows())
    for warning in uncounted(rs):
        print(warning, file=sys.stderr)
    tot = totals(rs)
    owned = defaultdict(D)
    ven = defaultdict(lambda: defaultdict(D))
    for r in rs:
        ven[(r["order"], r["vendor"])][r["required"]] += D(r["line_total_usd"])
        if r["required"] == "owned":
            owned[r["order"]] += D(r["line_total_usd"])
    for order in sorted({r["order"] for r in rs}):
        o = tot[order]
        print(f"{order}: yes {o['yes']}  if-not-owned {o['if-not-owned']}  optional {o['optional']}  all {o['all']}"
              f"  (owned, not counted: {owned[order]})")
        for (oo, v), d in sorted(ven.items()):
            if oo == order and any(d[k] for k in COUNTED):
                print(f"  {v:20} yes {d['yes']:>7}  if-not-owned {d['if-not-owned']:>7}  optional {d['optional']:>7}")
    total, m = machine_total()
    by_use = defaultdict(D)
    for r in rows():
        by_use[r["use"]] += D(r["line_total_usd"])
    print(f"\nMACHINE TOTAL {total} USD: {len(m)} rows with use 'machine', read prices x bought quantities, parts only,"
          f" before shipping and tax")
    print(f"  of which if-not-owned {sum(D(r['line_total_usd']) for r in m if r['required'] == 'if-not-owned')};"
          f" use 'bench only' {by_use['bench only']} (every row whose use is bench only, alternates and optional ones"
          f" included; the order page's 'Bench only' line leaves those out); owned (not counted) {by_use['owned']}")
    print(f"  NOT IN THE TOTAL: {len(UNPRICED)} decided machine lines with no price read:")
    for what, qty, why, who in UNPRICED:
        print(f"   - {what} x {qty}: {why} ({who})")
    lines, share, alone, grams = addon_kit()
    print(f"\nADD-ON COLUMN KIT (one more 1 x 2 column, ADR-0027; T-0205): ${share} at the one order's prices, "
          f"${alone} bought alone in whole packs, parts only, before shipping and tax")
    for line in lines:
        print(f"   {line}")
    for what in ADDON_NOT_PRICED:
        print(f"   not in it: {what}")


# --------------------------------------------------------------------------------------------------------------------
# What changed in the parts lists (T-0119): Tyler orders once, at the end, and is shown each run's changes instead.

WATCHED = (("part", "part"), ("vendor", "seller"), ("qty", "quantity"), ("unit_price_usd", "price"),
           ("order", "order"), ("required", "required"))
KINDS = (("yes", "needed"), ("if-not-owned", "if not owned"), ("optional", "optional"), ("all", "all counted"))


def _same(field, a, b):
    if field == "unit_price_usd":
        return D(a) == D(b)
    if field == "qty":
        return int(a) == int(b)
    return a == b


def _line(r):
    return (f"{r['part'][:70]}  {r['qty']} x ${r['unit_price_usd']} = ${D(r['line_total_usd'])}  "
            f"{r['vendor']}  {r['order']} {r['required']}")


def changes(old, new):
    """Lines describing what changed from register rows `old` to `new` (lists of bom.csv dicts). [] = no change."""
    o, n = {r["id"]: r for r in old}, {r["id"]: r for r in new}
    out = []
    for i in sorted(n.keys() - o.keys()):
        out.append(f"added    {i}  {_line(n[i])}")
    for i in sorted(o.keys() - n.keys()):
        out.append(f"dropped  {i}  {_line(o[i])}")
    for i in sorted(o.keys() & n.keys()):
        diff = [f"{label}: {o[i][f]!r} -> {n[i][f]!r}" if f == "part" else f"{label}: {o[i][f]} -> {n[i][f]}"
                for f, label in WATCHED if not _same(f, o[i][f], n[i][f])]
        if "use" in o[i] and "use" in n[i] and o[i]["use"] != n[i]["use"]:      # T-0205: a move in or out of the machine
            diff.append(f"use: {o[i]['use']} -> {n[i]['use']}")
        if diff:
            out.append(f"changed  {i}  " + "; ".join(diff))
    to, tn = totals(old), totals(new)
    if not out and all(to[k] == tn[k] for k in set(to) | set(tn)):
        return []
    out.append("")
    out.append(f"{'totals (owned lines left out)':34} {'old':>10} {'new':>10} {'change':>10}")
    for order in sorted(set(to) | set(tn), key=lambda k: (k == "overall", k)):
        for k, label in KINDS:
            a, b = to[order][k], tn[order][k]
            if a or b:
                out.append(f"{order + ' ' + label:34} {a:>10.2f} {b:>10.2f} {b - a:>+10.2f}")
    return out


def register_at(ref):
    """bom.csv rows as committed at git ref `ref` (local repository only)."""
    p = subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{REL}"], capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"cannot read {REL} at {ref!r}: {p.stderr.strip()}")
    return parse(p.stdout)


def report(ref, to=None):
    new = register_at(to) if to else parse(render())
    old = register_at(ref)
    for warning in uncounted(old) + uncounted(new):
        print(warning, file=sys.stderr)
    lines = changes(old, new)
    head = f"parts lists: {ref} -> {to or 'this register'}"
    print(head + (": no change" if not lines else ""))
    for line in lines:
        print(line)
    return lines


# --------------------------------------------------------------------------------------------------------------------
# The one order (T-0120, ADR-0023): every bought row of the machine and of the bench tests, as one page by seller.
# The page is generated here and checked by --check, so it cannot drift from the register.

ORDER_ID = "O-003"
ORDER_OUT = ROOT / "human" / "orders" / "order-03-one-order.md"
GUIDE = ROOT / "release" / "guide" / "ASSEMBLY.md"
STALE_DAYS = 30                                  # ADR-0023 decision 3, OP-8; release/MANIFEST.md
CHEAP_SPARE = D("5.00")                          # one spare is added for a bench-touched line at or under this unit
                                                 # price when its seller is already in the cart [assumed: T-0120, C-T0120-3]
PARCEL = D("10.00")                              # shipping allowance per paid parcel [assumed: T-0022]
# Free-shipping thresholds that could be read (T-0022; all read again or first read by T-0214 on 2026-12-25). igus
# and the rest show a rate only in the cart.
FREE_SHIP = {
    "Zoro": (D("50"), "[verified: https://www.zoro.com/miniature-ball-bearings/c/7607/, 2026-12-25] (after sign-in)"),
    "SparkFun": (D("100"), "[verified: https://www.sparkfun.com/shipping-policy, 2026-12-25] (contiguous US, logged in)"),
    "Printed Solid": (D("50"), "[verified: https://www.printedsolid.com/, 2026-12-25] (contiguous US; whether 1.5 m bars count is not said)"),
    "RobotShop": (D("100"), "[verified: https://www.robotshop.com/policies/shipping-policy, 2026-12-25] (contiguous US)"),
    "Pololu": (D("100"), "[verified: https://www.pololu.com/ordering, 2026-12-25] (Pololu-branded items)"),
    "West3D": (D("150"), "[verified: https://west3d.com/policies/shipping-policy, 2026-12-25] (continental US, most items)"),
    "KB-3D": (D("150"), "[verified: https://kb-3d.com/store/12-magnets-bearings, 2026-12-25] (contiguous US)"),
}

# Cheap alternates the bench exists to choose between (ADR-0023 decision 7.4): kept in the one order so a bench result
# does not need a second parcel. Each row's `use` stays "bench only" in bom.csv; the order page marks it "alternate".
ALTERNATE = {
    "S-003": "B-001 picks one of the two cameras",
    "S-006": "B-002 step 16 compares cups", "S-008": "B-002 step 16 compares pumps", "S-009": "B-002 step 16 compares valves",
    "S-031": "the splitter if the pump ports need soft tube (B-002 step 1)",
    "S-022": "the lift screw if B-002 steps 19-20 fail",
    "S-092": "B-002 step 18 finds whether the head needs it",
    "S-091": "B-002 step 3 finds whether the pump's speed wire needs it (state C)",
}

# The bench test whose failure would make the line wrong (ADR-0023 decision 6). Lines not named are not put at risk by
# a single bench result. A failure of B-002 stage 1 (the concept, ADR-0001) puts more than these at risk.
AT_RISK = {}
AT_RISK.update({i: "B-001" for i in ("S-002", "S-003", "S-004", "S-030", "S-057", "S-078")})
AT_RISK.update({i: "B-002 stage 1" for i in ("S-005", "S-006", "S-007", "S-008", "S-009", "S-011", "S-012",
                                             "S-013", "S-014", "S-016", "S-031", "S-049", "S-050", "S-089", "S-090")})
AT_RISK.update({i: "B-002 stage 2" for i in ("S-020", "S-021", "S-022", "S-024", "S-025", "S-026")})

# Spares, every bought row (T-0120): what is used, what is over, and why. validate() refuses a bought row without one.
SPARES = {
    "S-002": "1 used; none spare ($32.95): the Wide module S-003 covers it on the bench",
    "S-003": "alternate to S-002: on the bench each camera is the other's spare",
    "S-004": "5 m roll, about 0.2 m used: the roll is its own spare",
    "S-030": "2 used on the bench (one per lit strip), none in the machine (T-0478); **1 spare added by T-0120**: $1.29, clips crack, and the seller ships from China in 7-12 days",
    "S-005": "1 used; 1 spare: the cup is the part B-002 wears",
    "S-007": "1 used; none spare ($75.20): a failed pump is a supplement",
    "S-089": "1 used; none spare ($41.18): a failed valve is a supplement",
    "S-090": "2 used, one in each port of the valve; 1 spare: $3.39 in the Zoro cart already",
    "S-010": "none used since T-0161; optional: a spare for S-049 (the same sensor chip), if one is wanted",
    "S-011": "100 ft, about 2.1 m used: the reel is its own spare",
    "S-012": "1 used (the cup); 1 spare",
    "S-013": "2 m for short sleeves: its own spare",
    "S-014": "1 used; **1 spare added by T-0120**: $3.25 in the Zoro cart already",
    "S-031": "assortment; alternate to S-014",
    "S-015": "8 used (cup, three home, three trays, wall end; T-0071); 2 spare",
    "S-016": "1 used; 1 spare",
    "S-017": "1 used; none spare ($35.95)",
    "S-018": "1 used; none spare ($30.80)",
    "S-032": "1, only if no desktop-PC cord is to hand",
    "S-033": "1 used; 1 spare",
    "S-006": "comparison only; none spare", "S-008": "comparison only; none spare", "S-009": "comparison only; none spare",
    "S-034": "a tool; none spare",
    "S-035": "six 25 ft spools: their own spare",
    "S-020": "1 used, cut to 175 mm; none spare ($7.99): S-022 is the fallback screw",
    "S-021": "1 used; none spare ($9.95)",
    "S-022": "fallback; none spare",
    "S-023": "two 1.5 m bars, 1,754 mm of cuts: about 1.2 m of offcut [derived: the cut list in the part name]",
    "S-024": "2 used; none spare ($24.99)",
    "S-025": "1 used; **1 spare added by T-0120**: $4.95 in the Adafruit cart already; a flexible coupler is what a stalled lift cracks [assumed]",
    "S-026": "1 used; none spare ($13.09); not returnable once its shaft is cut",
    "S-039": "50 links, 30 used at two, three and four columns: 20 over. The page sells by the link: 32 would be $24.32 if its $0.76 holds for a short piece",
    "S-083": "60 links, 13 used: 47 over. The page sells by the link: 16 would be $8.32 if its $0.52 holds for a short piece",
    "F-001": "25 bought, 2 drawn (the mast's, T-0248); B-002 stage 2 uses 4 of them (T-0580)",
    "F-003": "pack of 50, 11 used in the machine (the lift motor 3, through a washer and the bridge's 6 mm shelf: about 3.5 mm into holes 4.5 deep; the lift nut 4; the pick head's cage 2; the beam 2): 39 over for the bench and spare",
    "F-004": "pack of 50, 6 used in the machine (the bridge's lug 2, the root block 2, the loop arm 2): 44 over for the bench and spare",
    "F-005": "pack of 100, 8 used in the machine (pick head cage 2, the bridge's lug 2, the beam's two screws 2, the loop arm 2): 92 over for the bench and spare",
    "S-041": "pack of 50, 46 used at three columns (32 in the eight covers' 16 pairs, 6 in the three trays' pairs, 8 sensing; T-0178): 4 spare. A fourth column adds 10 (its lid and back cover: 8 in four pairs, 2 sensing) for 56, more than a pack, so the add-on kit buys a second pack [derived: ADR-0018, ADR-0005 Amendment 2]",
    "S-042": "8 used (2N + 2); 2 spare, which is one add-on column's pair: ten is the price break ($96.29; eight at $11.03 would be $88.24)",
    "S-077": "27.4 m for 11.0 m at three columns, bridges included: 16.4 m over; each added column takes 2.70 m, so a fifth column (16.4 m in all) is covered [derived: ICD-02 section 6]",
    "S-084": "3 used; 1 spare: an added column's, or one for a cut that goes wrong",
    "S-085": "33 m, a few metres used [assumed]: the roll is its own spare",
    "S-080": "24 in (610 mm) of 3/32 in for 12 sleeves of 15 mm (180 mm; guide steps 1.8 and 24.6): the other sizes are spare",
    "S-044": "1 used; none spare ($19.85)",
    "S-045": "1 used; none spare ($20.99)",
    "S-046": "one 18 in (457 mm) bar; the offcut is the spare",
    "S-047": "1 used; none spare ($9.13)",
    "S-048": "1 used; none spare ($13.90)",
    "S-049": "1 used (B-002 stage 1, then the machine); none spare ($37.95): S-010, optional, is the same chip",
    "S-050": "1 used (B-002 stage 1, then the machine); **1 spare added by T-0231**: $1.95, now bench-touched, SparkFun already in the cart",
    "S-051": "4 pairs used (N + 1, ICD-02); none spare",
    "S-052": "1 used; none spare (machine only)",
    "S-053": "6 used; 2 spare, one idler's pair: $0.79 each",
    "S-054": "2 used; none spare ($9.99 each)",
    "S-055": "6 used; none spare (machine only)",
    "S-043": "1 used (B-001 Part C, then the machine); none spare ($58.00)",
    "S-056": "1 used (B-001 Part C, then the machine); **1 spare added by T-0231**: $2.50, a flex cable now bench-touched, Adafruit already in the cart",
    "S-078": "two squares: one gives both 5 x 76 mm strips with most of it over, the other the lens piece: the rest is spare",
    "S-079": "1 used; none spare (a tool)",
    **filament_spares(),
    "S-057": "1 used; none spare ($20.50)",
    "S-058": "29 always used, 39 at most (both motor leads fixed and the pump's leads short, ADR-0019 decision 3): 11 spare at 29, one at 39. State C of the pump's speed wire takes one more (resistor to `PWM`) and, where the pump's leads are short, frees one: still 39 at most",
    "S-060": "2 used at the lights; the third is for the pump's speed wire (B-002 step 3, states B and C); **1 spare, the fourth, added by T-0565**: $0.57 in the Del City cart already",
    "S-061": "1 used; none spare ($1.29)",
    "S-092": "pack of 10, the least sold: one used if the head needs it",
    "S-091": "bag of 20: one used in state C, none in A or B; three side by side are the 3.3 kOhm that B-002's switch count may ask for",
    "S-062": "sold in tens: 1 used, 9 spare (ADR-0019 wants two)",
    "S-063": "1 used; 4 spare (bought in fives, minimum not read)",
    "S-064": "pack of 4, 3 used: 1 spare",
    "S-065": "20 jumpers, 6 used: 14 spare",
    "S-094": "strip of 10: 2 used, 4 if the screen's own lead is under 175 mm, none if it is 460 mm or longer",
    "S-066": "6 m for about 3 m of red runs: the second roll is the spare",
    "S-067": "6 m for about 3 m of black runs: the second roll is the spare",
    "S-068": "nine pieces of 3 m for eleven pairs, 23.9 m [derived from assumed: ICD-02 section 4, cable_runs.py], and four strip leads, 1.4 m (T-0478): 1.7 m over in short ends; eight do not do, because the longest pairs leave ends too short for the last tray pair",
    "S-069": "800 labels, 46 used: the sheets are their own spare",
    "S-059": "1 used; none spare",
    "F-007": "pack of 50, 21 used (rail 10, carriage 4, the top rail's pad 1, the joint frames' struts 6): 29 spare; each added column takes 2",
    "F-008": "pack of 50, 17 used (the mast loop's foot 2, T-0406; the camera 4, T-0478; the reach's home switch 2, T-0417): 33 spare; B-002's hand rig borrows 4 (T-0568)",
    "F-009": "pack of 50, 13 used (the mast loop's foot 2, T-0406; the reach's home switch 2, T-0417): 37 spare; B-002's hand rig borrows 4 (T-0568)",
    "F-010": "pack of 10, 3 used: 7 spare",
    "F-011": "pack of 100, 2 used",
    "F-012": "pack of 25, 6 used",
    "F-017": "pack of 100, 2 used: the smallest order read",
    "F-018": "pack of 50, 2 used",
    "F-019": "pack of 100, 2 used",
    "F-020": "pack of 50, 2 used in the machine: 48 over for the rig's tee nuts and spare (T-0469)",
    "F-021": "pack of 50, 4 used",
    "F-022": "pack of 50, 7 used (the lift motor 3, the root block 2, the beam 2): 43 spare",
    "F-023": "pack of 50, 2 used",
    "F-024": "pack of 100, 2 used: the smallest pack read",
    "F-025": "pack of 50, 2 used",
    "F-026": "pack of 50, 1 used",
    "F-027": "pack of 50, 1 used",
    "F-028": "pack of 50, 3 used: the smallest pack read in the US",
    "F-029": "pack of 100, 2 used: the smallest pack read at a seller already in the order",
    "F-014": "pack of 10, 1 used: the smallest pack read",
    "F-015": "pack of 10, 2 used",
    "F-016": "pack of 10, 1 used",
    "S-070": "5 m, 0.47 m used in the machine and 0.64 m on the bench: the rest is spare",
    "S-071": "a 6 x 100 in roll for one 150 x 7 mm strip: its own spare",
    "S-072": "4 used; **1 spare pack added by T-0205**: $0.95 in the Mouser cart already",
    "S-073": "four tubes for about 60 small joints, the five window panes among them: one or two are spare",
    "S-074": "10 ml for three drops: its own spare",
    "S-075": "a tool; none spare",
    "S-088": "5 ml for five screws: its own spare. It dries on the screw before the screw goes in; ordinary liquid thread locker is not the same thing, it can crack printed plastic",
    "S-082": "a tool, sold in pairs: the second is the spare",
    "S-076": "pack of 100, 53 used in the machine, counted from the guide's Parts lines (chapter 3: 2, 4: 7, 6: 10, 7: 2, 14: 1, 16: 11, 17: 18, 23: 2), 8 on the bench: 39 over. The cable chains' ends take 12 of them, because one tie closes round 65 mm and the way round the track chain and what holds it is about 74 to 78; the motor cables' spare coil takes 6, two hooked at each of its three saddles, for the same reason (T-0456, T-0503)",
    "F-006": "two packs of 100 (sold in pairs), 18 used: the deck plates 6 (T-0311), the lift's stop 2 (T-0253), the screen frame 4, the board tray 6 (T-0412); none on the beam (T-0408)",
}

# Lines to re-read at the order point for a reason other than age: stock, end-of-life, or a page CI cannot read.
RECHECK = {
    "S-024": "measure one kit before anything is printed round it (B-002 step 45): the page gives the plate, spacers and screws but no wheel size, no wheel material and no hole places (its photographs show the drawn pattern)",
    "S-023": "end-of-life ('Last Chance'); cut by hand (T-0205, restated by T-0266): OpenBuilds cuts to order with no fee printed, but sells each piece as the next standard length up at a price no reader could get on 2026-12-13; if its rail prices can be read by then, five standard lengths cut to 543, 543, 236, 216 and 216 mm are the swap",
    "S-051": "look at Adafruit first ($7.95, out of stock on 2026-12-29): back in stock there it saves a parcel from the UK and about $20; then The Pi Hut (GBP 7.70, 4 left); SB Components shows 'In stock' without a count, so ask for four before paying",
    "S-077": "the page shows no stock count, only 'InStock' in its data",
    "S-007": "the page shows a cart button and no stock count, and says a buyer's mistake is not refunded: the part must read KVP04-1.1-24, the 24 V one",
    "S-089": "call or write first: stock is not shown, a factory order takes 1 to 2 weeks, the seller does not ship to California and does not take it back; Hyspeco ($39.59) had it on back order on 2026-12-29",
    "S-005": "Zoro shows no stock on its pages: check this line and every Zoro line in the cart (S-012, F-003, F-005, F-006, F-011, F-012, F-014 to F-027, F-029, S-014, S-031, S-044, S-071, S-073 to S-076, S-078, S-081, S-082, S-088, S-090)",
    "S-039": "2 to 3 weeks to ship; in the cart, try 32 links instead of the 50 priced, and see the shipping charge and any small-order charge (none is stated on the page)",
    "S-083": "2 to 3 weeks to ship; with S-039 from the same seller: try 16 links instead of the 60 priced",
    "S-047": "24 left on 2026-12-29, in the seller's China warehouse only: the longest delivery of the three motors",
    "S-063": "35 in stock on 2026-12-29; minimum order and shipping from China not read; one line from this seller",
    "S-064": "a marketplace seller with no stock wording; check the 6-pin end fits the motors' socket (ADR-0019 assumes a detachable 6-pin socket)",
    "S-066": "the seller showed 4 units again on 2026-12-29; 2 are needed",
    "S-068": "count the strands when it arrives: 26 or more, because the pairs bend with every move (ICD-02 section 8); the page gives no count",
    "S-084": "the US price was read on the sister part's page and the stock (852, again 2026-12-29) on DigiKey's South African page: open this line's own page (not opened on 2026-12-26 or 2026-12-29)",
    "S-015": "ten at $3.82 at Mouser; Newark showed $3.07 at 10: worth the move only if another line goes to Newark",
    "S-033": "Parts Express' own shop has the same jack at $0.77 (2026-12-04) but answers no reader: open it in a browser, it may be the cheaper parcel",
    "S-026": "the price is the page's $9.62 plus $3.47 for US stock (34 there on 2026-12-29); S-048 the same way, $10.27 plus $3.63 (38)",
    "S-069": "choose '25 Sheets, 800 Labels' (LA500070, $24.99; the page also sells up to 250 sheets at $169.99) and look at the shipping cost in the cart: the page states none, and the maker's eBay listing is $34.29 with shipping free",
    "S-057": "'262 ship on Jan. 4' on 2026-12-29; one line at this seller: if Mouser's own page shows a live price by then (about $20.10, a stored copy of 2026-10-26), move it to the Mouser cart and save the parcel",
    "S-053": "the page does not give the flange: 11.5 x 1.0 mm is drawn",
    "F-001": "V-slot is not named on the page: if one does not seat in the rail, buy Rat Rig's (the substitute)",
    "S-078": "no stock wording on Zoro's page, and the word 'linear' is not on it (read again 2026-12-29): B-001 A11 shows it",
}

# Sellers whose pages refuse the CI reader (`lanes/bom/price_urls.txt`, its header; the rows' stock notes), so their
# rows were read by an agent session only and no CI log keeps the read (T-0266).
SESSION_ONLY = {
    "Zoro": "answers the CI runner with 403, but for S-076 once on 2026-12-29; its pages show no stock wording",
    "DigiKey": "refuses the CI runner; S-042's page opened for the session on 2026-12-29, S-084's own page did not",
    "RobotShop": "answers the CI runner with a script challenge",
    "StepperOnline": "answers the CI runner with a script challenge",
    "Newegg (PISKEKAT)": "refuses the CI runner",
    "Mouser": "answers the CI runner with 'Access to this page has been denied'",
    "eBay (Parts Express)": "refuses the CI runner",
    "ZYLtech": "answers the CI runner with a script challenge",
    "SMC Pneumatics": "answers the CI runner with 'Access Denied'",
    "iColorPro": "answers the CI runner with a verification page (403)",
    "AHE": "answers the CI runner with a script challenge (403)",
    "Jameco": "answers the CI runner with a script challenge",
}

# Decided not to buy (T-0204): lines someone asked about that the order leaves out, and why.
NOT_BOUGHT = [
    ("Second microSD card for flashing the board", "none: the board is flashed with the Pi's own card first (T-0117); "
     "T-0143 added no row and T-0204 decided none is bought"),
]

# Things the bench requests say are already yours (B-001 and B-002, "Already yours"). Not bought, no ID.
BENCH_OWN = [
    ("Breadboard, jumper wires, GPIO extension board and ribbon (your Freenove kit)", "B-001, B-002"),
    ("A phone charger and a spare USB cable you can cut (5 V for the strips on the bench)", "B-001"),
    ("Multimeter with a current range and a continuity beep", "B-001, B-002"),
    ("A thermometer that reads a surface: a multimeter's thermocouple, or a kitchen probe thermometer (T-0231: not bought)", "B-002 steps 35 and 53"),
    ("Ruler with millimetre marks; kitchen scale reading 1 g; phone camera; desk lamp", "B-001, B-002"),
    ("Test cards: 100 chosen for B-001; 120 unsleeved bulk cards for B-002", "B-001, B-002"),
    ("About 1.5 kg of anything that can be strapped to the carriage", "B-002 stage 2"),
    ("A 0.15 mm feeler blade (the guide's set has it too: 0.15, 0.9 and 1.0 mm; T-0228, T-0234, T-0301)", "B-002 step 31"),
]

# Tools ADR-0016 C7 items 8 and 9 need that the assembly guide's table does not name yet, taken as owned (T-0337).
TOOLS_OWNED = []   # T-0292 put the 2.5 mm drill bit (if you have none: Chicago-Latrobe 47253, $1.89 at Zoro, G1830516, a stored
                   # copy of 2026-10-23) and the 3 mm hex key into the guide's table
# Rows of the guide's tools table a later decision made unnecessary: (how the row starts, why). The page leaves them out and
# says so; an entry whose row the guide has dropped does nothing (T-0337).
TOOLS_DROPPED = []

TYLER = [
    ("2026-12-04, R-20261204-2310-human-assist (`order-01-bench.md`)",
     "I approve the parts list at this time. I will not order until all parts have been fully integration tested "
     "and plans finalized. This allows the system to seal parts if it's determined to need different physical requirements"),
    ("2026-12-04 (ADR-0023)", "Yea stop showing awaiting approval"),
    ("2026-12-04, R-20261204-1525-human-assist (`order-01-bench.md`)", "Pi 4 is already owned"),
]


def _d(s):
    import datetime
    return datetime.date.fromisoformat(s)


def _money(x):
    return f"${D(x):,.2f}"


def _unit(x):
    """A unit price as it was read: two decimals, or more when the seller printed more (S-058 $0.463, T-0205)."""
    s = str(D(x).normalize()) if D(x) != D(x).quantize(D("0.01")) else f"{D(x):,.2f}"
    return f"${s}"


def _short(part, url):
    import re
    p = re.split(r" \(|: ", part)[0]
    if len(p) > 64:
        p = p[:61].rsplit(" ", 1)[0] + " …"
    return f"[{p}]({url})"


def _benches(used):
    import re
    return sorted(set(re.findall(r"B-00\d", used)))


def mark(r):
    m = "alternate" if r["id"] in ALTERNATE else r["use"]
    return m + {"if-not-owned": ", if not owned", "optional": ", optional"}.get(r["required"], "")


def kind(r):
    if r["required"] in ("if-not-owned", "optional"):
        return r["required"]
    return "alternate" if r["id"] in ALTERNATE else r["use"]


def in_bench_subset(r):
    return bool({"B-001", "B-002"} & set(_benches(r["used_in"])))


# Bought rows a bench page names without buying them for the bench (T-0266). Every other bought ID that B-001 or B-002
# cites is in the bench subset or owned: bench_gaps() fails --check otherwise.
BENCH_PAGES = ("B-001", "B-002")
BENCH_MENTIONED = {
    "F-006": "B-002 step 36 (g) tries one in the control board's holes by hand (T-0239): a look at the machine's part, skipped if the subset is ordered alone",
    "F-012": "B-002 step 36 (g) tries one in the vacuum sensor's holes by hand (T-0239): as F-006",
    "S-053": "B-002 step 36 (i) calipers one bearing's flange (T-0239): as F-006",
    "S-010": "B-002 names it only as the sensor that does S-049's job 'if it was ordered'; optional, out of the subset since T-0161",
    "S-045": "B-002 step 36 (d) measures the reach rail only if cad has not read it from a drawing: "
             "`cad/bought/mgn7.py` reads its counterbore [verified: CAT p. 88, 2026-12-11], so the step does not run",
    "S-080": "B-002 says the machine's heat-shrink is not used on the bench (its joints are cut off)",
}


def bench_cited():
    """{bench: set of S-/F- ids its page names}, read from human/bench/B-00n-*.md."""
    import re
    out = {}
    for b in BENCH_PAGES:
        pages = sorted((ROOT / "human" / "bench").glob(f"{b}-*.md"))
        out[b] = set(re.findall(r"\b[SF]-0\d\d\b", "".join(p.read_text() for p in pages)))
    return out


def bench_gaps():
    """Messages for bought ids a bench page cites that are neither in the bench subset, nor owned, nor named in
    BENCH_MENTIONED, and for BENCH_MENTIONED entries that no bench page cites or that are in the subset. [] = clean."""
    by_id = {r["id"]: r for r in rows()}
    cited = set().union(*bench_cited().values())
    out = []
    for i in sorted(cited):
        r = by_id.get(i)
        if r is None:
            out.append(f"{i}: cited by a bench page, no register row")
        elif r["required"] != "owned" and not in_bench_subset(r) and i not in BENCH_MENTIONED:
            out.append(f"{i}: cited by a bench page, bought, not in the bench subset (name B-00n in used_in, "
                       f"or say why in BENCH_MENTIONED)")
    for i in sorted(BENCH_MENTIONED):
        if i not in cited:
            out.append(f"{i}: in BENCH_MENTIONED but no bench page cites it")
        elif i in by_id and in_bench_subset(by_id[i]):
            out.append(f"{i}: in BENCH_MENTIONED and in the bench subset")
    return out


def guide_tools():
    """First cell of each row of the assembly guide's 'Tools you must own' table; [] if the table is not there."""
    if not GUIDE.exists():
        return []
    out, on = [], False
    for line in GUIDE.read_text().splitlines():
        if line.startswith("### "):
            on = line.strip() == "### Tools you must own"
        elif on and line.startswith("| ") and not line.startswith(("| Tool |", "| ---")):
            cells = [c.strip() for c in line.strip("|").split("|")]
            out.append((cells[0], cells[1] if len(cells) > 1 else ""))
    return out


def order_checks():
    bought = {r[0] for r in R if r[9] != "owned"}
    assert bought <= set(SPARES), f"bought rows with no spares line: {sorted(bought - set(SPARES))}"
    for name, d in (("SPARES", SPARES), ("ALTERNATE", ALTERNATE), ("AT_RISK", AT_RISK), ("RECHECK", RECHECK)):
        assert set(d) <= bought, f"{name} names a row that is not bought: {sorted(set(d) - bought)}"


def order_page():
    import datetime
    rs = [r for r in rows() if r["required"] != "owned"]
    owned = [r for r in rows() if r["required"] == "owned"]
    dates = sorted(r["date_verified"] for r in rs)
    oldest, newest = dates[0], dates[-1]
    stale_on = _d(oldest) + datetime.timedelta(days=STALE_DAYS)
    old = [r for r in rs if (_d(newest) - _d(r["date_verified"])).days > STALE_DAYS]
    total = lambda xs: sum((D(r["line_total_usd"]) for r in xs), D(0))
    by_kind = defaultdict(list)
    for r in rs:
        by_kind[kind(r)].append(r)
    sellers = defaultdict(list)
    for r in rs:
        sellers[r["vendor"]].append(r)
    free = {v for v in sellers if v in FREE_SHIP and total(sellers[v]) >= FREE_SHIP[v][0]}
    paid = len(sellers) - len(free)
    bench = [r for r in rs if in_bench_subset(r)]
    bench_sellers = {r["vendor"] for r in bench}
    mtotal, mrows = machine_total()
    L = []
    w = L.append
    w(f"# {ORDER_ID}: the one order — every bought part of the machine and of the bench tests")
    w("")
    w("**Status: PARTS LIST — not ordered; Tyler orders once, at the order point.** This page asks nothing of him. "
      "It replaces O-001 (`order-01-bench.md`) and O-002 (`order-02-lift-axis.md`), which now point here and keep "
      "Tyler's recorded words (ADR-0023, T-0120).")
    w("")
    w("> Generated by `python3 lanes/bom/build_bom.py` from the register (`release/bom/bom.csv`). Do not edit it by "
      "hand: the `bom` workflow runs `build_bom.py --check`, which fails when this page differs from the register. "
      "`build_bom.py --changes <ref>` prints what changed in the list since any commit.")
    w("")
    w("## Where it stands")
    w("")
    w("- **The order point is not reached** (ADR-0023: gate G3; `human/REVIEW.md` section 3 names the unmet lines). "
      "Until then agents change, add and drop lines as the design moves, and each change is shown to Tyler as a change "
      "to this list, never as a request.")
    w(f"- **Prices were read between {oldest} and {newest}**, each on the seller's page; each line's link and read "
      f"date are below and in `bom.csv` (`[verified: <url>, <date_verified>]`). **The oldest read passes "
      f"{STALE_DAYS} days on {stale_on}**: from that day every line read more than {STALE_DAYS} days before the order "
      "is re-read before ordering (ADR-0023, OP-8); \"Re-read before ordering\" below lists the lines already more than "
      f"{STALE_DAYS} days older than the newest read.")
    if UNPRICED:
        w(f"- **{len(UNPRICED)} decided machine lines have no read price yet** (\"Not priced yet\", below): every total "
          "here is a floor. OP-8 of ADR-0023 is not met until they have rows.")
    else:
        w("- **Every decided line has a read price** (\"Not priced yet\", below, is empty). The spools of filament are counted "
          "from a slicer's grams; nothing has been printed yet (S-086, S-081, S-087, S-093).")
    w("- Prices are single-unit list prices in USD before shipping and sales tax. Ships to the US, 120 V (C-02).")
    w("")
    w("## What it costs")
    w("")
    w("| Kind of line | Lines | Parts total |")
    w("| --- | --- | --- |")
    labels = [("machine", "Machine: in the finished machine (most also serve a bench test first)"),
              ("bench only", "Bench only: used by a bench test or as a tool, not in the machine"),
              ("alternate", "Alternates the bench chooses between (ADR-0023 decision 7.4)"),
              ("if-not-owned", "Only if you do not own one"),
              ("optional", "Optional")]
    for k, label in labels:
        if by_kind[k]:
            w(f"| {label} | {len(by_kind[k])} | {_money(total(by_kind[k]))} |")
    w(f"| **Everything in this order** | **{len(rs)}** | **{_money(total(rs))}** `[derived: build_bom.py, the sum of "
      f"the lines below]` |")
    ship = PARCEL * paid
    w(f"| Shipping | {len(sellers)} sellers, {len(free)} of them free at these carts ({', '.join(sorted(free))}) | "
      f"about {_money(ship)} `[assumed: {_money(PARCEL)} a paid parcel]` |")
    w("| Sales tax | | not included |")
    w(f"| Already yours, not bought | {len(owned)} | {_money(total(owned))} if bought |")
    w(f"| Not priced yet | {len(UNPRICED)} | not in any total |")
    w("")
    w(f"The machine total the register prints (`use` machine, including the cord and wire set) is **{_money(mtotal)}** "
      f"over {len(mrows)} rows `[derived: build_bom.py]`.")
    w("")
    w("## The bench subset: what to order alone to run B-001 and B-002 first")
    w("")
    w("ADR-0023 decision 5: if Tyler chooses to order the bench parts sooner, these lines are that order and nothing "
      "else changes. They are marked **⚑** in the tables below. Most of them also go into the machine afterwards.")
    w("")
    w(f"**{len(bench)} lines, {_money(total(bench))}, from {len(bench_sellers)} sellers** `[derived: lines whose "
      f"used_in names B-001 or B-002]`: " + ", ".join(r["id"] for r in sorted(bench, key=lambda r: r["id"])) + ".")
    w("")
    w("Every bought ID the two bench pages cite is in it, is already yours, or is named here as not bought for the bench "
      "(`build_bom.py --check` fails otherwise, T-0266):")
    w("")
    for i in sorted(BENCH_MENTIONED):
        w(f"- **{i}**: {BENCH_MENTIONED[i]}")
    w("- **A second microSD card** (T-0161 asked for one if the board was not to borrow S-028): not bought; the board is "
      "flashed from S-028 first (B-002 setup J; \"Decided not to buy\", below).")
    w("")
    w("## How to read a line")
    w("")
    w("- **Mark**: `machine`, `bench only` or `alternate`; `if not owned` and `optional` where they apply.")
    w("- **Bench**: the bench tests that use the line; **⚑** = in the bench subset.")
    w("- **Spares**: what is bought beyond what is used, and why. Where a spare is cheap (at most "
      f"{_money(CHEAP_SPARE)} a unit `[assumed]`), a bench-touched line carries one, so a part broken on the bench does "
      "not need a second order.")
    w("- **At risk if**: the bench test whose failure would make the line wrong (ADR-0023 decision 6). If B-002 stage 1 "
      "fails (one cup does not lift exactly one card), the fallback changes the concept and more than the marked lines "
      "are at risk; how many is not known.")
    w("")
    w("## By seller (one cart each)")
    for v in sorted(sellers, key=lambda v: (-total(sellers[v]), v)):
        xs = sorted(sellers[v], key=lambda r: r["id"])
        note = ""
        if v in FREE_SHIP:
            th, tag = FREE_SHIP[v]
            note = f" · ships free at {_money(th)} {tag}: {'met' if v in free else 'not met'}"
        w("")
        w(f"### {v} — {_money(total(xs))}, {len(xs)} line{'s' if len(xs) > 1 else ''}{note}")
        w("")
        w("| ID | Part (link) | Seller's no. | Qty | Unit | Line | Read on | Mark | Bench | Spares | At risk if |")
        w("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for r in xs:
            b = ", ".join(_benches(r["used_in"])) or "—"
            if in_bench_subset(r):
                b = "⚑ " + b
            w(f"| {r['id']} | {_short(r['part'], r['url'])} | {r['vendor_part_no'] or '—'} | {r['qty']} | "
              f"{_unit(r['unit_price_usd'])} | {_money(r['line_total_usd'])} | {r['date_verified']} | {mark(r)} | {b} | "
              f"{SPARES[r['id']]} | {AT_RISK.get(r['id'], '—')} |")
    w("")
    w("## Re-read before ordering")
    w("")
    w(f"Every price is re-read at the order point if it is more than {STALE_DAYS} days old (ADR-0023). "
      + (f"**Older than {STALE_DAYS} days before the newest read ({newest}):** "
         + ", ".join(f"{r['id']} ({r['date_verified']})" for r in old) + "."
         if old else f"No line is more than {STALE_DAYS} days older than the newest read ({newest})."))
    w("")
    so = [r for r in rs if r["vendor"] in SESSION_ONLY]
    w(f"**Read by a session only** ({len(so)} lines, {_money(total(so))}): these sellers' pages refuse the CI reader, so "
      "each price rests on one agent session's read, with no CI log behind it `[derived: build_bom.py SESSION_ONLY]`:")
    w("")
    for v in sorted(SESSION_ONLY):
        ids = sorted(r["id"] for r in so if r["vendor"] == v)
        if ids:
            w(f"- {v} ({SESSION_ONLY[v]}): {', '.join(ids)}")
    w("")
    w("Re-read for stock or lead time whatever its date:")
    w("")
    for i in sorted(RECHECK):
        w(f"- **{i}**: {RECHECK[i]}")
    w("")
    w("## Not priced yet (decided, no row)")
    w("")
    w("Each becomes a line of this page when a price is read on a seller's page; none is estimated.")
    w("")
    w("| What | Quantity | Why no row | Who closes it |")
    w("| --- | --- | --- | --- |")
    for what, qty, why, who in UNPRICED:
        w(f"| {what} | {qty} | {why} | {who} |")
    w("")
    w("## Decided not to buy")
    w("")
    for what, why in NOT_BOUGHT:
        w(f"- {what}: {why}")
    w("")
    w("## You need to own")
    w("")
    w("Not bought in this order.")
    w("")
    w("**Already yours** (register rows marked `owned`; Tyler, 2026-12-04):")
    w("")
    for r in owned:
        w(f"- {r['id']} {_short(r['part'], r['url'])}: your CanaKit Raspberry Pi 4 4 GB kit")
    w("")
    tools = guide_tools()
    w("**Tools the assembly guide asks for** (`release/guide/ASSEMBLY.md`, \"Tools you must own\"; read by this "
      "script, so the list follows the guide):")
    w("")
    if tools:
        for t, why in tools:
            if not any(t.startswith(d) for d, _ in TOOLS_DROPPED):
                w(f"- {t}: {why}")
    else:
        w("- (the guide's table was not found: check `release/guide/ASSEMBLY.md`)")
    w("")
    if TOOLS_OWNED:
        w("**Also needed, not in the guide's table yet** (that you own them is `[assumed]`):")
        w("")
        for t, why in TOOLS_OWNED:
            w(f"- {t}: {why}")
        w("")
    for t, why in TOOLS_DROPPED:
        if any(g.startswith(t) for g, _ in tools):
            w(f"Left out of the list above: {t[0].lower() + t[1:]}: {why}.")
            w("")
    w("A tool that is to be bought (calipers S-034, the M5 tap S-075, the M3 tap S-082 if you have none, glue S-073) is a "
      "line of this order instead. Filament is S-086, S-081, S-087 and S-093.")
    w("")
    w("**For the bench tests** (B-001 and B-002, \"Already yours\"):")
    w("")
    for t, where in BENCH_OWN:
        w(f"- {t} ({where})")
    w("")
    w("## If a bench test fails: the supplementary list")
    w("")
    w("ADR-0023 decision 7: a failed bench test leads to a redesign, then to a second, smaller list. It has this shape "
      "and no other:")
    w("")
    w("- File `human/orders/order-NN-supplement-B-xxx.md`, written by `bom` after the redesign passes the hardware gate "
      "and the fit and sweep checks again (OP-2 to OP-6).")
    w("- Status line: \"PARTS LIST — not ordered; Tyler places it.\" It is a list, never a request.")
    w("- One table of only the lines to add: `ID | Part (link) | Qty | Unit | Line | Read on | Replaces | Becomes spare "
      "| Because`, where *Because* names the bench verdict and the redesign's finding; then its total and its sellers.")
    w("- The register gets the new rows first, so `build_bom.py --changes` shows the same lines.")
    w("")
    w("## Tyler's words on ordering (verbatim)")
    w("")
    for where, words in TYLER:
        w(f"- {where}: \"{words}\"")
    w("")
    w("\"seal\" is read as \"swap\" (R-20261204-2310-human-assist): agents may change, add or drop lines while the design "
      "moves.")
    return "\n".join(L) + "\n"


def validate():
    ids = [r[0] for r in R]
    assert len(ids) == len(set(ids)), "duplicate id"
    assert all(r[6].startswith("https://") and D(r[3]) > 0 for r in R)
    assert set(READ_ON) <= set(ids), "READ_ON names a row that does not exist"
    assert set(USE) <= set(ids) and set(USE.values()) <= {"machine", "bench only", "owned"}, "unknown USE"
    assert all(r[8] in ("O-003", "none") and r[9] in REQUIRED for r in R), "unknown order or required"
    assert all((r[8] == "none") == (r[9] == "owned") for r in R), "an owned row is in the order, or a bought row is not"
    order_checks()
    assert MAG_USED == 46 and f"{MAG_USED} used" in SPARES["S-041"], "S-041's count and the magnet tally disagree"
    gaps = bench_gaps()
    assert not gaps, "bench subset: " + "; ".join(gaps)
    gaps = printed_gaps()
    assert not gaps, "printed pieces: " + "; ".join(gaps)
    gaps = spool_gaps()
    assert not gaps, "filament: " + "; ".join(gaps)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if bom.csv does not match the register")
    ap.add_argument("--changes", nargs="+", metavar="REF", help="REF [TO]: what changed since the register at REF")
    a = ap.parse_args()
    validate()
    if a.changes:
        if len(a.changes) > 2:
            ap.error("--changes takes one or two git refs")
        report(*a.changes)
        sys.exit(0)
    if a.check:
        assert OUT.read_text() == render(), "release/bom/bom.csv is stale: run lanes/bom/build_bom.py"
        assert ORDER_OUT.exists() and ORDER_OUT.read_text() == order_page(), \
            f"{ORDER_OUT.relative_to(ROOT)} is stale: run lanes/bom/build_bom.py"
    else:
        OUT.write_text(render())
        ORDER_OUT.write_text(order_page())
    summary()
