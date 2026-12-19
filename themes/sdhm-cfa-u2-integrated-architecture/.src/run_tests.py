import sys
sys.path.insert(0, "/home/hatch/workspace/your_files/"
                "sdhm-cfa-u2-integrated-architecture/.src")
from sdhm_cfa_u2 import *
n=0
def ok(cond,label):
    global n; n+=1; assert cond, label; print("PASS",label)
def raises(fn,label):
    global n; n+=1
    try: fn()
    except Exception: print("PASS",label); return
    raise AssertionError(label)
ok(parse_address("1.1/1")==((1,1,1),True),"address locked")
ok(parse_address("1.1/2.3")==((1,1,2,3),False),"address unlocked")
for bad in ["", "0.1", "1..1", "1/1/1", "a.b", "1.-1"]:
    raises(lambda b=bad: parse_address(b), f"reject {bad!r}")
s=SDHM(roulette_capacity=2); s.ingest("1.1/1","locked",0)
s.ingest("1.2/2","a",3000000000000000000); s.ingest("1.3/2","b",4000000000000000000)
ok(s.get("1.1/1")[0]=="ROULETTE","locked never evicted capacity")
for _ in range(500): s.tick()
ok(s.get("1.1/1")[0]=="ROULETTE","locked survives 500 ticks")
ok(s.revive("1.2/2")=="ROULETTE" or s.get("1.2/2")[0]=="ROULETTE","revive")
s.ledger.records[0]["detail"]="tampered"; ok(not s.ledger.verify(),"ledger tamper detected")
t=SDHM(); ok(t.ingest("2.1/2","x",2500000000000000000)=="ROULETTE","exact threshold roulette")
t2=SDHM(); ok(t2.ingest("2.1/2","x",2499999999999999999)=="CALENDAR","one below threshold calendar")
def run():
    d=SDHM(roulette_capacity=3); d.ingest("1.1/1","k",4800000000000000000); d.ingest("1.1/2","c",3000000000000000000)
    for _ in range(50): d.tick()
    return d.ledger.anchor, d.coherence_seal()
ok(run()==run(),"determinism identical anchor+seal")
raises(lambda: SDHM().ingest("1.1/2","x",2.5),"float priority rejected")
raises(lambda: mul_fix(1.5,2),"float mul rejected")
c=CFAU2(); ok(c.buffer_volume_mm3()==3092505,"CFA volume 3092505")
ok(c.process_thermal_load(80000000000000000000,0)["cooling_active"] is True,"cooling exact threshold")
ok(c.process_thermal_load(79999999999999999999,0)["cooling_active"] is False,"cooling one below")
ok(c.repulsion(2000000000000000000)==974400000000000000,"repulsion value")
ok(AdherentClipboard.extract_keywords("[Pstart] Memory memory coherence [Pend]")==["memory","coherence"],"keyword dedup inside markers")
ok(DELTA_ZERO==3105620015141858 and RADICAL_ZERO==55728090000841214 and PHI==1618033988749894848,"constants")
# Capacity boundary: exactly 50/50 is within capacity; the 51st
# ingest evicts the lowest-priority unlocked unit to the Calendar.
cap=SDHM(); cap.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
for i in range(2,51):
    cap.ingest(f"1.{i}/2","unit",2500000000000000000+i)
ok(len(cap.roulette)==50,"exactly 50 of 50 held")
ok(cap.sovereignty_verify()["STATUS"]=="SOVEREIGNTY_LOCKED",
   "50/50 sovereignty locked, no false entropy")
cap.ingest("1.51/2","unit",2500000001000000000)
ok(len(cap.roulette)==50 and cap.get("1.2/2")[0]=="CALENDAR"
   and cap.get("1.1/1")[0]=="ROULETTE",
   "51st evicts lowest unlocked, locked stays")
ok(cap.sovereignty_verify()["STATUS"]=="SOVEREIGNTY_LOCKED",
   "sovereignty locked after 51st ingest")

# Pstart/Pend markers are enforced in code.
clip_sdhm=SDHM(); clip_sdhm.ingest("1.1/1","[Pstart] kernel block [Pend]",4800000000000000000)
clip=AdherentClipboard(clip_sdhm)
ok(clip.migrate_to_case("1.1/1")=="kernel block"
   and clip.coherent_case["1.1/1"]=="kernel block",
   "valid markers migrate inner block")
raises(lambda: AdherentClipboard.extract_keywords("Memory coherence"),
       "missing both markers rejected")
