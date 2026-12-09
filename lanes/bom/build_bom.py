#!/usr/bin/env python3
"""Source of release/bom/bom.csv (T-0022, T-0086, T-0119).

  python3 lanes/bom/build_bom.py                   rebuild bom.csv and print each order's totals
  python3 lanes/bom/build_bom.py --check           fail if bom.csv does not match this register (CI)
  python3 lanes/bom/build_bom.py --changes REF [TO]
        print what changed in the parts lists since the register at git ref REF (to TO, or to this register):
        lines added, dropped, and lines whose part, seller, quantity, price, order or `required` changed, with the
        old and new totals per order and overall. Reads the old bom.csv with `git show`; no network, writes nothing.

`required` is yes (needed), if-not-owned, optional, or owned: Tyler already has the part, so it is never bought and
is left out of every total (S-001, S-028, S-029: his CanaKit Pi 4 kit, human/orders/order-01-bench.md, "Tyler's notes").

Every row's price was read on the vendor page on its date_verified: DATE, unless the row is in READ_ON.
A part with no price read on a page does not get a row; it is listed in a bom finding instead.
CI runs --check (.github/workflows/bom.yml), so a register edit without a rebuilt bom.csv fails.
"""
import argparse, csv, io, subprocess, sys, pathlib
from collections import defaultdict
from decimal import Decimal as D

DATE = "2026-12-04"
# Rows read again, or first read, on a later day (T-0077, T-0086 and T-0136 on 2026-12-05; see lanes/bom/findings/T-0136.md).
READ_ON = {i: "2026-12-05" for i in ("S-011", "S-015", "S-020", "S-021", "S-022", "S-023", "S-024", "S-025", "S-026", "S-039",
                                     "F-001", "F-002", "F-003", "F-004", "F-005")}
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "release" / "bom" / "bom.csv"
REL = "release/bom/bom.csv"
REQUIRED = ("yes", "if-not-owned", "optional", "owned")
COUNTED = REQUIRED[:3]                 # owned lines are never bought, so no total includes them
COLS = ["id", "part", "qty", "unit_price_usd", "line_total_usd", "vendor", "vendor_part_no", "url",
        "date_verified", "stock_note", "order", "required", "used_in", "substitute"]

