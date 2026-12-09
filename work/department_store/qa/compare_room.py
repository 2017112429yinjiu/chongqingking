"""Compare independent clients' scene transforms, role draws and score packets."""
import json
import sys
from pathlib import Path


def review(where):
    logs=[json.loads((where/f"{name}.json").read_text(encoding="utf-8")) for name in ("host","two","three")]
    assert all(any(e["event"]=="complete" for e in log) for log in logs)

    def rows(log,event,number):
        return [e["data"] for e in log if e["event"]==event and e["round"]==number]

    rounds=[]
    for number in range(1,5):
        deals=[rows(log,"deal",number) for log in logs]
        if not any(deals):
            break
        assert all(len(v)==1 for v in deals)
        players=[v[0] for v in deals]
        picks=[rows(log,"pick",number) for log in logs]
        for deal,pick in zip(players,picks):
            if not pick:
                continue
            assert not deal["hunter"] and len(pick)==1
            original,after=pick[0]["initial"],pick[0]["after"]
            assert len(set(original))==len(set(after))==3 and after[1] not in original
            assert original[::2]==after[::2] and after[1]==pick[0]["chosen"]
            deal["form"]=pick[0]["chosen"]
        assert sum(v["hunter"] for v in players)==1
        assert len({v["actual"] for v in players})==len({v["manifest"] for v in players})==1
        if rounds:
            assert players[0]["actual"]!=rounds[-1]["transform_sha256"]
        result={"round":number,"seed":players[0]["seed"],"transform_sha256":players[0]["actual"],
                "assignments":[[p["job"],p["form"]] for p in players]}
        eyes=[entry for log in logs for entry in rows(log,"eyes",number)]
        if eyes:
            assert len(eyes)==2 and all(eye["detached"] and eye["distance"]>1 for eye in eyes)
            bodies=eyes[0]["bodies"]
            assert len(bodies)==2 and eyes[1]["bodies"]==bodies
            assert all(rows(log,"opened",number)==[bodies] for log in logs)
            for player,log in zip(players,logs):
                snapshots=rows(log,"eyes",number)
                if snapshots:
                    chosen="cat" if player["job"]=="躲猫猫专家" else rows(log,"pick",number)[0]["chosen"]
                    assert chosen==bodies[snapshots[0]["id"]][0]
            result["settled_bodies_from_three_peers"]=bodies
        scores=[rows(log,"score",number) for log in logs]
        if any(scores):
            assert len(scores[0])==1 and scores[0]==scores[1]==scores[2]
            s=scores[0][0]
            assert all(0<=v["points"]-v.get("whistle",0)<=100 for v in s["lines"])
            if players[0].get("body_paint_only"):
                painters={str(peer) for log in logs for peer in rows(log,"body_ink",number)}
                skins=[rows(log,"skins",number) for log in logs]
                assert len(skins[0])==1 and skins[0]==skins[1]==skins[2]
                assert set(skins[0][0])==painters
                assert all(v[:2]==["mini",1] for v in skins[0][0].values())
                result["verified_body_ink_peers"]=len(painters)
            else:
                assert all(2 in rows(log,"ink",number) for log in logs)
            seeker=next(v for v in s["lines"] if v["hunter"])
            hiders=[v for v in s["lines"] if not v["hunter"]]
            if players[0].get("hunt_feedback"):
                for player,log in zip(players,logs):
                    effects=rows(log,"hunt_fx",number)
                    assert "tag.wav" in effects
                    if not player["hunter"]:
                        assert "capture" not in effects and "sense" not in effects
                    elif number in (1,4):
                        assert "capture" in effects
                    elif number==3:
                        assert ("sense" in effects)==(player["job"]=="杀意感知")
                result["feedback_privacy_verified"]=True
            shotgun="whistle" in seeker
            if number in (1,4):
                # Older captures record the 150-second stage clock and a ten-HP miss.
                full_clock=any(stage=="seek" and seconds>151 for log in logs
                               for stage,seconds in rows(log,"phase",number))
                assert s["hunter_win"] and seeker["hp"]==(100 if shotgun else (95 if full_clock else 90)) and seeker["points"]==100
                assert all(v["hp"]==0 for v in hiders)
            elif number==2:
                assert not s["hunter_win"] and seeker["hp"]==(100 if shotgun else 0)
                assert all(v["points"]==100 for v in hiders)
            elif number==3:
                assert s["reason"]=="时间到" and seeker["hp"]==100
                assert any(rows(log,"late_miss",number) for log in logs)
                assert all(any(stage=="frenzy" for stage,_ in rows(log,"phase",number)) for log in logs)
            result.update(reason=s["reason"],hunter_hp=seeker["hp"],scores=[v["points"] for v in s["lines"]])
        rounds.append(result)
        if "disguise_stock" in players[0]:
            layout=players[0]["disguise_stock"]
            assert all(p["disguise_stock"]==layout for p in players)
            if len(rounds)>1: assert rounds[-2]["disguise_stock_sha256"]!=layout
            result["disguise_stock_sha256"]=layout
        if "store_plan" in players[0]:
            plan=players[0]["store_plan"]
            ground=players[0]["ground_stock"]
            assert plan in (0,1) and all((p["store_plan"],p["ground_stock"])==(plan,ground) for p in players)
            if len(rounds)>1:
                assert rounds[-2]["store_plan"]!=plan and rounds[-2]["ground_stock_sha256"]!=ground
            result.update(store_plan=plan,ground_stock_sha256=ground)
        if "tea_plan" in players[0]:
            plan=players[0]["tea_plan"]
            assert plan in (0,1) and all(p["tea_plan"]==plan for p in players)
            if len(rounds)>1:
                assert rounds[-2]["tea_plan"]!=plan
            result["tea_plan"]=plan
    (where/"comparison.json").write_text(json.dumps(rounds,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


if __name__=="__main__":
    for directory in sys.argv[1:]:
        review(Path(directory))