raises(lambda: AdherentClipboard.validate_marked_block("[Pstart] kernel"),
       "missing Pend rejected")
raises(lambda: AdherentClipboard.validate_marked_block("kernel [Pend]"),
       "missing Pstart rejected")
raises(lambda: AdherentClipboard.validate_marked_block("[Pend] kernel [Pstart]"),
       "reversed markers rejected")
raises(lambda: AdherentClipboard.validate_marked_block("[Pstart] [Pstart] kernel [Pend]"),
       "duplicated marker rejected")
raises(lambda: AdherentClipboard.validate_marked_block("[Pstart] [Pend]"),
       "empty marked block rejected")
raises(lambda: AdherentClipboard.validate_marked_block("outside [Pstart] kernel [Pend]"),
       "markers must bound the block")
bad=SDHM(); bad.ingest("1.1/1","unmarked kernel",4800000000000000000)
bad_clip=AdherentClipboard(bad); before=len(bad.ledger.records)
raises(lambda: bad_clip.migrate_to_case("1.1/1"),
       "unmarked payload cannot migrate")
ok(bad_clip.coherent_case=={} and len(bad.ledger.records)==before,
   "rejected migration leaves case and ledger untouched")
# Hexagonal respiration: six directions, every sixth tick, no
# fabricated state, deterministic report and anchor.
resp=SDHM(roulette_capacity=2)
resp.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
resp.ingest("1.2/2","candidate",2500000000000000010)
resp.ingest("1.3/2","active",2500000000000000000)
for _ in range(5): resp.tick()
ok(resp.respiration_due,"respiration due on sixth tick")
report=resp.hexagonal_respiration()
ok(report["directions"]==["INGEST","DECAY","MIGRATION",
   "REVIVAL_CHECK","SEAL","LEDGER_ANCHOR"]
   and report["tick"]==6 and report["checked_units"]==3,
   "six directions in fixed order")
ok(report["revival_candidates"]==["1.2/2"]
   and len(resp.roulette)+len(resp.calendar)==3
   and resp.ledger.verify(),
   "revival check, no fabricated unit, ledger intact")
mig=SDHM(); mig.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
mig.ingest("1.2/2","edge",2500000000000000000)
ok(mig.hexagonal_respiration()["migrated"]==["1.2/2"],
   "respiration decay migrates below threshold")
def resp_run():
    d=SDHM(); d.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
    d.ingest("1.2/2","edge",3000000000000000000)
    return d.hexagonal_respiration(), d.ledger.anchor
ok(resp_run()==resp_run(),"respiration deterministic")
raises(lambda: SDHM().hexagonal_respiration(boost=1.5),
       "float respiration boost rejected")

# Zombie corrector: one pass, defined corrections, honest reports.
z_sdhm=SDHM(); z_sdhm.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
zombie=ZombieCorrector(z_sdhm)
finding=zombie.examine("MALFORMED_ADDRESS",address="1..1")
ok(not finding["corrected"] and finding["action"]=="REPORT_ONLY"
   and len(z_sdhm.roulette)==1,"zombie reports malformed address")
over=SDHM(roulette_capacity=1)
over.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
over.ingest("1.2/2","overflow",3000000000000000000)
finding=ZombieCorrector(over).examine("CAPACITY_OVERFLOW")
ok(finding["corrected"] and len(over.roulette)==1
   and over.get("1.2/2")[0]=="CALENDAR"
   and finding["sovereignty"]=="SOVEREIGNTY_LOCKED",
   "zombie corrects capacity overflow")
lock_sdhm=SDHM(); lock_sdhm.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
lock_sdhm.calendar["1.1/1"]=lock_sdhm.roulette.pop("1.1/1")
finding=ZombieCorrector(lock_sdhm).examine("LOCKED_IN_CALENDAR")
ok(finding["corrected"] and lock_sdhm.get("1.1/1")[0]=="ROULETTE",
   "zombie returns locked unit to roulette")
finding=zombie.examine("UNKNOWN_ANOMALY")
ok(not finding["corrected"] and zombie.passes==2
   and len(zombie.findings)==2,"zombie unknown anomaly, single pass each")
broken=SDHM(); broken.ingest("1.1/1","[Pstart] kernel [Pend]",4800000000000000000)
broken.ledger.records[0]["detail"]="tampered"
finding=ZombieCorrector(broken).examine("LEDGER_BROKEN")
ok(not finding["corrected"] and not broken.ledger.verify(),
   "zombie never rewrites broken history")
print("TOTAL",n,"passed")
