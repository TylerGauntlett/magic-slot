#!/usr/bin/env python3
"""Source of release/bom/bom.csv (T-0022). Run: python3 lanes/bom/build_bom.py [--check]

Every row's price was read on the vendor page on the date in DATE. A part with no price
read on a page does not get a row; it is listed in lanes/bom/findings/T-0022.md instead.
"""
import csv, io, sys, pathlib
from collections import defaultdict
from decimal import Decimal as D

DATE = "2026-12-04"
OUT = pathlib.Path(__file__).resolve().parents[2] / "release" / "bom" / "bom.csv"
COLS = ["id", "part", "qty", "unit_price_usd", "line_total_usd", "vendor", "vendor_part_no", "url",
        "date_verified", "stock_note", "order", "required", "used_in", "substitute"]

# id, part, qty, unit price, vendor, vendor pn, url, stock note, order, required, used in, substitute
R = [
 ("S-001", "Raspberry Pi 4 Model B, 2 GB (C-01)", 1, "67.50", "PiShop.us", "SC0193",
  "https://www.pishop.us/product/raspberry-pi-4-model-b-2gb/", "in stock; limit 1 per order", "O-001", "if-not-owned", "B-001; B-002",
  "4 GB at PiShop.us $100.00 https://www.pishop.us/product/raspberry-pi-4-model-b-4gb/"),
 ("S-028", "microSD card 32 GB with Raspberry Pi OS (SanDisk)", 1, "19.95", "PiShop.us", "",
  "https://www.pishop.us/product-category/raspberry-pi/sd-cards/", "add-to-cart shown; speed class not shown", "O-001", "if-not-owned", "B-001; B-002",
  "any 16 GB or larger card already owned"),
 ("S-029", "Raspberry Pi USB-C power supply 5.1 V 3 A, North American plug (C-02, C-05)", 1, "16.00", "SparkFun", "TOL-15448",
  "https://www.sparkfun.com/products/15448", "in stock", "O-001", "if-not-owned", "B-001; B-002", "any official Pi 4 supply"),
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
 ("S-011", "Polyurethane tube 4 mm OD x 2.5 mm ID, 100 ft", 1, "13.95", "Zoro", "1PBR3 / G2111182",
  "https://www.zoro.com/zoro-select-tubing-25-idx4mm-od-100-ft-clear-blue-1pbr3/i/G2111182/", "stock not shown on page", "O-001", "yes", "B-002",
  "SMC TU0425G4-20 20 m $11.47 in stock https://www.motion.com/products/sku/04576996"),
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
 ("S-015", "Contact switch, Omron/Aratas D2F-01FL-D (hinge lever, gold contacts, solder lugs)", 2, "3.57", "Mouser", "653-D2F-01FLD",
  "https://www.mouser.com/ProductDetail/Omron-Electronics/D2F-01FL-D?qs=u4%252BeTlRBLCTNsINgPCvsPQ%3D%3D", "282 can ship immediately", "O-001", "yes", "B-002",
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
 # Lift axis (B-002 stage 2): priced where a page could be read; not in O-001 (ADR-0015, T-0064).
 ("S-021", "Anti-backlash nut, brass, T8x8 or T8x2 (chosen at order)", 1, "6.95", "ZYLtech", "HW-SC-ANTB-NUT-P",
  "https://zyltech.com/8mm-lead-screw-trapezoidal-acme-brass-anti-backlash-nut-t8x8-or-t8x2", "in stock", "later", "later", "B-002 stage 2",
  "OpenBuilds 1055-Set $9.99 https://us.openbuilds.com/anti-backlash-nut-block-for-8mm-metric-lead-screw"),
 ("S-022", "T8 leadscrew, 2 mm lead, 400 mm, with nut", 1, "19.99", "VXB", "",
  "https://vxb.com/products/400mm-long-lead-screw-and-a-nut", "stock not shown; 5-10 business days to process", "later", "later", "B-002 stage 2 fallback", "none read"),
 ("S-024", "V-slot gantry kit 20 mm: plate, 4 wheel kits, spacers, screws", 1, "31.99", "OpenBuilds", "1195-Set",
  "https://us.openbuilds.com/v-slot-gantry-kit-20mm", "page says Unavailable; confirm before ordering", "later", "later", "B-002 stage 2", "OpenBuilds universal kit 1197-Set $37.99"),
 ("S-025", "Flexible shaft coupler 5 mm to 8 mm", 1, "4.95", "Adafruit", "1176",
  "https://www.adafruit.com/product/1176", "in stock", "later", "later", "B-002 stage 2",
  "ServoCity clamping coupler $5.99 https://www.robotshop.com/products/servocity-flexible-clamping-shaft-coupler-5mm-8mm"),
]

def rows():
    for (i, part, qty, price, vendor, pn, url, stock, order, req, used, sub) in R:
        yield dict(id=i, part=part, qty=qty, unit_price_usd=price, line_total_usd=str(D(price) * qty), vendor=vendor,
                   vendor_part_no=pn, url=url, date_verified=DATE, stock_note=stock, order=order, required=req,
                   used_in=used, substitute=sub)

def render():
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLS, lineterminator="\n")
    w.writeheader()
    for r in rows():
        w.writerow(r)
    return buf.getvalue()

def summary():
    tot, ven = defaultdict(D), defaultdict(lambda: defaultdict(D))
    for r in rows():
        if r["order"] != "O-001":
            tot["later"] += D(r["line_total_usd"]); continue
        tot[r["required"]] += D(r["line_total_usd"])
        ven[r["vendor"]][r["required"]] += D(r["line_total_usd"])
    for k in ("yes", "if-not-owned", "optional", "later"):
        print(f"{k:14} {tot[k]:>8}")
    print(f"{'O-001 all':14} {tot['yes'] + tot['if-not-owned'] + tot['optional']:>8}")
    for v, d in sorted(ven.items()):
        print(f"  {v:18} yes {d['yes']:>7}  if-not-owned {d['if-not-owned']:>7}  optional {d['optional']:>7}")

if __name__ == "__main__":
    ids = [r[0] for r in R]
    assert len(ids) == len(set(ids)), "duplicate id"
    assert all(r[6].startswith("https://") and D(r[3]) > 0 for r in R)
    if "--check" in sys.argv:
        assert OUT.read_text() == render(), "release/bom/bom.csv is stale: run lanes/bom/build_bom.py"
    else:
        OUT.write_text(render())
    summary()
