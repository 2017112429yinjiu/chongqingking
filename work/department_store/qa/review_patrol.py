"""Compare three room copies and compile the unmarked patrol and store views."""
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def contact(rows, output, font):
    panel_w, panel_h, caption_h = 640, 360, 35
    sheet = Image.new("RGB", (panel_w * 2, (panel_h + caption_h) * ((len(rows)+1)//2)), "#202a24")
    draw = ImageDraw.Draw(sheet)
    for index, (path, title) in enumerate(rows):
        with Image.open(path) as image:
            image.thumbnail((panel_w, panel_h))
            x, y = index % 2 * panel_w, index // 2 * (panel_h + caption_h)
            sheet.paste(image, (x+(panel_w-image.width)//2, y+(panel_h-image.height)//2))
            draw.text((x+12, y+panel_h+3), title, font=font, fill="#f4eee0")
    sheet.save(output, quality=90)


def review(patrol, gallery, output, font):
    reports = [read(patrol / f"{p}_layouts.json") for p in ("host","two","three")]
    assert reports[0] == reports[1] == reports[2] and reports[0]["1"] != reports[0]["2"]
    answers = read(patrol / "answer.json")
    views = [v for path in patrol.glob("*_views.json") for v in read(path)]
    results = []
    zones = {"Soap and household paper aisle":"日杂架", "Tea and bakery aisle":"糕点架",
             "Enamel and sundries aisle":"搪瓷杂货架", "Watch repair collection table":"钟表修配台",
             "Reading table west":"西阅览桌","Reading table east":"东阅览桌",
             "Reading stools east":"东桌凳列","Reading stools west":"西桌凳列",
             "Bookshop window plants":"书刊部窗边","Travel window plants":"旅行用品部窗边",
             "Travel packing table":"包裹打包桌"}
    articles=any(v["zone"]=="Literary browsing bin" for v in views)
    if articles:
        zones.update({"Mantel clock showcase":"座钟陈列柜","Literary browsing bin":"文学书刊矮台",
                      "Window periodicals bin":"窗边画报矮台","Stepped suitcase island":"中央箱包展台",
                      "Window suitcase island":"窗边箱包展台","Umbrella fitting rack":"晴雨伞展架",
                      "Travel umbrella reserve":"旅行部补货伞架"})
        assert {a["form"] for a in answers}=={"suitcase","periodical","umbrella"}
    for n, expected in ((1,8 if articles else 11),(2,8)):
        shots = sorted((v for v in views if v["round"]==n),key=lambda v:v["photo"])
        assert len(shots)==expected and len({v["zone"] for v in shots})==expected
        subjects = [a for a in answers if a["round"]==n]
        assert len(subjects)==len({a["zone"] for a in subjects})==2
        assert all(a["real_neighbours"]>0 and any(v["zone"]==a["zone"] for v in shots) for a in subjects)
        if articles:
            for a in subjects:
                shot=next(v for v in shots if v["zone"]==a["zone"])
                assert a["id"] in shot["visible_ids"], (a["zone"],shot)
                assert 0<a["settled_with_seconds_left"]<35
                previous,actual=([float(n) for n in a[k].strip("()").split(",")] for k in ("slot","settled_position"))
                assert math.dist(previous,actual)<.16,(previous,actual)
        panels = []
        for v in shots:
            key = v["zone"]
            title = "玻璃柜 "+key[-2:] if key.startswith("Glass counter") else zones[key]
            panels.append((patrol/v["photo"],title))
        contact(panels, output/f"hunt_{n}.jpg", font)
        results.append({"round":n,"views":len(shots),"installations":subjects,"actual_layout_hash":reports[0][str(n)]})
    f=output/"patrol_check.json"
    f.write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    names=["三楼 · 钟表修配","三楼 · 文具书刊","三楼 · 旅行箱包","三楼 · 晴雨伞",
           "一楼 · 日用针线","二楼 · 茶座报刊"]
    if articles:
        names=["座钟陈列柜与落地钟","修配工作台与表带样板","画报矮台与书刊架",
               "箱包展台与行李秤","旅行木箱与帽盒","晴雨伞展架"]
    contact(list(zip(sorted(gallery.glob("*.jpg")),names,strict=True)),output/"departments.jpg",font)


if __name__=="__main__":
    patrol, gallery, output = map(Path, sys.argv[1:4])
    output.mkdir(parents=True,exist_ok=True)
    review(patrol,gallery,output,ImageFont.truetype(sys.argv[4],21))
