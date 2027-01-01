"""Tests for the parts-list change report (T-0119) and the one order page (T-0120).
Run: python3 -m unittest lanes/bom/test_build_bom.py"""
import contextlib, io, pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_bom as b  # noqa: E402


def row(i, part="part", qty=1, price="1.00", vendor="Seller", order="O-001", required="yes"):
    return dict(id=i, part=part, qty=str(qty), unit_price_usd=price, line_total_usd=str(b.D(price) * qty),
                vendor=vendor, order=order, required=required)


OLD = [row("S-001", "Pi 4", 1, "67.50", "PiShop.us", required="if-not-owned"),
       row("S-010", "Pressure sensor", 1, "29.95", "Adafruit"),
       row("S-011", "Tube A 100 ft", 1, "13.95", "Zoro"),
       row("S-020", "Lead screw", 1, "7.99", "RobotShop", order="O-002")]


class Changes(unittest.TestCase):
    def test_no_change(self):
        self.assertEqual(b.changes(OLD, [dict(r) for r in OLD]), [])

    def test_no_change_when_only_formatting_differs(self):
        new = [dict(r) for r in OLD]
        new[1]["unit_price_usd"] = "29.950"
        self.assertEqual(b.changes(OLD, new), [])

    def test_added_dropped_swapped_and_owned(self):
        new = [row("S-001", "Pi 4", 1, "67.50", "PiShop.us", required="owned"),          # marked owned
               row("S-010", "Pressure sensor", 1, "29.95", "Adafruit"),                    # unchanged
               row("S-011", "Tube B 20 m", 1, "11.47", "Motion"),                          # swapped
               row("S-041", "Magnets, pack of 50", 1, "10.99", "K&J", order="O-002")]      # added; S-020 dropped
        out = b.changes(OLD, new)
        text = "\n".join(out)
        self.assertTrue(any(l.startswith("added    S-041") and "$10.99" in l for l in out), text)
        self.assertTrue(any(l.startswith("dropped  S-020") and "Lead screw" in l for l in out), text)
        swap = next(l for l in out if l.startswith("changed  S-011"))
        for want in ("'Tube A 100 ft' -> 'Tube B 20 m'", "seller: Zoro -> Motion", "price: 13.95 -> 11.47"):
            self.assertIn(want, swap)
        self.assertIn("required: if-not-owned -> owned", next(l for l in out if l.startswith("changed  S-001")))
        self.assertFalse(any(" S-010 " in l for l in out), "an unchanged line was reported")
        tot = {" ".join(l.split()[:-3]): l.split()[-3:] for l in out if l.startswith(("O-0", "overall"))}
        # O-001 needed: 29.95 + 13.95 -> 29.95 + 11.47; the owned Pi leaves "if not owned"; O-002: 7.99 -> 10.99
        self.assertEqual(tot["O-001 needed"], ["43.90", "41.42", "-2.48"])
        self.assertEqual(tot["O-001 if not owned"], ["67.50", "0.00", "-67.50"])
        self.assertEqual(tot["O-002 needed"], ["7.99", "10.99", "+3.00"])
        self.assertEqual(tot["overall all counted"], ["119.39", "52.41", "-66.98"])

    def test_quantity_change(self):
        new = [dict(r) for r in OLD]
        new[1] = row("S-010", "Pressure sensor", 3, "29.95", "Adafruit")
        self.assertIn("changed  S-010  quantity: 1 -> 3", b.changes(OLD, new))


class Register(unittest.TestCase):
    def test_owned_lines_are_in_no_total(self):
        rs = list(b.rows())
        owned = {r["id"] for r in rs if r["required"] == "owned"}
        self.assertEqual(owned, {"S-001", "S-028", "S-029"})
        t = b.totals(rs)
        self.assertEqual(t["O-003"]["all"], sum(b.D(r["line_total_usd"]) for r in rs
                                                if r["order"] == "O-003" and r["id"] not in owned))
        self.assertEqual(t["O-003"]["owned"], 0)
        self.assertEqual({r["order"] for r in rs}, {"O-003", "none"}, "one order, plus owned rows in none")

    def test_report_reads_git_without_network(self):
        # HEAD against HEAD: read twice with `git show`, nothing differs.
        with contextlib.redirect_stdout(io.StringIO()) as f:
            self.assertEqual(b.report("HEAD", "HEAD"), [])
        self.assertIn("no change", f.getvalue())