# id, part, qty, unit price, vendor, vendor pn, url, stock note, order, required, used in, substitute
R = [
 ("S-001", "Raspberry Pi 4 Model B, 2 GB (C-01)", 1, "67.50", "PiShop.us", "SC0193",
  "https://www.pishop.us/product/raspberry-pi-4-model-b-2gb/", "in stock; limit 1 per order", "O-001", "owned", "B-001; B-002",
  "4 GB at PiShop.us $100.00 https://www.pishop.us/product/raspberry-pi-4-model-b-4gb/"),
 ("S-028", "microSD card 32 GB with Raspberry Pi OS (SanDisk)", 1, "19.95", "PiShop.us", "",
  "https://www.pishop.us/product-category/raspberry-pi/sd-cards/", "add-to-cart shown; speed class not shown", "O-001", "owned", "B-001; B-002",
  "any 16 GB or larger card already owned"),
 ("S-029", "Raspberry Pi USB-C power supply 5.1 V 3 A, North American plug (C-02, C-05)", 1, "16.00", "SparkFun", "TOL-15448",
  "https://www.sparkfun.com/products/15448", "in stock", "O-001", "owned", "B-001; B-002", "any official Pi 4 supply"),
 ("S-002", "Raspberry Pi Camera Module 3, standard lens", 1, "32.95", "SparkFun", "SEN-21331",
  "https://www.sparkfun.com/raspberry-pi-camera-module-3.html", "in stock", "O-001", "yes", "B-001", "same module from another approved reseller"),
 ("S-003", "Raspberry Pi Camera Module 3 Wide", 1, "45.05", "SparkFun", "SEN-21332",
  "https://www.sparkfun.com/raspberry-pi-camera-module-3-wide-angle.html", "in stock", "O-001", "yes", "B-001",
  "Adafruit 5658 $38.50 in stock https://www.adafruit.com/product/5658"),
 ("S-004", "5 V COB LED strip, 5 mm wide, 4000 K, Ra>90, 8 W/m, cut every 25 mm, 5 m roll", 1, "12.98", "superlightingled", "FSLCOB-XINSUN-320DW5",
  "https://www.superlightingled.com/5mm-thin-dimmable-white-5v-battery-powered-cob-led-strip-light-320-chips-m-p-6582.html",
  "various options in stock; ships from China", "O-001", "yes", "B-001", "none found with CRI 90, 5 V and a short cut; see finding T-0022"),
 ("S-030", "2-pin solderless COB strip connector with 15 cm lead (5 mm strip)", 2, "1.29", "superlightingled", "",
  "https://www.superlightingled.com/5mm-thin-dimmable-white-5v-battery-powered-cob-led-strip-light-320-chips-m-p-6582.html",
  "listed as an accessory on the strip page", "O-001", "yes", "B-001", "solder two wires to the strip pads"),
 ("S-005", "Bellows suction cup Schmalz 10.01.06.00086 (FSGA 11 SI-55 M5-AG; 13 mm max dia, 1.5 folds, silicone, M5)", 2, "15.19", "Zoro", "G911938482",
  "https://www.zoro.com/schmalz-bellow-suction-cup-15-10010600086/i/G911938482", "stock not shown on page", "O-001", "yes", "B-002",
  "same part, Automation Distribution https://automationdistribution.com/schmaltz-fsga-11-si-55-m5-ag (price only in cart)"),
 ("S-007", "24 V vacuum pump and 24 V 3-way valve, harnessed (Opulo LumenPnP set)", 1, "40.00", "Opulo", "",
  "https://www.opulo.io/products/vacuum-pump-and-valve-set", "estimated 2 week lead time", "O-001", "yes", "B-002", "none chosen (ADR-0002)"),
 ("S-010", "Pressure sensor breakout, MPRLS 0-25 psi absolute, I2C", 1, "29.95", "Adafruit", "3965",
  "https://www.adafruit.com/products/3965", "65 in stock", "O-001", "yes", "B-002", "same part at Mouser 485-3965 (USD price not read)"),
 ("S-011", "Polyurethane tube 4 mm OD x 2.5 mm ID, 100 ft, red, Zoro Select PU04MAR (bend radius 1/4 in; vacuum rating 28 in Hg; Shore A 98; C-126, C-219)", 1, "28.59", "Zoro", "G0334485",
  "https://www.zoro.com/zoro-select-tubing-poly-4mm-od-200-psi-red-pu04mar/i/G0334485/", "stock not shown on page; add-to-cart seller (read by T-0136)", "O-001", "yes", "B-002; machine vacuum line",
  "SMC TU0425G4-20, 20 m, $11.47 at Motion 04576996, but quote-only ('This product requires a Quote Request', read 2026-12-05) https://www.motion.com/products/sku/04576996; not Zoro 1PBR3 (rated 15.9 mm bend radius, 'Not Rated for Vacuum')"),
 ("S-012", "Push-in fitting, M5 male to 4 mm tube, SMC KQ2H04-M5A", 2, "1.79", "Zoro", "G5001026",
  "https://www.zoro.com/smc-push-fit-adapter-fitting-push-to-connect-x-male-metric-4mm-tube-od-5-mm-pipe-size-brass-kq2h04-m5a/i/G5001026/",
  "stock not shown on page", "O-001", "yes", "B-002",
  "NITRA MS4M-M5 5-pack $8.00 105 available; vacuum-rated on its cutsheet https://www.automationdirect.com/adc/shopping/catalog/pneumatic_components/push-to-connect_r-thread_pneumatic_fittings_(thermoplastic)/male_straight_(hex_body)/ms4m-m5"),
 ("S-013", "Silicone tube 3 mm ID x 5 mm OD, 1 m", 2, "2.50", "Adafruit", "4661",
  "https://www.adafruit.com/products/4661", "25 in stock", "O-001", "yes", "B-002", "any 3 mm ID soft silicone tube"),
 ("S-014", "Push-in union tee, 4 mm, SMC KQ2T04-00A (splitter if the pump ports take 4 mm tube)", 1, "3.25", "Zoro", "G5047743",
  "https://www.zoro.com/smc-union-tee-4mm-tubextube-kq2t04-00a/i/G5047743/", "stock not shown on page", "O-001", "yes", "B-002",
  "SMC KQ2U04-00A wye $5.15 https://www.zoro.com/smc-push-fit-wye-fitting-push-to-connect-x-push-to-connect-x-push-to-connect-4mm-tube-od-plastic-kq2u04-00a/i/G5048224"),
 ("S-031", "Barbed vacuum tee assortment 1/8 to 3/8 in, Motormite 47328 (splitter if the ports need soft tube)", 1, "7.15", "Zoro", "G9327426",
  "https://www.zoro.com/motormite-hard-vacuum-tubing-connector-assortment-47328-47328/i/G9327426/", "stock not shown on page", "O-001", "yes", "B-002",
  "Eldon James T0-2-BN 1/8 in tee 10-pack $11.29 https://www.zoro.com/eldon-james-tee-nylon-barbed18in-pk10-t0-2-bn/i/G0455217"),
 ("S-015", "Contact switch, Omron/Aratas D2F-01FL-D (hinge lever, gold contacts, solder lugs)", 10, "2.96", "Mouser", "653-D2F-01FLD",
  "https://www.mouser.com/ProductDetail/Omron-Electronics/D2F-01FL-D?qs=u4%252BeTlRBLCTNsINgPCvsPQ%3D%3D", "282 in stock, can ship immediately (read by T-0077); $2.96 is the 10-off price, $3.57 at 1", "O-001", "yes",
  "B-002 (cup, Z home); machine: cup, X, Y and Z home, three tray switches (7); 3 spares",
  "Newark 89C4452 $3.75, 693 in stock https://www.newark.com/omron-electronic-components/d2f-01fl-d/microswitch-lever-spdt-0-1a-250vdc/dp/89C4452"),
 ("S-016", "Plunger spring, Lee Spring CI 010D 13 S316: 3.05 mm OD, 38.1 mm free, 0.4 lb/in (0.07 N/mm), 316 stainless", 2, "9.21", "Lee Spring", "CI 010D 13 S316",
  "https://www.leespring.com/compression-specific/291511", "stock not shown on page; price is for 1-19", "O-001", "yes", "B-002",
  "RS PRO 821-251 (the T-0054 choice): UK only, export by quotation"),
 ("S-017", "Control board, BIGTREETECH SKR Mini E3 V3.0", 1, "35.95", "ZYLtech", "CMP-SKI-MINIE3",
  "https://www.zyltech.com/genuine-skr-mini-e3-v3-0-control-board-3d-printer-control-board-by-bigtree-tech", "in stock; ships from Houston", "O-001", "yes", "B-002",
  "maker's shop $52.99, ships from China https://biqu.equipment/products/bigtreetech-skr-mini-e3-v2-0-32-bit-control-board-for-ender-3?view=quick_view"),
 ("S-018", "24 V 3.75 A 90 W desktop adapter, Mean Well GST90A24-P1M (5.5 x 2.5 mm plug; no mains cord)", 1, "30.80", "Mouser", "709-GST90A24-P1M",
  "https://www.mouser.com/ProductDetail/MEAN-WELL/GST90A24-P1M?qs=V113mesSgrh2Q0V5eYIB5A%3D%3D", "1351 can ship immediately", "O-001", "yes", "B-002",
  "Mean Well GST120A24-P1M $44.70, 21 in stock https://www.jameco.com/z/GST120A24-P1M-MEAN-WELL-Power-Supply-Regulated-Desktop-Power-Adapter-24V-5A-120W-2-5mm-Plug_2223646.html"),
 ("S-032", "Mains cord, NEMA 5-15P to IEC C13, 18 AWG, 6 ft, Volex 17249 10 B1 (C-02)", 1, "5.86", "Mouser", "686-17249",
  "https://www.mouser.com/c/wire-cable/cable-assemblies/ac-power-cords/?plug=NEMA+5-15P&receptacle=IEC-320-C13&wire+gauge+-+awg=18+AWG", "3512 in stock", "O-001", "if-not-owned", "B-002",
  "any desktop-PC or monitor power cord"),
 ("S-033", "DC power jack 2.5 x 5.5 mm to screw terminals", 2, "0.77", "Parts Express", "335-373",
  "https://parts-express.com/2.5-x-5.5mm-Power-Jack-to-Screw-Terminals-335-373", "785 in stock", "O-001", "yes", "B-002",
  "Velleman CD018-1 at Jameco 2227233 (price not read)"),
 ("S-006", "Comparison cup, 16 mm bellows, silicone, M5: SMC ZPT16BS-B5 (C-03)", 1, "14.36", "SMC Pneumatics", "ZPT16BS-B5",
  "https://www.smcpneumatics.com/ZPT16BS-B5.html", "86 available to ship", "O-001", "optional", "B-002 step 16", "none"),
 ("S-008", "Comparison pump, 4.5 V, ZR370-02PM (C-03)", 1, "7.95", "Adafruit", "4699",
  "https://www.adafruit.com/product/4699", "in stock", "O-001", "optional", "B-002 step 16", "none"),
 ("S-009", "Comparison valve, 6 V 3-way, DFRobot DFR0866 (C-03)", 1, "4.00", "DFRobot", "DFR0866",
  "https://www.dfrobot.com/product-2373.html", "in stock (page metadata only)", "O-001", "optional", "B-002 step 16", "none"),
 ("S-034", "Digital calipers 150 mm, 0.01 mm resolution (C-08)", 1, "19.95", "SparkFun", "TOL-10997",
  "https://www.sparkfun.com/6-digital-calipers.html", "page shows both in stock and backorder", "O-001", "optional", "B-003; B-004; B-002", "any 150 mm calipers reading 0.01 or 0.02 mm"),
 ("S-035", "Hook-up wire, 22 AWG stranded, six 25 ft spools", 1, "25.95", "SparkFun", "PRT-11375",
  "https://www.sparkfun.com/hook-up-wire-assortment-stranded-22-awg.html", "page shows both in stock and backorder", "O-001", "optional", "B-002", "any thin stranded wire already owned"),
 # Lift axis and motors: order O-002 (T-0086), for B-002 stage 2 and the machine (ADR-0016). A parts list, not ordered.
 ("S-020", "T8 lead screw, 8 mm lead (4-start, 2 mm pitch), 200 mm, stainless, no nut; trimmed to 182 mm for the machine (ADR-0016)", 1, "7.99", "RobotShop", "RB-Sct-2402 (ServoCity 3501-0804-0200)",
  "https://robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-200mm-length", "On Demand: 'not normally stocked', ordered from the supplier; checkout open, no returns on On Demand items (re-read by T-0136)", "O-002", "yes",
  "B-002 stage 2; machine lift",
  "250 mm RB-Sct-2329 $8.99 On Demand https://www.robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-250mm-length; 400 mm RB-Sct-2183 $11.99 On Demand https://robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-400mm-length"),
 ("S-021", "Anti-backlash nut, brass, T8x8 (the T8x2 option only with S-022)", 1, "6.95", "ZYLtech", "HW-SC-ANTB-NUT-P",
  "https://zyltech.com/8mm-lead-screw-trapezoidal-acme-brass-anti-backlash-nut-t8x8-or-t8x2", "In Stock (re-read by T-0136)", "O-002", "yes", "B-002 stage 2; machine lift",
  "OpenBuilds 1055-Set $9.99 https://us.openbuilds.com/anti-backlash-nut-block-for-8mm-metric-lead-screw"),
 ("S-022", "T8 leadscrew, 2 mm lead, 400 mm, with nut (fallback if B-002 steps 19-20 fail)", 1, "19.99", "VXB", "",
  "https://vxb.com/products/400mm-long-lead-screw-and-a-nut", "stock not shown; add-to-cart shown; 5-10 business days to process (re-read by T-0136)", "O-002", "optional", "B-002 stage 2 fallback", "none read"),
 ("S-023", "2020 V-slot extrusion, 1.5 m bar, silver; cut by hand: bar 1 = track rail 808 + mast column 240, bar 2 = top guide rail 808 (C-127)", 2, "22.00", "Printed Solid", "V-Rail 2020 1.5 m",
  "https://www.printedsolid.com/products/v-slot-extrusion", "In stock, 'Last Chance': end-of-life; ships from Delaware", "O-002", "yes",
  "B-002 stage 2 (column); machine track rail, mast, top guide rail",
  "pre-cut, no sawing: Bulk-Man 3D on eBay, 100-1500 mm in 50 mm steps incl. 250 and 800, $16.28/ea, 5 available, ships from China https://ebay.com/itm/125445516093; OpenBuilds cuts V-slot to +/-1 mm in the US (price not read) https://support.openbuilds.com/support/solutions/articles/65000167794-custom-cuts-and-tapping"),
 ("S-024", "V-slot gantry kit 20 mm: plate, 4 solid V-wheel kits, spacers, screws (lift carriage and track cart)", 2, "31.99", "OpenBuilds", "1195-Set",
  "https://us.openbuilds.com/v-slot-gantry-kit-20mm", "Unavailable on three reads (2026-12-04, 2026-12-05 twice); kept, re-read at the order point (C-145, C-221)", "O-002", "yes", "B-002 stage 2 (lift); machine lift carriage and track cart",
  "3D Printing Canada/USA gantry plate with 24 mm POM V-wheels RM-PRCA-1GP $32.95 (currency not stated on the .ca page), 'In stock (3 units)', a plate with wheels, not a kit (read 2026-12-05) https://ca.robotshop.com/products/3d-printing-canada-usa-3d-printing-canada-openbuilds-v-slot-gantry-plate-2020-extrusion-with-24mm-pom-v-wheels"),
 ("S-025", "Flexible shaft coupler 5 mm to 8 mm", 1, "4.95", "Adafruit", "1176",
  "https://www.adafruit.com/product/1176", "In stock (re-read by T-0136)", "O-002", "yes", "B-002 stage 2; machine lift",
  "ServoCity clamping coupler $5.99 https://www.robotshop.com/products/servocity-flexible-clamping-shaft-coupler-5mm-8mm"),
 ("S-026", "Stepper motor NEMA 17, StepperOnline 17HS19-2004S1 (59 Ncm, 2 A, 42 x 42 x 48 mm, 5 mm shaft, 1 m cable)", 3, "13.09", "StepperOnline", "17HS19-2004S1",
  "https://omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-and-connector.html", "US warehouse 'In stock' 41, China 4699 (re-read by T-0136); price is $9.62 + $3.47 US-stock surcharge; the seller still sells S1, S2 is its separate full-D-cut listing", "O-002", "yes",
  "B-002 stage 2 (lift, 1); machine track, lift, reach (3)", "none read"),
 ("S-039", "Cable drag chain, 10 x 10 mm inside, 1 m, bend radius R18", 1, "49.93", "VXB", "",
  "https://vxb.com/products/cnc-cable-drag-chain-10mm-by-10mm-inner-size-1-met", "add-to-cart shown; 5-10 business days to process (read by T-0077)", "O-002", "yes", "machine: track loop and mast loop",
  "Fruugo 10x10 nylon 1 m $30.95 + $15.49 shipping, ships from China, no bend radius stated https://www.fruugo.us/1-meter-nylon-cable-drag-chain-10x10-flexible-carrier-for-smooth-cable-management-cnc-3d-printer/p-459337717"),
 ("F-001", "Drop-in tee nut M5 for 20-series V-slot, 25 pack", 1, "5.24", "Rat Rig (US store)", "HW1031NK",
  "https://us.ratrig.com/drop-in-tee-nuts.html", "In stock", "O-002", "yes", "B-002 stage 2; machine rail, mast and bracket fixings (count from cad)",
  "3D Printing USA 10-pack $3.99 (read 2026-12-05: 'Prices in USD'; stock unclear, 'Notify me when available' shown) https://3dprintingusa.com/products/m5-drop-in-t-nuts-for-v-slot-20-series-10-pack"),
 ("F-002", "Socket head cap screw M5 x 0.8 x 12 mm, low profile, black oxide, 100 pack", 1, "8.39", "Zoro", "G2997644 (Zoro Select M07080.050.0012)",
  "https://www.zoro.com/zoro-select-m5-080-socket-head-cap-screw-low-profile-black-oxide-steel-12-mm-length-100-pk-m070800500012/i/G2997644/", "stock not shown on page", "O-002", "yes",
  "B-002 stage 2; machine: printed parts to tee nuts (lengths from cad)",
  "Zoro Select M5 x 16 low-profile zinc-plated 100 pack $11.65, M07090.050.0016 (read 2026-12-05; stock not shown) https://www.zoro.com/i/G2652435/"),
 ("F-003", "Socket head cap screw M3 x 0.5 x 10 mm, DIN 912, 316 stainless, 50 pack: motor mounting (4 per NEMA 17; holes 'M3 depth 4.5 min', C-220) and printed mounts", 1, "3.89", "Zoro", "G3276777 (Zoro Select M55050.030.0010)",
  "https://zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-10-mm-length-50-pk-m550500300010/i/G3276777", "stock not shown on page", "O-002", "yes",
  "B-002 stage 2 (motor on P-010, P-008 bracket); machine: three motor mounts (12) and printed mounts",
  "Zoro Select M3 x 8 button head 18-8 50 pack $2.15, M51030.030.0008 (read 2026-12-05; for a motor flange of 4 mm or less) https://zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-8-mm-length-50-pk-m510300300008/i/G9681196"),
 ("F-004", "Socket head cap screw M3 x 0.5 x 16 mm, DIN 912, 18-8 stainless, 50 pack: through-bolts for printed parts into a captive nut (C-220)", 1, "3.39", "Zoro", "G5339582 (Zoro Select M51050.030.0016)",
  "https://www.zoro.com/zoro-select-m3-050-socket-head-cap-screw-socket-plain-18-8-stainless-steel-16-mm-length-50-pk-m510500300016/i/G5339582/", "stock not shown on page", "O-002", "yes",
  "B-002 stage 2 (P-008 to P-010); machine printed mounts (count from cad)",
  "Zoro Select M3 x 6 DIN 912 18-8 50 pack $1.39, M51050.030.0006 (read 2026-12-05; for thin clamps only) https://www.zoro.com/zoro-select-m3-050-socket-head-cap-screw-plain-stainless-steel-6-mm-l-50-pk-m510500300006/i/G6209637/"),
 ("F-005", "Thin hex nut M3 x 0.5, DIN 439B, A2 stainless, 5.5 mm across flats, 1.8 mm high, 100 pack: captive nuts in printed parts (C-220)", 1, "4.19", "Zoro", "G1843031 (Zoro Select M51090.030.0001)",
  "https://zoro.com/zoro-select-thin-hex-nut-m3-050-a2-stainless-steel-not-graded-plain-180-mm-ht-100-pk-m510900300001/i/G1843031", "stock not shown on page", "O-002", "yes",
  "B-002 stage 2 (P-008 to P-010); machine printed mounts",
  "Newport Fasteners M3 DIN 934 full nut, 2.4 mm high, A4, 100 pack $26.99, 104702-PR-100 (read 2026-12-05) https://www.zoro.com/newport-fasteners-hex-nut-m3-05-stainless-steel-not-graded-plain-240-mm-ht-100-pk-104702-pr-100/i/G206310320/"),
]

def rows():
    for (i, part, qty, price, vendor, pn, url, stock, order, req, used, sub) in R:
        yield dict(id=i, part=part, qty=qty, unit_price_usd=price, line_total_usd=str(D(price) * qty), vendor=vendor,
                   vendor_part_no=pn, url=url, date_verified=READ_ON.get(i, DATE), stock_note=stock, order=order, required=req,
                   used_in=used, substitute=sub)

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


def summary():
    rs = list(rows())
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
    lines = changes(register_at(ref), new)
    head = f"parts lists: {ref} -> {to or 'this register'}"
    print(head + (": no change" if not lines else ""))
    for line in lines:
        print(line)
    return lines


def validate():
    ids = [r[0] for r in R]
    assert len(ids) == len(set(ids)), "duplicate id"
    assert all(r[6].startswith("https://") and D(r[3]) > 0 for r in R)
    assert set(READ_ON) <= set(ids), "READ_ON names a row that does not exist"
    assert all(r[8] in ("O-001", "O-002") and r[9] in REQUIRED for r in R), "unknown order or required"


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
    else:
        OUT.write_text(render())
    summary()
