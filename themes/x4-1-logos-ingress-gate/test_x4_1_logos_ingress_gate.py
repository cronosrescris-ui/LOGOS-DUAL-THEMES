#!/usr/bin/env python3
"""X4/1 - LOGOS INGRESS GATE (LIG-01) falsification suite.

Each check removes, short-circuits or replaces one mechanism and
proves the decision turns. Consensus alone never opens the gate.
Architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
"""
import x4_1_logos_ingress_gate as m


def run():
    results = []

    def check(name, ok):
        results.append((name, bool(ok)))

    # 1. Removing the collision check turns BLOCK into PASS.
    g = m.IngressGate()
    g.index.register("Invoice F-2026-0142")
    blocked = g.evaluate(m.good_card(), require_approval=False)
    g.index = m.CollisionIndex()          # mechanism removed
    g.quarantine = m.Quarantine()
    opened = g.evaluate(m.good_card(), require_approval=False)
    check("falsify_collision_removed_opens",
          blocked.gate == m.BLOCK and opened.gate == m.PASS)

    # 2. Removing hard policy turns the archive BLOCK into PASS.
    card = m.good_card(row_id="RESEARCH_ARCHIVE",
                       promo=True, maturity="M2")
    g = m.IngressGate()
    blocked = g.evaluate(card, require_approval=False)
    g.hard_policy = lambda c: None        # mechanism removed
    g.x2_guidance = lambda *a: None
    g.quarantine = m.Quarantine()
    opened = g.evaluate(card, require_approval=False)
    check("falsify_policy_removed_opens",
          blocked.gate == m.BLOCK and opened.gate == m.PASS)

    # 3. Consensus alone never opens the gate: unanimous PASS
    #    votes against a collision and against a hard rule.
    v = m.IngressGate().evaluate(
        m.good_card(collision="FAIL dup"),
        votes=(m.PASS,) * 9, require_approval=False)
    check("falsify_consensus_vs_collision", v.gate == m.BLOCK)
    v = m.IngressGate().evaluate(card, votes=(m.PASS,) * 9,
                                 require_approval=False)
    check("falsify_consensus_vs_policy", v.gate == m.BLOCK)

    # 4. Removing arbitration turns the quorum HOLD into PASS.
    g = m.IngressGate()
    held = g.evaluate(m.good_card(), votes=(m.PASS, m.BLOCK),
                      require_approval=False)
    g.arbitrate = staticmethod(lambda votes: None)
    opened = g.evaluate(m.good_card(), votes=(m.PASS, m.BLOCK),
                        require_approval=False)
    check("falsify_arbitration_removed_opens",
          held.gate == m.HOLD and opened.gate == m.PASS)

    # 5. Removing the X2 guidance gate lets an unagreed target in.
    g = m.IngressGate()
    blocked = g.evaluate(m.good_card(), target_agreed=False,
                         require_approval=False)
    g.x2_guidance = lambda *a: None
    g.quarantine = m.Quarantine()
    opened = g.evaluate(m.good_card(), target_agreed=False,
                        require_approval=False)
    check("falsify_x2_removed_opens",
          blocked.gate == m.BLOCK and opened.gate == m.PASS)

    # 6. The table row decides: same input, archive BLOCK
    #    against platform PASS; flattening the row erases it.
    same = dict(promo=True, maturity="M2")
    a = m.IngressGate().evaluate(m.good_card(
        row_id="RESEARCH_ARCHIVE", **same),
        require_approval=False)
    b = m.IngressGate().evaluate(m.good_card(
        row_id="PLATFORM_PUBLISHING", **same),
        require_approval=False)
    check("falsify_table_row_splits_decision",
          a.gate == m.BLOCK and b.gate == m.PASS)
    flat = dict(m.TABLE)
    flat["RESEARCH_ARCHIVE"] = flat["PLATFORM_PUBLISHING"]
    saved = m.TABLE
    m.TABLE = flat
    try:
        c = m.IngressGate().evaluate(m.good_card(
            row_id="RESEARCH_ARCHIVE", **same),
            require_approval=False)
    finally:
        m.TABLE = saved
    check("falsify_table_row_flattened_erases_split",
          c.gate == m.PASS)

    # 7. Mass balance: exact row blocks.
    v = m.IngressGate().evaluate(m.good_card(
        row_id="PLANT_RECYCLING", mass_in=100,
        mass_out=90, maturity="M2"), require_approval=False)
    check("falsify_mass_balance_bites", v.gate == m.BLOCK)

    # 8. Verdict alone executes nothing; removing the signature
    #    check is the only way it would.
    g = m.IngressGate()
    card2 = m.good_card()
    v = g.evaluate(card2, require_approval=False)
    r = g.execute(card2, v, "", "cristian", "n1", 100, 10)
    check("falsify_verdict_alone_inert", not r["executed"])
    sig = g.sign_authority(v, "cristian", "n1", 100)
    r = g.execute(m.good_card(payload=b"changed"), v, sig,
                  "cristian", "n1", 100, 10)
    check("falsify_digest_binding_bites",
          r["code"] == m.EPERM_DIGEST_MISMATCH)
    r = g.execute(card2, v, sig, "cristian", "n1", 100, 10)
    check("falsify_signed_path_executes", r["executed"])
    r = g.execute(card2, v, sig, "cristian", "n1", 100, 10)
    check("falsify_nonce_single_use",
          r["code"] == m.EPERM_QUARANTINE_REPLAY)

    # 9. Quarantine replay: removing the bin lets it back in.
    g = m.IngressGate()
    g.evaluate(m.good_card(collision="FAIL dup"))
    blocked = g.evaluate(m.good_card(), require_approval=False)
    g.quarantine = m.Quarantine()         # mechanism removed
    opened = g.evaluate(m.good_card(), require_approval=False)
    check("falsify_quarantine_removed_opens",
          blocked.code == m.EPERM_QUARANTINE_REPLAY
          and opened.gate == m.PASS)

    # 10. Journal rewrite is detected; an intact chain verifies.
    g = m.IngressGate()
    g.evaluate(m.good_card())
    intact = g.journal.verify()
    g.journal.entries[0]["event"] = {"kind": "rewritten"}
    check("falsify_journal_rewrite_detected",
          intact and not g.journal.verify())

    # 11. Proposal zone: free even while every mutation is held.
    g = m.IngressGate()
    g.evaluate(m.good_card(collision="FAIL dup"))
    p = g.propose("argue, draft, propose - freely", "small")
    check("falsify_proposal_never_muzzled",
          p["status"] == "PROPOSAL_ACCEPTED")

    # 12. Shadow mode seals nothing; live mode seals the block.
    g = m.IngressGate()
    g.evaluate(m.good_card(collision="FAIL dup"), shadow=True)
    shadow_clean = len(g.quarantine) == 0
    g.evaluate(m.good_card(collision="FAIL dup"))
    check("falsify_shadow_vs_live",
          shadow_clean and len(g.quarantine) == 1)

    # 13. Amount delegation: above the limit holds even with
    #     unanimous consensus.
    v = m.IngressGate().evaluate(
        m.good_card(amount_minor=999999), votes=(m.PASS,) * 5,
        require_approval=False)
    check("falsify_amount_holds_despite_consensus",
          v.gate == m.HOLD)

    # 14. A row the engine has never seen works from the table
    #     alone; removing the row refuses by name.
    import copy, json, os
    here = os.path.dirname(os.path.abspath(m.__file__))
    data = json.load(open(os.path.join(
        here, "implementation_table.json"), encoding="utf-8"))
    row = copy.deepcopy(data["rows"][1])
    row["row_id"] = "DOMAIN_NOT_IN_ENGINE"
    data["rows"].append(row)
    tmp = os.path.join(here, ".tmp_table2.json")
    json.dump(data, open(tmp, "w", encoding="utf-8"))
    saved = m.TABLE
    try:
        m.TABLE = m.load_table(tmp)
        v = m.IngressGate().evaluate(m.good_card(
            row_id="DOMAIN_NOT_IN_ENGINE", promo=True,
            maturity="M2"), require_approval=False)
        works = v.gate == m.BLOCK
        m.TABLE = saved
        v2 = m.IngressGate().evaluate(m.good_card(
            row_id="DOMAIN_NOT_IN_ENGINE", promo=True,
            maturity="M2"), require_approval=False)
    finally:
        m.TABLE = saved
        os.remove(tmp)
    check("falsify_new_row_from_table_alone",
          works and v2.code == m.EPERM_NO_SPEC)

    # 15. A secret value in the table is refused by name; the
    #     reference alone loads and works.
    import copy as _c
    here = os.path.dirname(os.path.abspath(m.__file__))
    data = json.load(open(os.path.join(
        here, "implementation_table.json"), encoding="utf-8"))
    bad = _c.deepcopy(data)
    bad["rows"][0]["key_references"][0]["secret_value"] = "sk-live"
    tmp = os.path.join(here, ".tmp_bad2.json")
    json.dump(bad, open(tmp, "w", encoding="utf-8"))
    try:
        m.load_table(tmp)
        refused = ""
    except ValueError as exc:
        refused = str(exc)
    finally:
        os.remove(tmp)
    v = m.IngressGate().evaluate(
        m.good_card(key_refs_present=()), require_approval=False)
    check("falsify_secret_value_refused_reference_held",
          refused.startswith(m.EPERM_SECRET_VALUE)
          and v.gate == m.HOLD)

    return results


if __name__ == "__main__":
    results = run()
    for name, ok in results:
        print(("PASS " if ok else "FAIL ") + name)
    passed = sum(1 for _n, ok in results if ok)
    print("SUMMARY executed=%d passed=%d failed=%d"
          % (len(results), passed, len(results) - passed))