class OrderPage(unittest.TestCase):
    """T-0120: the one order is generated from the register and says what ADR-0023 requires."""

    @classmethod
    def setUpClass(cls):
        cls.page = b.order_page()
        cls.rows = list(b.rows())

    def test_status_line_and_no_approval_request(self):
        self.assertIn("**Status: PARTS LIST — not ordered; Tyler orders once, at the order point.**", self.page)
        before_quotes = self.page.split("## Tyler's words on ordering")[0].lower()
        for word in ("awaiting approval", "approve", "approval"):
            self.assertNotIn(word, before_quotes)
        self.assertNotIn("ordered:", before_quotes)

    def test_every_bought_row_once_and_owned_rows_not_in_the_carts(self):
        carts = self.page.split("## By seller")[1].split("## Re-read")[0]
        for r in self.rows:
            n = carts.count(f"| {r['id']} |")
            self.assertEqual(n, 0 if r["required"] == "owned" else 1, r["id"])

    def test_total_is_the_sum_of_bought_lines(self):
        want = sum(b.D(r["line_total_usd"]) for r in self.rows if r["required"] != "owned")
        self.assertIn(f"**{b._money(want)}**", self.page)

    def test_bench_subset(self):
        sub = [r for r in self.rows if r["required"] != "owned" and b.in_bench_subset(r)]
        self.assertIn(f"**{len(sub)} lines, {b._money(sum(b.D(r['line_total_usd']) for r in sub))},", self.page)
        self.assertTrue({"S-005", "S-007", "S-002", "S-020"} <= {r["id"] for r in sub})
        self.assertNotIn("S-045", {r["id"] for r in sub}, "a machine-only part is not in the bench subset")

    def test_a_bought_row_needs_a_spares_line(self):
        saved = b.SPARES.pop("S-007")
        try:
            with self.assertRaises(AssertionError):
                b.order_checks()
        finally:
            b.SPARES["S-007"] = saved

    def test_stale_lines_are_listed(self):
        old = [dict(r) for r in b.rows()]
        rs = old
        rs[3]["date_verified"] = "2026-10-01"           # older than 30 days before the newest read
        real = b.rows
        b.rows = lambda: iter(rs)
        try:
            page = b.order_page()
        finally:
            b.rows = real
        self.assertIn(f"{rs[3]['id']} (2026-10-01)", page.split("## Re-read before ordering")[1].split("##")[0])
        self.assertIn("passes 30 days on 2026-10-31", page)
        self.assertNotIn("goes stale on", page, "T-0204: the old sentence promised a list it did not keep")

    def test_unknown_required_or_use_is_warned(self):
        rs = [dict(r) for r in b.rows()]
        self.assertEqual(b.uncounted(rs), [], "the register itself has no uncounted value")
        before = b.totals(rs)["overall"]["all"]
        i = next(n for n, r in enumerate(rs) if r["required"] == "yes")
        rs[i]["required"], rs[i + 1]["use"] = "maybe", "spare"
        w = b.uncounted(rs)
        self.assertEqual(len(w), 2)
        self.assertIn(rs[i]["id"], w[0]); self.assertIn("'maybe'", w[0])
        self.assertIn(rs[i + 1]["id"], w[1]); self.assertIn("'spare'", w[1])
        self.assertLess(b.totals(rs)["overall"]["all"], before, "the warned row really is in no total")

    def test_not_bought_lines_are_on_the_page(self):
        page = b.order_page()
        self.assertIn("## Decided not to buy", page)
        self.assertIn("Second microSD card", page.split("## Decided not to buy")[1].split("##")[0])

    def test_guide_tools_are_read(self):
        tools = [t for t, _ in b.guide_tools()]
        self.assertTrue(any("soldering iron" in t.lower() for t in tools), tools)

    def test_unit_price_printed_as_read(self):
        """T-0205: a sub-cent price is shown as the seller printed it, not rounded to the cent."""
        self.assertEqual(b._unit("0.463"), "$0.463")
        self.assertEqual(b._unit("0.1746"), "$0.1746")
        self.assertEqual(b._unit("2.50"), "$2.50")
        self.assertEqual(b._unit("1234.5"), "$1,234.50")
        self.assertIn("| 40 | $0.463 | $18.52 |", self.page)

    def test_use_change_is_reported(self):
        """T-0205: a row moving in or out of the machine is a change, though no order total moves."""
        old = [dict(row("S-035", "Wire", 1, "25.95", "SparkFun"), use="machine")]
        new = [dict(row("S-035", "Wire", 1, "25.95", "SparkFun"), use="bench only")]
        self.assertIn("changed  S-035  use: machine -> bench only", b.changes(old, new))

    def test_addon_kit(self):
        """T-0205: one more column costs the share of the bought rows plus the printed mass; alone it buys whole packs."""
        lines, share, alone, grams = b.addon_kit()
        self.assertEqual(len(lines), len(b.ADDON_BOUGHT) + 1)
        self.assertGreater(grams, 0)
        self.assertGreater(alone, share)
        by_id = {r["id"]: r for r in b.rows()}
        import math
        whole = sum(b.ALONE_UNIT.get(i, b.D(by_id[i]["unit_price_usd"])) * math.ceil(q / of)
                    for i, q, of, _u, _used, _w in b.ADDON_BOUGHT) + b.PLA_PER_KG * math.ceil(grams / 1000)
        self.assertEqual(alone, whole, "whole packs, at the single-unit price where the row's is a quantity break (T-0232)")

    def test_addon_magnets_take_a_second_pack(self):
        """T-0266: 46 magnets at three columns plus 10 for a fourth is over a pack of 50, so the column's share is a
        whole pack, not 10/50 of one; the count is derived, and S-041's spares text says the same."""
        self.assertEqual(b.MAG_USED, 46)
        self.assertEqual(b.MAG_PER_COLUMN, 10)
        line = next(l for l in b.addon_kit()[0] if l.startswith("S-041"))
        self.assertIn("1 more pack of 50 at $10.99 = $10.99", line)
        self.assertIn("56 at four", line)
        self.assertIn("46 used", b.SPARES["S-041"])
        self.assertIn("for 56", b.SPARES["S-041"])

    def test_addon_reed_line_reads_as_quantity_and_price(self):
        """T-0266: the reed line says how many at what unit price, not '$19.26 of $9.629'."""
        line = next(l for l in b.addon_kit()[0] if l.startswith("S-042"))
        self.assertIn("2 at $9.629 each = $19.26", line)
        self.assertNotIn("of $9.629", line)


