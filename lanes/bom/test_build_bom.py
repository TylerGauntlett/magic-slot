"""Tests for the parts-list change report (T-0119). Run: python3 -m unittest lanes/bom/test_build_bom.py"""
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
        self.assertEqual(t["O-001"]["all"], sum(b.D(r["line_total_usd"]) for r in rs
                                                if r["order"] == "O-001" and r["id"] not in owned))
        self.assertEqual(t["O-001"]["owned"], 0)

    def test_report_reads_git_without_network(self):
        # HEAD against HEAD: read twice with `git show`, nothing differs.
        with contextlib.redirect_stdout(io.StringIO()) as f:
            self.assertEqual(b.report("HEAD", "HEAD"), [])
        self.assertIn("no change", f.getvalue())


if __name__ == "__main__":
    unittest.main()
