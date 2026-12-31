from punishment_x_giroscopic import *
import punishment_x_giroscopic as m
passed=0
def ok(cond):
    global passed; assert cond; passed+=1
def raises(fn, exc=InvalidParameter):
    global passed
    try: fn()
    except exc: passed+=1; return
    raise AssertionError("expected raise")
# constants exact
ok(DELTA_ZERO==3105620015141858); ok(RADICAL_0==55728090000841214 and RADICAL_0_FLOOR_ROOT==RADICAL_0-5 and RADICAL_0_FLOOR_ROOT**2<=DELTA_ZERO*ONE<(RADICAL_0_FLOOR_ROOT+1)**2 and RADICAL_0**2//ONE==DELTA_ZERO)
ok(PHI==1618033988749894848); ok(PULSE_CYCLE==(4,6,8,9)); ok(len(MODULES)==48)
# strict types
for bad in (1.0,True,"7",None):
    raises(lambda b=bad: require_int("x",b))
raises(lambda: seven_lines([1.5],4)); raises(lambda: seven_lines([],4)); raises(lambda: seven_lines([1],5))
raises(lambda: o333_signature(333,1)); raises(lambda: reserve_operator(11)); raises(lambda: reserve_operator(334))
# signature bounded + journal chain
j=AnchorJournal()
for i,v in enumerate([10,-5,999,0,123456]): r=j.append(v,i); ok(0<=r["signature"]<333)
ok(j.verify_chain()); ok(len(j.records)==5)
j.records[2]["value"]=1000; raises(lambda: j.verify_chain(),PerimeterBreach)
j2=AnchorJournal(); j2.append(7,0,pinned=True); j2.records[0]["pinned"]=False
raises(lambda: j2.verify_chain(),PerimeterBreach)
# seven lines brake exact, engraved only pulse9
for pulse in PULSE_CYCLE:
    st=seven_lines([10,20,30],pulse); ok(st["residual"]==0); ok(st["engraved"]==(pulse==9))
    ok(st["clockwise"]==660); ok(st["counter"]==420); ok(st["eye"]==240)
# wagons golden brackets chunking
w=pulse_wagons("ABCDEFGHIJKLMNOPQRSTUV")
ok([x["pulse"] for x in w]==[4,6,8,9])
ok(w[0]["pixels"][0]=="((65))"); ok(sum(len(x["values"]) for x in w)==22)
raises(lambda: pulse_wagons("")); raises(lambda: pulse_wagons(123))
# v16 cg1100 mirror regeneration respiration chamber
v=v16_collision(11); ok(v["asym"]==14641 and v["sym"]==10000 and v["force"]==4641)
ok(cg1100(1100)["fixed_point"]==8); ok(cg1100(0)["anchored"]>=0); raises(lambda: cg1100(-1))
ok(mirror33(10)["pair_sum"]==33); ok(regeneration(5,3,7)==47)
ok([hexagonal_respiration(t) for t in range(6)]==[1,2,3,4,5,6])
ok(axial_chamber(20)["level"]==3)
# dual verdict forged passes A fails B; boundaries exact
ok(path_a(8*ONE)); ok(not path_a(8*ONE+1)); ok(path_a(-8*ONE)); ok(not path_a(-8*ONE-1))
val=5*ONE; dv=dual_verdict(val,make_frame(val),"forged")
ok(dv["path_a"] and not dv["path_b"] and dv["forged_seal"] and not dv["admitted"])
dv2=dual_verdict(val,make_frame(val),external_seal_for(val)); ok(dv2["admitted"])
raises(lambda: path_b(val,"[Pstart]5[Pend]",external_seal_for(val)),ForgedSeal)
# tolerance layers
ok(tolerance_layer(10,0)["layer"]==1); ok(tolerance_layer(11,0)["layer"]==2)
ok(tolerance_layer(100,2)["layer"]==2); ok(tolerance_layer(100,3)["action"]=="EPERM")
ok(tolerance_layer(101,0)["layer"]==3)
# fixed rule register
reg=FixedRuleRegister(); r1=reg.encounter("k",42); r2=reg.encounter("k",999)
ok(r1["first"] and not r2["first"] and r2["value"]==42 and r1["rules_unchanged"] and r2["rules_unchanged"])
# reserve fractal shadow zombie
ok(reserve_operator(12)["working_deck"]=="deck-12"); ok(reserve_operator(333)["operator"]==333)
for lv in range(FRACTAL_MAX_LEVEL+1):
    ok(fractal_scale(lv)["base"]==333**(lv+1)); ok(fractal_scale(lv)["squared"]==333**(2*(lv+1)))
ok(fractal_scale(1)["kind"]=="asymmetric"); ok(fractal_scale(2)["kind"]=="symmetric")
raises(lambda: fractal_scale(FRACTAL_MAX_LEVEL+1)); raises(lambda: fractal_scale(-1))
sh=ParallelShadow(); ok(0<=sh.observe(5)<333)
z=ZombieRectifier(); ok(z.rectify("a1",70)["residual"]==0); ok(not z.rectify("a1",70)["rectified"])
ok(z.rectify("a2",-3)["correction"]==3)
# roulette calendar migrate/quarantine/revive capacity
rc=RouletteCalendar(capacity=2); rc.put("a",1,pinned=True); rc.put("b",50); rc.put("c",60)
ok("b" in rc.calendar and "a" in rc.roulette)  # weakest unlocked migrated, not deleted
ok(rc.quarantine("c")["in_calendar"]); rc.revive("b"); ok("b" in rc.roulette and "b" not in rc.calendar)
raises(lambda: rc.put("a",1)); raises(lambda: rc.revive("zzz"))
rc2=RouletteCalendar(capacity=1); rc2.put("x",1,pinned=True)
raises(lambda: rc2.put("y",2),CapacityError)
# priority decay exact, cooling
ok(priority_decay(1024,24)==512); ok(priority_decay(1024,23)==1024); ok(priority_decay(1024,48)==256)
ok(cooling_volume_permille(10,4)==100000)
# ecosystem operators falsifiable
ok(operator12(9,10)["passes"]); ok(not operator12(8,10)["passes"]); ok(operator12(1,1)["square"]==144)
ok(rectangle(7,8)["contained"]); ok(not rectangle(100,0)["contained"])
ok(capped_ballast(100)["capped"] and capped_ballast(100)["ballast"]==64)
ok(not capped_ballast(64)["capped"])
base=dict(origin_anchored=True,dual_paths_agree=True,rectangle_contained=True,
          ballast_within_cap=True,journal_sealed=True,pulse_closed=True)
ok(operator13(base)["admitted"])
for k in base:
    c=dict(base); c[k]=False; g=operator13(c); ok(not g["admitted"] and g["failed"]==[k])
# pipeline admitted, forged external excluded, ballast over cap excluded
e=GiroscopicEngine(); r=e.run("LOGOS_GENESIS_X3_GIROSCOPIC_DATA_STREAM_TOTAL_RECALLXX")
ok(r["admitted"] and r["journal_records"]==2)
e2=GiroscopicEngine(); r2=e2.run("ABCDEFGHIJKLMNOPQRSTUV",external_value=5*ONE,
    frame=make_frame(5*ONE),external_seal="forged")
ok(not r2["admitted"] and "dual_paths_agree" in r2["gate"]["failed"])
e3=GiroscopicEngine(); r3=e3.run("ABCDEFGHIJKLMNOPQRSTUV",ballast_load=100)
ok(not r3["admitted"] and "ballast_within_cap" in r3["gate"]["failed"])
# determinism repeat
e4=GiroscopicEngine(); r4=e4.run("LOGOS_GENESIS_X3_GIROSCOPIC_DATA_STREAM_TOTAL_RECALLXX")
ok(r4["signature"]==r["signature"] and r4["shadow"]==r["shadow"])
# audit pass: inverse scaling decays, denominator grows
r0=inverse_scaling_residual(0); r1=inverse_scaling_residual(1000); r2=inverse_scaling_residual(10**9)
ok(r0>r1>r2>=0); ok(inverse_scaling_residual(10**12)<5*10**9)
ok(all(inverse_scaling_residual(e)>=inverse_scaling_residual(e+1) for e in (0,10,333,10000)))
raises(lambda: inverse_scaling_residual(-1)); raises(lambda: inverse_scaling_residual(1.5))
# exact L=0, bands separate
ok(sovereignty_gate(0)["at_unit_zero"]); ok(not sovereignty_gate(1)["at_unit_zero"])
ok(sovereignty_gate(3*ONE)["verdict"]=="EPERM"); ok(tolerance_layer(10,0)["layer"]==1)
# stream policy resets on every success branch, attack only five in a row
sp=StreamErrorPolicy()
for _ in range(4): out=sp.evaluate(500)
ok(out["consecutive_failures"]==4 and not out["attack_detected"])
ok(sp.evaluate(5)["consecutive_failures"]==0)          # layer 1 success resets
for _ in range(2): sp.evaluate(500)
ok(sp.evaluate(50)["consecutive_failures"]==0)          # layer 2 success resets below three failures
for _ in range(5): out=sp.evaluate(500)
ok(out["attack_detected"] and out["consecutive_failures"]==5)
# div_fix named zero, exact
ok(div_fix(1,2)==ONE//2); ok(div_fix(7,1)==7*ONE); raises(lambda: div_fix(1,0))
raises(lambda: div_fix(1.0,2)); raises(lambda: div_fix(1,True))
# stability reachable both ways, bounded permille, empty refused
ok(stability_reduction(11*ONE)["stable"]); ok(not stability_reduction(ONE)["stable"])
ok(0<=stability_reduction(100*ONE)["stability_permille"]<=1000)
ok(not stability_reduction(50*ONE)["stable"])  # entropy reachable from above seven
ok(stability_reduction(8*ONE)["steps"]==1); raises(lambda: GiroscopicEngine().run(""))
# pulse force integer table, equilibrium zero-sum
for pulse in PULSE_CYCLE:
    st=seven_lines([10,20,30],pulse)
    ok(st["force_sine_permille"]==PULSE_FORCE_TABLE[pulse][0])
    ok(st["eye"]+st["brake"]==0 and st["residual"]==0)
# cg1100 finite exact quantity
cg=cg1100(1100); ok(cg["finite_power"]==1100**5); ok(cg["finite_power_mod_8"]==0)
ok(cg["verdict"]=="FINITE_QUANTITY_ANCHORED_IN_PIXEL")
# signature collision space declared bounded, journal seal distinguishes
ja=AnchorJournal(); jb=AnchorJournal(); ja.append(3,0); jb.append(336,0)
ok(ja.records[0]["seal"]!=jb.records[0]["seal"]); ok(ja.verify_chain() and jb.verify_chain())

# integrated cycle: every module runs on real flow values
e5=GiroscopicEngine(); r5=e5.run("LOGOS_GENESIS_X3_GIROSCOPIC_DATA_STREAM_TOTAL_RECALLXX")
ok(r5["admitted"] and r5["conditions"]["pulse_closed"])
for st in r5["stages"]:
    for key in ("v16","cg1100","mirror33","regeneration","axial_chamber",
                "inverse_scaling_residual","sovereignty","stability","stream_policy",
                "zombie","register","roulette","priority","cooling_volume_permille",
                "operator12","reserve_operator","fractal_scale","uhal","anti_drone",
                "genomic_stabilizer","temporal_eye","shadow","sector"):
        ok(key in st)
ok(r5["zombie_strikes"]==8); ok(r5["calendar_archive"]==2); ok(r5["roulette_active"]==6)
ok(r5["stages"][0]["register"]["first"]); ok(e5.register.journal.verify_chain())
ok(r5["stages"][-1]["temporal_eye"]["eye_open"]); ok(r5["stages"][-1]["uhal"]["synchronized"])
ok(r5["stages"][0]["anti_drone"]["captured"]); ok("shield" in r5["stages"][0]["genomic_stabilizer"])
# pulse closure: partial final wagon at pulse 9 is not closed
e6=GiroscopicEngine(); r6=e6.run("LOGOS_GENESIS_X3_GIROSCOPIC_DATA_STREAM_TOTAL_RECALL")
ok(not r6["admitted"] and r6["gate"]["failed"]==["pulse_closed"])
ok(pulse_wagons("ABCDEFGHIJKLMNOPQRSTUVWXYZ1")[-1]["complete"])
ok(not pulse_wagons("ABCDEFGHIJKLMNOPQRSTUV")[-1]["complete"])
# rectangle reads real flow loads and can fail in the pipeline
e7=GiroscopicEngine(); r7=e7.run(bytes([0]*18+[255]*9))
ok(not r7["conditions"]["rectangle_contained"] and "rectangle_contained" in r7["gate"]["failed"])
ok(r5["rectangle_loads"]==(3,4) and r5["rectangle"]["contained"])
# one fixed policy: layer 2 refuses from three failures, no reset loophole
sp2=StreamErrorPolicy()
for _ in range(4): sp2.evaluate(500)
out=sp2.evaluate(50); ok(out["action"]=="EPERM" and out["consecutive_failures"]==5 and out["attack_detected"])
sp3=StreamErrorPolicy()
for _ in range(3): sp3.evaluate(500)
ok(sp3.evaluate(50)["action"]=="EPERM")
ok(tolerance_layer(50,3)["action"]=="EPERM")
# pulse force table order, cg1100 effective reduction, mirror multiples
ok(PULSE_FORCE_TABLE[4]==(757,653)); ok(PULSE_FORCE_TABLE[6]==(279,960))
ok(cg1100(1100)["anchored"]==0 and cg1100(1)["anchored"]==(1101**2)%8)
ok(mirror33(33)["pair_sum"]==0 and mirror33(33)["multiple_of_33"])
ok(mirror33(66)["pair_sum"]==0); ok(not mirror33(10)["multiple_of_33"])
# journal tick monotonicity at append and at verification
jt=AnchorJournal(); jt.append(1,5); raises(lambda: jt.append(2,4))
jt2=AnchorJournal(); jt2.append(1,0); jt2.append(2,1); jt2.records[1]["tick"]=0
jt2.records[0]["tick"]=5; raises(lambda: jt2.verify_chain(),PerimeterBreach)
# stability both outcomes from above seven
ok(stability_reduction(50*ONE)["verdict"]=="ENTROPY_DETECTED")
ok(stability_reduction(15*ONE)["verdict"]=="STABLE")
# uhal, anti-drone, genomic, temporal eye units
ok(uhal_sync("p1",42,0)["frame"]=="[Pstart]42[Pend]"); raises(lambda: uhal_sync("",42,0))
ok(anti_drone_stage([10,1,10,1],9)["scan_asymmetry"]==18)
ok(genomic_stabilizer([10,20,30])["nucleus"]==60)
ok(temporal_eye(0,9)["eye_open"] and not temporal_eye(0,4)["eye_open"])
# O333 signature sealed per record, recomputed, drift named
js=AnchorJournal(); js.append(11,0); js.append(22,1); ok(js.verify_chain())
js.records[1]["signature"]=(js.records[1]["signature"]+1)%333
try:
    js.verify_chain(); ok(False)
except PerimeterBreach as e:
    ok("O333 signature mismatch at record 1" in str(e))
jd=AnchorJournal(); jd.append(11,0); jd.signature=(jd.signature+1)%333
try:
    jd.verify_chain(); ok(False)
except PerimeterBreach as e:
    ok("drifted from journal tip" in str(e))
from punishment_x_giroscopic import _canon
# canonical length-prefixed serialization: field boundaries unambiguous
ok(seal_of(["ab","c"])!=seal_of(["a","bc"]))
ok(seal_of([1,23])!=seal_of([12,3]))
ok(_canon(["ab","c"])==(2).to_bytes(8,"big")+b"ab"+(1).to_bytes(8,"big")+b"c")
print(f"{passed} tests passed, 0 failed")