class BenchSubset(unittest.TestCase):
    """T-0266: every bought id B-001 or B-002 cites is in the bench subset, owned, or named as not bought for the bench."""

    def test_register_is_clean(self):
        self.assertEqual(b.bench_gaps(), [])

    def test_a_cited_bought_id_outside_the_subset_fails(self):
        saved = dict(b.BENCH_MENTIONED)
        try:
            b.BENCH_MENTIONED.pop("S-080")
            self.assertTrue(any(g.startswith("S-080:") for g in b.bench_gaps()))
        finally:
            b.BENCH_MENTIONED.clear()
            b.BENCH_MENTIONED.update(saved)

    def test_a_bench_page_naming_a_machine_only_row_fails(self):
        saved = b.bench_cited
        try:
            b.bench_cited = lambda: {"B-002": {"S-052"}}      # the reach pulley: no bench uses it
            self.assertTrue(any(g.startswith("S-052:") for g in b.bench_gaps()))
        finally:
            b.bench_cited = saved

    def test_owned_rows_pass(self):
        saved = b.bench_cited
        try:
            b.bench_cited = lambda: {"B-001": {"S-001", "S-028"}}
            gaps = [g for g in b.bench_gaps() if not g.endswith("no bench page cites it")]
            self.assertEqual(gaps, [])
        finally:
            b.bench_cited = saved

    def test_the_named_lines_are_on_the_order_page(self):
        page = b.order_page()
        for i in b.BENCH_MENTIONED:
            self.assertIn(f"- **{i}**: ", page)
        for i in ("S-055", "S-058", "S-059", "S-075", "S-041", "S-042", "S-051", "F-010"):
            self.assertIn(i, b.order_page().split("## How to read a line")[0])


