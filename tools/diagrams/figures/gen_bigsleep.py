# -*- coding: utf-8 -*-
"""big-sleep-theory-zh（_posts 文章）：「大睡理論」導讀的 6 張內嵌 SVG 圖表。

  圖 1  bigsleep-three-numbers   W／θ／κ 三個數字與判準
  圖 2  bigsleep-price-stairs    固定能力的價格每 2.5 個月減半（階梯）
  圖 3  bigsleep-threshold       門檻是一個大小，不是一個日期（三個算例）
  圖 4  bigsleep-rule-vs-date    依大小決定 vs 事先訂日期（71–82% vs 27–47%）
  圖 5  bigsleep-portable-tied   可攜帶 vs 綁定型，與 SWE-bench 的保存期實測
  圖 6  bigsleep-race            等待競賽：為什麼競爭讓人不敢睡

這篇是 source/_posts/ 的一般文章，所以嵌入走本檔的 embed()（同 embed_wm.py 的模式），
不用 tools/diagrams/embed_figs.py（後者只吃 source/<note>/ 筆記）。

用法：
    python gen_bigsleep.py            # 產生 SVG + 量測 HTML + 嵌入 body.md
House style 一律走 svglib.py；標籤一律真正的 <text>，量測才抓得到。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)                     # same dir (figures/)
sys.path.insert(0, os.path.dirname(_HERE))    # parent dir (svglib.py)
from svglib import Svg, C, MUT, TXT, CARD, CARD2  # noqa: E402

HERE = _HERE
REPO = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))
MEASURE = os.path.join(REPO, "_work", "diagrams")
WORK = os.path.join(REPO, "_covergen", "big-sleep-theory-zh")
DASH = 'fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"'


def fig_three_numbers(s):
    """圖 1：三個數字 + 判準。"""
    cards = [
        (48, "teal", "W　專案大小", "用今天的工具要做幾個月",
         ["11 種規模都測過", "從 2 週到 3 年", "W 越大，等待越划算"]),
        (322, "blue", "θ　鎖定 lock-in", "開工後，後來的進步還進不進來",
         ["θ=1　綁進權重、硬件", "θ=0　資料、測試、證明", "θ<0　邊做邊學會"]),
        (596, "amber", "κ　努力成本", "一個月的工作等於延後幾個月",
         ["κ=0　只在乎完工日期", "κ=1　工等於錢與機會", "κ 越大，門檻越低"]),
    ]
    for x, col, name, how, bullets in cards:
        s.rect(x, 116, 256, 196, fill=CARD2, stroke=C[col] + "66", rx=12)
        s.text(x + 20, 150, name, 15.5, C[col], "700")
        s.text(x + 20, 174, how, 12, MUT)
        for i, b in enumerate(bullets):
            s.text(x + 20, 210 + i * 24, b, 12.5, TXT)

    s.rect(48, 336, 804, 100, fill=CARD, stroke=C["teal"] + "66", rx=12)
    s.text(72, 370, "等待划不划算，只由這三個數字決定", 14.5, C["teal"], "700")
    s.text(72, 398, "W 大於門檻 → 先睡；W 小於門檻 → 現在開工。門檻由 θ 與 κ 算出來。",
           13, TXT)
    s.text(72, 422, "門檻是一個「大小」，不是日曆上的一天——這是整篇論文最實用的一句。",
           13, MUT)


def fig_price_stairs(s):
    """圖 2：價格階梯（示意）+ 資料來源面板。"""
    # 階梯往下掉：每 2.5 個月減半；x(月)=110+40t
    steps = [(110, 140), (210, 188), (310, 236), (410, 284), (510, 332), (610, 380)]
    labels = ["$100", "$50", "$25", "$12.5", "$6.3", "$3.1"]
    for i, (_x, y) in enumerate(steps):
        s.p.append('<path d="M 110 %s L 650 %s" %s/>' % (y, y, DASH))
        s.text(98, y + 4, labels[i], 12, MUT, "normal", "end")

    d = ["M %d %d" % steps[0]]
    for i in range(1, len(steps)):
        d.append("H %d V %d" % (steps[i][0], steps[i][1]))
    d.append("H 650")
    s.p.append('<path d="%s" fill="none" stroke="%s" stroke-width="3"/>'
               % (" ".join(d), C["teal"]))

    # 座標軸
    s.line(104, 396, 650, 396, "#30363d", 1.5)
    for t, x in ((0, 110), (3, 230), (6, 350), (9, 470), (12, 590)):
        s.text(x, 424, str(t), 12, MUT, "normal", "middle")
    s.text(636, 424, "個月", 12, MUT, "normal", "end")
    s.text(110, 120, "每單位固定能力的價格（今天視為 $100）", 12, MUT)

    # 資料面板
    s.rect(660, 130, 192, 310, fill=CARD, stroke=C["amber"] + "66", rx=12)
    s.text(676, 162, "資料怎麼來", 12.5, C["amber"], "700")
    rows = [("・34 條價格史", TXT), ("・119 次降價", TXT), ("・3 個公開來源", TXT),
            ("　Epoch AI　14 條", MUT), ("　Aider 排行榜　12 條", MUT),
            ("　mini-SWE-agent　8 條", MUT)]
    for i, (t, col) in enumerate(rows):
        s.text(676, 188 + i * 20, t, 11.5, col)
    s.line(676, 306, 844, 306, "#30363d", 1.5)
    s.text(676, 332, "每 2.5 個月減半", 12.5, C["teal"], "700")
    for i, t in enumerate(["95% 區間 2.2–2.8 個月", "一年後：$100 → 約 $3.5",
                           "階梯式：每月平均省 14%", "（平滑趨勢是 28%）"]):
        s.text(676, 356 + i * 20, t, 11.5, TXT if i < 3 else MUT)

    s.text(110, 470, "降價是階梯，不是斜坡：等的時候，可能碰上很久沒有更便宜的新模型。",
           12.5, MUT)



def fig_threshold(s):
    """圖 3：三個算例的門檻 vs 12 個月的專案。"""
    x0, scale = 250, 22.0
    rows = [
        (170, "機器人新創", "θ=1、κ=0　自己訓 robot policy", 7.2, "amber", "先睡"),
        (250, "博士生", "θ=0、κ=1　大型計畫搬到新語言", 5.7, "teal", "先做研究、再等"),
        (330, "軟體公司", "θ=0.25、κ=0　vendor 模型上的 agent", 23.0,
         "green", "現在開工"),
    ]
    ref = x0 + 12 * scale
    s.p.append('<path d="M %s 130 L %s 372" %s/>' % (ref, ref, DASH))
    s.text(ref + 10, 124, "12 個月的專案", 12.5, MUT)

    for cy, name, cond, months, col, verdict in rows:
        w = months * scale
        s.text(238, cy - 4, name, 14, TXT, "700", "end")
        s.text(238, cy + 16, cond, 11, MUT, "normal", "end")
        s.rect(x0, cy - 22, w, 44, fill=C[col] + "22", stroke=C[col] + "88", rx=8)
        s.text(x0 + 14, cy + 5, "%s 個月" % months, 12.5, C[col], "700")
        s.text(x0 + w + 12, cy + 5, verdict, 12.5, C[col], "700")

    s.text(48, 414, "門檻＝等待仍然划算的最大專案大小；由降價速度、鎖定 θ、努力成本 κ 決定。",
           12.5, MUT)


def fig_rule_vs_date(s):
    """圖 4：依大小決定 vs 固定日期，各抓到多少最好的節省。"""
    x0, scale = 250, 5.0
    rows = [
        (170, "依大小決定（論文規則）", 71, 82, "teal", "71–82%"),
        (250, "事先訂一個固定日期", 27, 47, "gray", "27–47%"),
    ]
    s.line(x0, 130, x0, 280, "#30363d", 1.5)
    for cy, name, lo, hi, col, tag in rows:
        s.text(238, cy + 5, name, 13.5, TXT, "700", "end")
        s.rect(x0, cy - 20, hi * scale, 40, fill=C[col] + "1a",
               stroke=C[col] + "88", rx=8)
        s.rect(x0 + lo * scale, cy - 20, (hi - lo) * scale, 40,
               fill=C[col] + "66", stroke=C[col], rx=8)
        s.text(x0 + hi * scale + 12, cy + 5, tag, 13.5, C[col], "700")
    s.text(48, 118, "抓到理論上最好節省的幾成", 12, MUT)

    for x, title, lines in [
        (48, "差在哪裡",
         ["固定日期不看實際出了什麼模型：可能在大降價", "之後多睡，也可能在降價前一刻醒來。"]),
        (460, "一直等也不行",
         ["1 個月的專案等到下一個模型，平均慢 4.6 倍；", "4 個月的慢 50%；8 個月打平。"]),
    ]:
        s.rect(x, 300, 400, 110, fill=CARD, stroke=C["blue"] + "66", rx=12)
        s.text(x + 20, 334, title, 14, C["blue"], "700")
        for i, t in enumerate(lines):
            s.text(x + 20, 362 + i * 22, t, 12.5, TXT)


def fig_portable_tied(s):
    """圖 5：可攜帶 vs 綁定型 + SWE-bench 保存期。"""
    for x, col, name, sub, bullets, verdict in [
        (48, "teal", "可攜帶　portable　θ=0", "換了模型還能直接用",
         ["・問題陳述、驗證過的證明", "・資料、測試、評測",
          "・大部分 scaffold（外掛框架）"], "⇒ 現在就該做"),
        (460, "amber", "綁定型　tied　θ=1", "換了模型就作廢",
         ["・自己訓的模型權重", "・綁在固定硬件上的東西",
          "・多數要重跑一次"], "⇒ 值得等"),
    ]:
        s.rect(x, 116, 400, 200, fill=CARD2, stroke=C[col] + "66", rx=12)
        s.text(x + 20, 150, name, 15, C[col], "700")
        s.text(x + 20, 174, sub, 12, MUT)
        for i, b in enumerate(bullets):
            s.text(x + 20, 206 + i * 22, b, 12.5, TXT)
        s.text(x + 20, 288, verdict, 13.5, C[col], "700")

    s.rect(48, 340, 804, 176, fill=CARD, stroke=C["blue"] + "66", rx=12)
    s.text(72, 374, "專用系統能撐多久？SWE-bench 的實測", 14.5, C["blue"], "700")
    for i, t in enumerate([
            "・91 個系統（76 個 scaffold、15 個微調）自 2024 年 11 月起提交",
            "・scaffold 中位保存期 2.8 個月；微調系統對上開源權重模型 1.8 個月",
            "・榜首紀錄：一半在 11 天內被別人打破",
            "・只靠更好的模型，通用 agent 2.3 個月就追平 → 保存期短是可預期的",
            "・留意：scaffold 的優勢有一部分可能只是對 benchmark 調參"]):
        s.text(72, 402 + i * 24, t, 12.5, TXT if i < 4 else MUT)


def fig_race(s):
    """圖 6：等待競賽的四步推理 + 兩種工作的差別。"""
    boxes = [
        ("兩隊都想等到門檻", "獨自工作時最好的開工日"),
        ("但只要有一隊早醒", "先做完的人獨贏"),
        ("所以兩隊都提早開工", "誰也不敢真的睡"),
        ("多花的努力", "可能接近獎金的價值"),
    ]
    for i, (t, sub) in enumerate(boxes):
        x = 48 + i * 210
        col = ["teal", "amber", "rose", "rose"][i]
        s.box(x, 150, 182, 104, t, sub, col, fill=CARD2, tsize=13, dsize=11)
        if i < 3:
            s.arrow(x + 184, 202, x + 208, 202)

    for x, col, title, line in [
        (48, "teal", "綁定型工作：競爭幾乎不改變答案",
         "反正醒著的人也快不了多少，搶跑沒有意義。"),
        (460, "rose", "可攜帶工作：競爭改變很大",
         "先做先得，所以兩隊都不敢睡。"),
    ]:
        s.rect(x, 286, 400, 120, fill=CARD, stroke=C[col] + "66", rx=12)
        s.text(x + 20, 320, title, 13.5, C[col], "700")
        s.text(x + 20, 352, line, 12.5, TXT)

    s.text(48, 444,
           "分享（論文、開源權重、人跳槽）會緩和搶跑；反過來，如果對手能抄你的成果，兩隊反而都等得太晚。",
           12.5, MUT)

FIGS = [
    ("bigsleep-three-numbers", "big-sleep-theory-zh", 1, 900, 460,
     "拆開來看：只有三個數字在決定要不要睡",
     "W 是量、θ 是鎖定、κ 是成本——「該不該等」被化成一句可以算的話",
     fig_three_numbers,
     "圖 1：論文的模型只有三個輸入——專案有多大（W）、成果有多黏在今天的工具上（θ）、"
     "一個月的工作相當於延後多久（κ）。判準是一條不等式，不是日曆上的一個日期。"
     "｜手繪 SVG 圖表"),
    ("bigsleep-price-stairs", "big-sleep-theory-zh", 2, 900, 500,
     "為什麼等待可能划算：能力價格每 2.5 個月減半",
     "示意圖：真實價格史是階梯，這裡畫的是 34 條歷史的平均節奏",
     fig_price_stairs,
     "圖 2：固定能力的價格每 2.5 個月減半（34 條公開價格史、119 次降價）。"
     "階梯只是示意——真實降價是跳躍的，所以論文規劃時用每月 14% 的階梯速率，"
     "而不是 28% 的平滑趨勢。｜手繪 SVG 圖表"),
    ("bigsleep-threshold", "big-sleep-theory-zh", 3, 900, 440,
     "大睡定理的答案是一個「大小」，不是一個日期",
     "同樣 12 個月的專案，三個團隊的門檻差了 3 倍以上",
     fig_threshold,
     "圖 3：論文附錄的三個算例，三個團隊的專案都是 12 個月，但門檻差了 3 倍以上。"
     "論文對機器人新創列出三個量測（7.2、4.9、10.8 個月），圖中畫的是規劃用的 7.2。"
     "｜手繪 SVG 圖表"),
    ("bigsleep-rule-vs-date", "big-sleep-theory-zh", 4, 900, 440,
     "依大小決定，比事先訂一個日期好得多",
     "34 條價格史 × 11 種規模 × 3 種鎖定 × 3 種努力成本",
     fig_rule_vs_date,
     "圖 4：在 34 條價格史上，「依大小決定」的規則抓到理論最好節省的 71–82%，"
     "事先訂一個日期只有 27–47%。但一直等也不是答案：小專案一等等就慢好幾倍。"
     "｜手繪 SVG 圖表"),
    ("bigsleep-portable-tied", "big-sleep-theory-zh", 5, 900, 536,
     "兩種工作：搬得走的，和搬不走的",
     "可攜帶的成果換模型還能用，所以該現在做；綁定的成果換模型就作廢，所以值得等",
     fig_portable_tied,
     "圖 5：可攜帶與綁定型工作的分野，以及 SWE-bench 上專用系統的保存期實測——"
     "一個 scaffold 大約三個月就被下一個模型追平，但這些成果本身可以搬到新模型上。"
     "｜手繪 SVG 圖表"),
    ("bigsleep-race", "big-sleep-theory-zh", 6, 900, 480,
     "為什麼比賽中的隊伍睡得少",
     "獨自工作最好的開工日，在有人搶先時會塌掉",
     fig_race,
     "圖 6：等待競賽的推理鏈。論文用賽局模型證明：競爭幾乎不改變綁定型工作的答案，"
     "但對可攜帶的工作，兩隊都會提早開工，多花的努力可能接近獎金的價值。"
     "｜手繪 SVG 圖表"),
]


def build(slug):
    """產生一張圖：<slug>.svg + _work 底下的量測 HTML；回傳 Svg。"""
    os.makedirs(MEASURE, exist_ok=True)
    for s, _n, _i, w, h, title, sub, fn, _cap in FIGS:
        if s == slug:
            svg = Svg(w, h, "%s｜%s" % (title, sub), title, sub)
            fn(svg)
            out = os.path.join(HERE, slug + ".svg")
            svg.save(out, os.path.join(MEASURE, "_m_%s.html" % slug))
            bad = svg.check()
            if bad:
                print("COLLISION in %s: %d" % (slug, len(bad)))
                for b in bad:
                    print("   ", b)
            else:
                print("OK %s -> %s" % (slug, out))
            return svg
    raise KeyError(slug)


def theme_fix(fig):
    """Fluid 主題的 main.css 有 `.markdown-body figcaption:not(.image-caption){display:none}`，
    圖說必須帶 class="image-caption"，否則整段被隱藏（同 embed_wm.py）。"""
    return fig.replace('<figcaption style="',
                       '<figcaption class="image-caption" '
                       'style="opacity:1;margin-bottom:0;', 1)


def embed(text, marker, block):
    """把 marker 位置換成 block；已經嵌過就就地更新（幂等）。"""
    start = text.find("<!-- %s -->" % marker)
    if start < 0:
        raise SystemExit("找不到錨點 <!-- %s -->" % marker)
    end_tag = "<!-- /%s -->" % marker
    end = text.find(end_tag, start)
    if end >= 0:                       # 舊的 figure 區塊
        return text[:start] + block + text[end + len(end_tag):]
    line_end = text.find("\n", start)  # 單行佔位符
    return text[:start] + block + text[line_end:]


def main():
    for slug, _n, _i, _w, _h, _t, _s, _fn, _c in FIGS:
        build(slug)
    body = os.path.join(WORK, "body.md")
    if not os.path.exists(body):
        print("\n（沒有 %s，跳過嵌入）" % body)
        return
    text = io.open(body, encoding="utf-8", newline="").read()
    for slug, _n, idx, _w, _h, _t, _s, _fn, cap in FIGS:
        block = theme_fix(build(slug).figure(cap, "FIG%d" % idx))
        text = embed(text, "FIG%d" % idx, block)
    io.open(body, "w", encoding="utf-8", newline="").write(text)
    print("\n已嵌入 %d 張圖 → %s" % (len(FIGS), body))


if __name__ == "__main__":
    main()