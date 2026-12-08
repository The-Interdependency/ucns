"""Spec check for src/ucns/attachment_codec.py.

Declared function: CANON.md scalar disc stack paragraph (erin.eps.hovel,
1edfa59): "The same retained operands determine both on construction and
replay", and no Unicode normalization is permitted; plus the module's
contract attachment_complete_replay: replay reconstructs every carrier and
closed interior and rejects tampering, missing data, cycles/forward refs,
extra records and noncanonical exact values. The code is GPT generated
(docstring), so only the CANON sentence and contract are taken as spec.
Records store no geometry, so replay must rebuild rays and resultants from
the operands; the check compares the rebuilt geometry exactly.
"""
import copy
import json
from fractions import Fraction as F

MODULE = "attachment_codec"
SPEC = "CANON.md scalar disc stack (1edfa59, erin.eps.hovel) + attachment_complete_replay contract"
P17 = [chr(0x20 + j * 0x10000) for j in range(17)]


def _bad(m, record, why):
    try:
        m.replay_graph(record)
    except (ValueError, TypeError, KeyError):
        return
    raise AssertionError(why)


def check(m):
    from ucns import attachment_stack as a
    from ucns.ordinal_affixiation import Carrier, Participant
    zero = a.stack("p17", tuple(a.Scalar(g) for g in P17), relation="r", source="s")
    word = a.stack("e\u0308a\u2126", tuple(a.Scalar(g) for g in "e\u0308a\u2126"), relation="w", source="s", radius=3)
    carrier = Carrier(tuple(" BA"), "example-v1")
    prim = a.stack("AB", tuple(Participant.atom(carrier, x) for x in "AB"), relation="o", source="s")
    root = a.stack("root", (a.Closed(zero, "root-endpoint-v1"), a.Closed(word, "exit-heading-v1"),
                            a.Closed(zero, "root-endpoint-v1"), a.Scalar("\u00eb")),
                   relation="r", source="s", radius=F(5, 2))
    joined = a.join("j", prim, word, relation="r", source="s")
    for obj in (root, joined):
        rec = json.loads(json.dumps(m.export_graph(obj)))
        back = m.replay_graph(rec)
        assert back.receipt == obj.receipt and back.recover() == obj.recover()
        assert back.rays == obj.rays and back.endpoint == obj.endpoint
    rec = json.loads(json.dumps(m.export_graph(root)))
    back = m.replay_graph(rec)
    assert back.additive_resultant == root.additive_resultant
    expect = (a.stack("x", tuple(a.Scalar(g) for g in "e\u0308a\u2126"), relation="r", source="s").additive_resultant.scaled(3)
              + a.Point(((a.Direction(F(0xEB - 0x20, 0x110000)), F(1)),))).scaled(F(5, 2))
    assert back.additive_resultant == expect                 # zero children add exactly nothing
    assert back.recover() == tuple(P17) + tuple("e\u0308a\u2126") + tuple(P17) + ("\u00eb",)
    # the zero child replays as zero, twice, with both occurrences retained
    kids = [p.interior for p in back.participants if isinstance(p, a.Closed)]
    assert kids[0].additive_resultant.is_zero() and kids[0] is kids[2]
    # tampering: geometry-changing edits without receipts are refused
    t = copy.deepcopy(rec); t["nodes"][-1]["construction"]["radius"] = [3, 1]
    _bad(m, t, "changed radius accepted")
    t = copy.deepcopy(rec); t["nodes"][0]["construction"]["participants"][0]["identity"] = "!"
    _bad(m, t, "changed scalar accepted")
    t = copy.deepcopy(rec); t["nodes"] = t["nodes"][::-1]
    _bad(m, t, "forward interior reference accepted")
    t = copy.deepcopy(rec); t["nodes"].append(copy.deepcopy(t["nodes"][0]))
    _bad(m, t, "extra/duplicate node accepted")
    t = copy.deepcopy(rec); t["nodes"][-1]["construction"]["radius"] = [10, 4]
    _bad(m, t, "noncanonical rational accepted")
    t = copy.deepcopy(rec); t["nodes"][-1]["construction"]["radius"] = [2.5, 1]
    _bad(m, t, "float rational accepted")
    lone = m.export_graph(a.stack("zz", (a.Scalar("z"),), relation="r", source="s"))
    t = copy.deepcopy(rec); t["nodes"].append(lone["nodes"][0])
    _bad(m, t, "unreachable extra node accepted")
    t = copy.deepcopy(rec); t["receipt"] = lone["receipt"]
    _bad(m, t, "substituted graph receipt accepted")
    t = copy.deepcopy(rec); t["root"] = "0" * 64
    _bad(m, t, "missing root accepted")
    # views replay with exact origin and rows
    view = json.loads(json.dumps(m.export_view(word, origin=a.Point(((a.Direction(F(1, 4)), F(2)),)))))
    r2, space, origin = m.replay_view(view)
    assert r2.receipt == word.receipt and origin == a.Point(((a.Direction(F(1, 4)), F(2)),))
    v = copy.deepcopy(view); v["origin"][0]["coefficient"] = [3, 1]
    try:
        m.replay_view(v)
    except ValueError:
        pass
    else:
        raise AssertionError("tampered view origin accepted")


def _skip_final_digest(mod):
    orig = mod._digest
    mod._digest = lambda value: "same" if isinstance(value, dict) and "nodes" in value else orig(value)


def _ignore_radius(mod):
    real = mod.stack
    mod.stack = lambda identity, parts, *, relation, source, radius=F(1): real(identity, parts, relation=relation, source=source)


def _nfc_identities(mod):
    import unicodedata
    real = mod.Scalar
    mod.Scalar = lambda ch: real(unicodedata.normalize("NFC", ch))


def _sorted_carrier(mod):
    real = mod.Carrier
    mod.Carrier = lambda identities, source: real(tuple(sorted(identities)), source)


def _repeated_child_deduped(mod):
    real = mod.stack

    def stack(identity, parts, *, relation, source, radius=F(1)):
        seen, kept = set(), []
        for part in parts:
            key = getattr(getattr(part, "interior", None), "receipt", None)
            if key is None or key not in seen:
                kept.append(part)
            if key is not None:
                seen.add(key)
        return real(identity, tuple(kept), relation=relation, source=source, radius=radius)
    mod.stack = stack


SUBSTITUTIONS = {
    "replay skips the rebuilt-graph comparison": _skip_final_digest,
    "replay ignores declared frame radius": _ignore_radius,
    "Unicode normalization of scalars": _nfc_identities,
    "carrier identities re-sorted on replay": _sorted_carrier,
    "repeated closed child deduplicated on replay": _repeated_child_deduped,
}