class Filament(unittest.TestCase):
    """T-0469 (T-0320 before it): the filament rows' quantities stay true of cad's manifest."""

    def test_each_row_buys_the_spools_its_prints_take(self):
        have = {r["id"]: r["qty"] for r in b.rows()}
        for i, kg in b.filament_kg().items():
            self.assertEqual(have[i], b.spools(kg), f"{i}: {kg:.2f} kg printed, change its quantity")
        self.assertEqual(b.spool_gaps(), [])

    def test_a_spool_too_few_fails_by_name(self):
        kg = b.filament_kg()
        have = {r["id"]: r["qty"] for r in b.rows()}
        for i in kg:
            gaps = b.spool_gaps(dict(kg, **{i: have[i] * 1.0}))        # a full spool each and nothing for waste
            self.assertEqual([g[:5] for g in gaps], [i])
        row = next(k for k, r in enumerate(b.R) if r[0] == "S-086")
        saved = b.R[row]
        try:
            b.R[row] = saved[:2] + (5,) + saved[3:]                    # what the list held before T-0506
            with self.assertRaisesRegex(AssertionError, "filament: S-086: 5 on the parts list, 6 needed"):
                b.validate()
        finally:
            b.R[row] = saved

    def test_the_print_plans_table_asks_for_no_more_than_the_list_has(self):
        """The page as committed: the table a reader compares with his spools."""
        import re
        plan = (b.ROOT / "release" / "print" / "print-plan.md").read_text()
        table = re.findall(r"^\| (S-\d{3}), .*: (\d+) of 1 kg \| (\d+) \|$", plan, re.M)
        have = {r["id"]: r["qty"] for r in b.rows()}
        self.assertEqual({i for i, _, _ in table}, set(b.DENSITY))
        for i, asks, says in table:
            self.assertLessEqual(int(asks), have[i], f"{i}: the print plan asks for more spools than the register has")
            self.assertEqual(int(says), have[i], f"{i}: the plan is stale, run cad/print_set.py --write")

    def test_the_stands_box_is_black_and_its_rests_are_grey(self):
        self.assertEqual([b.filament(p) for p in ("photo_station", "photo_station_frame", "photo_station_frame_wide")],
                         ["S-086", "S-081", "S-081"])

    def test_one_more_column_counts_the_same_grams(self):
        man, pieces = b._print_data()
        g = sum(b.piece_grams(p, man, pieces)[0] * n for p, n, _ in b.ADDON_PRINTED if b.filament(p) == "S-086")
        lines, _, _, grams = b.addon_kit()
        self.assertEqual(int(grams), round(g))
        self.assertIn(f"about {grams} g printed", next(x for x in lines if x.startswith("PLA")))

    def test_one_petg_spool_holds_its_pieces_even_solid(self):
        import json
        vol = json.loads(b.MANIFEST.read_text())
        petg = [p for p, why in b.PRINTED_LEFT_OUT.items() if why == "PETG: S-087"]
        row = next(r for r in b.rows() if r["id"] == "S-087")
        for p in petg:
            self.assertIn(p, row["part"])
        cm3 = sum(vol[p]["volume_mm3"] for p in petg) / 1000
        self.assertIn(f"{cm3:.0f} cm3", row["part"])
        self.assertLess(cm3 * 1.27, 1000)

    def test_nothing_decided_is_left_unpriced(self):
        self.assertEqual(b.UNPRICED, [])
        self.assertIn("Every decided line has a read price", b.order_page())

    def test_f002_is_not_used_again(self):
        self.assertNotIn("F-002", {r["id"] for r in b.rows()}, "dropped by T-0469")


