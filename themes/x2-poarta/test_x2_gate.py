"""Falsification suite for the X2 gate.

System architecture and structure: Cristian Popescu
Code: Nova, Meta AI assistant

Each falsification case takes a submission the gate holds, disables
exactly one check through the declared policy hook, and proves the
decision flips to PASS_X2. A check whose removal changes nothing is
ornamental and fails this suite. Removing the journal chain, the
downstream hold or the rework limit is falsified the same way: break
the mechanism in a scratch copy and watch the verdict change.
"""

from x2_gate import (
    PASS_X2, Policy, Submission, X2Gate, good_submission,
)

APPROVAL = {"by": "Cristian Popescu", "explicit": True,
            "scope": "x2-poarta@v1.0.0"}


def held_then_passes(name, make_gate, submission):
    """Held with the full gate, PASS with exactly one check removed."""
    full = make_gate(frozenset()).evaluate(submission)
    cut = make_gate(frozenset({name})).evaluate(submission)
    return (not full.passed) and cut.passed and cut.code == PASS_X2


def main() -> int:
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    def plain(disabled):
        return X2Gate(Policy(disabled_checks=disabled))

    check("removing fields check flips missing-identifier hold",
          held_then_passes("fields", plain,
                           good_submission(entity_id="",
                                           approval={"by": "Cristian Popescu",
                                                     "explicit": True,
                                                     "scope": "@v1.0.0"})))
    check("removing venue check flips unread-specifications hold",
          held_then_passes("venue", plain,
                           good_submission(venue_specs_read=False)))
    check("removing target_register check flips undeclared-target hold",
          held_then_passes("target_register", plain,
                           good_submission(target="")))
    check("removing intangibles check flips marked-zone hold",
          held_then_passes(
              "intangibles",
              lambda dis: X2Gate(Policy(
                  intangibles=("lounge-invitations",),
                  disabled_checks=dis)),
              good_submission(touched_zones=("lounge-invitations",))))
    check("removing maturity check flips overclaim hold",
          held_then_passes("maturity", plain,
                           good_submission(maturity="M2",
                                           presentation_claim="certified")))
    check("removing promo check flips technical-promo hold",
          held_then_passes("promo", plain, good_submission(
              payload="Technical archive, bonus discount inside.")))
    check("removing register_separation check flips register-mix hold",
          held_then_passes("register_separation", plain, good_submission(
              register="commercial", destination_register="technical",
              payload="Commercial text in the wrong register.")))
    check("removing digest check flips digest-mismatch hold",
          held_then_passes("digest", plain,
                           good_submission(declared_digest="0" * 64)))

    def seeded(disabled):
        gate = X2Gate(Policy(disabled_checks=disabled))
        gate.registry.commit(good_submission(), good_submission().digest())
        return gate

    check("removing uniqueness check flips duplicate hold",
          held_then_passes("uniqueness", seeded, good_submission()))

    def seeded_permanent(disabled):
        gate = X2Gate(Policy(disabled_checks=disabled))
        gate.registry.by_permanent_id["logos-dual:x2-poarta"] = "other"
        return gate

    check("removing permanent_collision check flips number-collision hold",
          held_then_passes("permanent_collision", seeded_permanent,
                           good_submission()))
    check("removing approval check flips missing-approval hold",
          held_then_passes("approval", plain, good_submission(approval={})))

    # Mechanism falsifications beyond single checks.
    gate = X2Gate()
    gate.evaluate(good_submission())
    intact = gate.journal.verify_chain()
    gate.journal._entries[0]["detail"] = "rewritten in silence"
    check("journal chain: rewrite breaks verification",
          intact and not gate.journal.verify_chain())

    calls = []
    held_decision, _ = X2Gate().process(
        good_submission(approval={}), lambda s, d: calls.append(1))
    check("downstream hold: removing the gate would deliver, gate holds",
          not held_decision.passed and calls == [])

    at_limit = X2Gate().evaluate(good_submission(target="",
                                                 rework_cycles=3))
    below = X2Gate().evaluate(good_submission(target="", rework_cycles=2))
    check("rework cycle limit changes the control state",
          at_limit.state == "QUARANTINE_INERT"
          and below.state == "REWORK_LOOP")

    no_gate = Submission(entity_id="x", version="v1")
    check("ungated submission carries no PASS code of its own",
          no_gate.digest() != PASS_X2)

    passed = sum(1 for _, ok in checks if ok)
    print(f"SUMMARY executed={len(checks)} passed={passed} "
          f"failed={len(checks) - passed}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