class PrintedPieces(unittest.TestCase):
    """T-0337: every printed piece of cad's manifest is counted in the build's filament or named as left out."""

    def test_register_is_clean(self):
        self.assertEqual(b.printed_gaps(), [])

    def test_a_new_piece_fails_until_it_is_listed(self):
        import json
        drawn = set(json.loads(b.MANIFEST.read_text()))
        gaps = b.printed_gaps(drawn | {"bin_new_piece"})
        self.assertEqual(len(gaps), 1)
        self.assertTrue(gaps[0].startswith("bin_new_piece: in cad's manifest, in no printed list"), gaps)

    def test_dropping_the_reed_holder_from_the_lists_fails(self):
        starter, addon = dict(b.STARTER_PRINTED), list(b.ADDON_PRINTED)
        try:
            del b.STARTER_PRINTED["bin_reed_holder"]
            b.ADDON_PRINTED[:] = [x for x in addon if x[0] != "bin_reed_holder"]
            self.assertTrue(any(g.startswith("bin_reed_holder:") for g in b.printed_gaps()))
            with self.assertRaises(AssertionError):
                b.validate()
        finally:
            b.STARTER_PRINTED.clear()
            b.STARTER_PRINTED.update(starter)
            b.ADDON_PRINTED[:] = addon

    def test_a_listed_piece_cad_no_longer_draws_fails(self):
        import json
        drawn = set(json.loads(b.MANIFEST.read_text())) - {"bin_strut"}
        self.assertEqual(b.printed_gaps(drawn), ["bin_strut: listed here, not in cad's manifest"])


class CarriageFasteners(unittest.TestCase):
    """T-0337: ADR-0016 C7 items 8 and 9."""

    def test_rows_and_tools(self):
        ids = {r["id"] for r in b.rows()}
        self.assertTrue({"F-024", "F-025", "F-026", "F-027", "S-082"} <= ids)
        self.assertNotIn("F-013", ids, "the M3 x 12 left with the bridge's old tongue; its ID is not used again")
        tools = b.order_page().split("## You need to own")[1].split("**For the bench tests**")[0]
        # since T-0292 both come from the guide's own table, so each is listed once
        self.assertEqual(tools.count("- A drill, a 2.5 mm bit for metal"), 1)
        self.assertRegex(tools, r"- A metric hex key set that includes [^:]*\b3 and 4 mm:")
        self.assertNotIn("Also needed, not in the guide's table yet", tools)
        self.assertNotIn("3.2 mm drill bit", tools)


class ThreadLocker(unittest.TestCase):
    """T-0350: every guide step that asks for thread locker names the row, and the row counts the same screws."""

    def test_the_guide_and_the_row_count_the_same_screws(self):
        import re
        parts = [l for l in b.GUIDE.read_text().splitlines() if l.startswith("- **Parts:**") and "thread locker" in l]
        self.assertTrue(parts)
        got = {}
        for l in parts:
            self.assertIn("thread locker (S-088)", l)
            n, screw = re.search(r"(\d+) × [^,(]*screw[^,(]*\((F-\d+)\)", l).groups()
            got[screw] = got.get(screw, 0) + int(n)
        used = next(r for r in b.rows() if r["id"] == "S-088")["used_in"]
        self.assertEqual({f: int(n) for n, f in re.findall(r"(\d+) x (F-\d+)", used)}, got)

    def test_the_lift_screw_is_cut_as_adr_0016_c8_says(self):
        part = next(r for r in b.rows() if r["id"] == "S-020")["part"]
        self.assertIn("cut to 175 mm", part)


if __name__ == "__main__":
    unittest.main()
