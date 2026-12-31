# -*- coding: utf-8 -*-
"""asmevo-amd-binary-kernel-zh（_posts 文章）：AMD AsmEvo 導讀的 6 張內嵌 SVG 圖表。

  圖 1  asmevo-asm-landscape    編譯完之後還剩什麼可改（K0 是唯一能碰的格子）
  圖 2  asmevo-loop             五步流程 ＋ 確定性閘門（回饋迴路）
  圖 3  asmevo-commit-rate      137.8 次嘗試 → 5.1% → 7.0 次提交
  圖 4  asmevo-kernelbench      KernelBench L1/L2/合計：幾何平均 vs 最大值
  圖 5  asmevo-production       8 個生產核心的個別加速（三個只快一點點）
  圖 6  asmevo-open-questions   這篇沒有回答的四件事

這篇是 source/_posts/ 的一般文章，所以嵌入走本檔的 embed()（同 gen_bigsleep.py），
不用 tools/diagrams/embed_figs.py（後者只給 source/<note>/ 筆記）。

用法：
    python gen_asmevo.py            # 產生 SVG + 量測 HTML + 嵌入 body.md
House style 一律走 svglib.py；標籤一律真正的 <text>，量過才抓得出來。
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
WORK = os.path.join(REPO, "_covergen", "asmevo-amd-binary-kernel-zh")


# ---------------------------------------------------------------- 圖 1
def fig_landscape(s):
    """編譯完之後，AsmEvo 只有一格能碰。"""
    stages = [
        (48, "blue", "你的想法", "Python / PyTorch"),
        (220, "blue", "原始碼", "Triton / HIP / CUDA"),
        (392, "blue", "編譯器", "lowering 與排程"),
        (564, "teal", "二進位 K0", "AMDGPU code object"),
        (736, "gray", "GPU 執行", "只認這個檔"),
    ]
    for x, col, label, detail in stages:
        s.box(x, 132, 150, 84, label, detail, stage=col)
    for x in (198, 370, 542, 714):
        s.arrow(x + 2, 174, x + 20, 174)

    # 原始碼在這裡斷掉
    s.p.append('<path d="M 553 118 L 553 232" fill="none" stroke="%s" '
               'stroke-width="2" stroke-dasharray="7 5"/>' % C["rose"])
    s.text(553, 108, "原始碼在這裡斷掉", 12, C["rose"], "700", "middle")

    s.rect(48, 262, 398, 150, fill=CARD2, stroke=C["blue"] + "66", rx=12)
    s.text(68, 296, "有原始碼的世界", 15.5, C["blue"], "700")
    for i, b in enumerate(["LLM 直接重寫 kernel", "autotuner 掃參數",
                           "前提：原始碼 ＋ 參考實作", "改完要重新編譯整個專案"]):
        s.text(68, 328 + i * 26, b, 12.5, TXT)

    s.rect(454, 262, 398, 150, fill=CARD2, stroke=C["teal"] + "66", rx=12)
    s.text(474, 296, "AsmEvo 的世界", 15.5, C["teal"], "700")
    for i, b in enumerate(["手上只有已編譯的 K0", "反推組語 → 改 → 重組回二進位",
                           "K0 自己就是行為基準", "不碰原始碼，也不重建專案"]):
        s.text(474, 328 + i * 26, b, 12.5, TXT)

    s.text(48, 442, "傳統工具假設你有原始碼；AsmEvo 假設你只有一個檔——而且它能證明自己沒改壞。",
           13, MUT)


# ---------------------------------------------------------------- 圖 2
def fig_loop(s):
    """五步 ＋ 確定性閘門 ＋ 回饋迴路。"""
    cards = [
        ("teal", "還原", ["反推可重組組語", "先驗 round-trip", "組不起來就停"]),
        ("blue", "找熱點", ["硬體計數器", "指令取樣", "只挑最卡的窗口"]),
        ("violet", "提議", ["代理改一小段", "wait counter", "排程、cache hint"]),
        ("amber", "重建", ["保住 ABI", "metadata 同步", "保險：原地 patch"]),
        ("green", "閘門", ["靜態一致", "功能等價", "才輪到計時"]),
    ]
    xs = [48, 220, 392, 564, 736]
    for i, ((col, name, bullets), x) in enumerate(zip(cards, xs)):
        s.rect(x, 126, 150, 132, fill=CARD2, stroke=C[col] + "66", rx=12)
        s.badge(x + 22, 148, str(i + 1), C[col], r=13, size=13)
        s.text(x + 42, 153, name, 14.5, C[col], "700")
        for j, b in enumerate(bullets):
            s.text(x + 14, 188 + j * 24, b, 12, TXT)
    for x in (200, 372, 544, 716):
        s.arrow(x + 2, 192, x + 20, 192)

    # 回饋迴路：閘門 → 提議
    s.line(811, 258, 811, 288, "#7d8590", 2)
    s.line(811, 288, 467, 288, "#7d8590", 2)
    s.arrow(467, 288, 467, 261, "#7d8590", 2)
    s.text(639, 312, "沒過關的候選 → 變成回饋，回到第 3 步", 12.5, MUT, "normal", "middle")

    s.rect(48, 344, 838, 176, fill=CARD, stroke=C["green"] + "44", rx=12)
    s.text(72, 376, "閘門檢查的順序（論文的 Algorithm 1）", 15, C["green"], "700")
    rows = [
        ("組得起來嗎？", "assembles", "asm_invalid"),
        ("ABI 與資源宣告還一致嗎？", "StaticConsistent", "abi_invalid"),
        ("每個測試輸入的輸出都相同嗎？", "eq", "divergent"),
        ("真的變快了嗎？", "Eq. 2 的門檻", "insufficient speedup"),
    ]
    for i, (ask, fn, tag) in enumerate(rows):
        y = 410 + i * 30
        s.badge(92, y - 5, str(i + 1), C["green"], r=11, size=12)
        s.text(114, y, ask, 13, TXT)
        s.text(420, y, fn, 12.5, C["blue"])
        s.text(700, y, "否則 → " + tag, 12.5, MUT)



# ---------------------------------------------------------------- 圖 3
def fig_commit_rate(s):
    """137.8 次嘗試 → 5.1% → 7.0 次提交。"""
    s.legend([("teal", "候選改寫（送進閘門）"), ("green", "通過驗證的提交")],
             112, x=48, step=270)
    X0, SCALE = 200, 520.0 / 156.4          # 最長條 = Level 2 的 156.4 次
    groups = [
        (132, "全部 30 個核心", 137.8, 7.0, "5.1%"),
        (232, "KernelBench L1", 119.3, 7.2, "6.0%"),
        (332, "KernelBench L2", 156.4, 6.8, "4.3%"),
    ]
    for y, label, att, com, pct in groups:
        s.text(48, y + 14, label, 13.5, TXT, "700")
        s.rect(X0, y, att * SCALE, 26, fill=CARD2, stroke=C["teal"] + "66", rx=6)
        s.rect(X0, y + 34, com * SCALE, 26, fill=CARD2, stroke=C["green"] + "88", rx=6)
        s.text(886, y + 17, "%.1f 次嘗試" % att, 13, MUT, anchor="end")
        s.text(886, y + 51, "%.1f 次提交 = %s" % (com, pct), 13, C["green"], "700", "end")

    s.rect(48, 412, 838, 68, fill=CARD, stroke=C["amber"] + "44", rx=12)
    s.text(72, 442, "5.1% 的意思：大約 20 個想法裡，19 個會被丟掉。", 14.5, C["amber"], "700")
    s.text(72, 468, "丟掉的不是白費——它們變成結構化回饋與記憶；但這確實是算力換來的。",
           12.5, MUT)


# ---------------------------------------------------------------- 圖 4
def fig_kernelbench(s):
    """幾何平均 vs 該組最大值（同一條 1.00× 基線）。"""
    s.legend([("teal", "幾何平均"), ("amber", "該組最大值")], 118, x=48, step=230)
    X0, PER = 200, 200.0                     # 1.00× 在 x=200，每 1 倍 200px
    rows = [(140, "Level 1", "15／15 個改善", 1.56, 3.88),
            (194, "Level 2", "14／15 個改善", 1.17, 2.55),
            (248, "合計 30 個", "29／30 個改善", 1.35, 3.88)]
    s.p.append('<path d="M 200 124 L 200 300" fill="none" stroke="#30363d" stroke-width="1.5"/>')
    for gx in (400, 600, 800):
        s.p.append('<path d="M %d 124 L %d 300" fill="none" stroke="#30363d" '
                   'stroke-width="1" stroke-dasharray="4 6"/>' % (gx, gx))
    for y, name, sub, geo, mx in rows:
        s.text(48, y + 15, name, 13.5, TXT, "700")
        s.text(48, y + 37, sub, 11.5, MUT)
        s.rect(X0, y, (geo - 1) * PER, 22, fill=CARD2, stroke=C["teal"] + "77", rx=6)
        s.text(X0 + (geo - 1) * PER + 10, y + 16, "%.2f×" % geo, 12.5, C["teal"], "700")
        s.p.append('<rect x="%s" y="%s" width="%s" height="22" rx="6" fill="none" '
                   'stroke="%s" stroke-width="1.5" stroke-dasharray="6 4"/>'
                   % (X0, y + 26, (mx - 1) * PER, C["amber"]))
        s.text(X0 + (mx - 1) * PER + 10, y + 42, "%.2f×" % mx, 12.5, C["amber"], "700")
    s.line(196, 308, 826, 308, "#30363d", 1.5)
    for t in (1, 2, 3, 4):
        s.text(X0 + (t - 1) * PER, 328, "%d×" % t, 12, MUT, anchor="middle")
    s.text(48, 348, "軸為倍率：1.00× = 未改動的原二進位", 12, MUT, anchor="start")

    s.rect(48, 366, 838, 84, fill=CARD, stroke=C["amber"] + "44", rx=12)
    s.text(72, 396, "基準不是 PyTorch", 14.5, C["amber"], "700")
    s.text(72, 422, "這 30 個 HIP 版本已由 GEAK 式代理 ＋ GPT-5.0 精煉五輪、且全部快於 PyTorch："
                    "1.35 倍是加在已經最佳化的二進位上。", 12.5, TXT)


# ---------------------------------------------------------------- 圖 5
def fig_production(s):
    """8 個生產核心的個別加速——三個幾乎沒動。"""
    X0, PER = 250, 1500.0                    # 1.00× 在 x=250，每 1 倍 1500px
    s.p.append('<path d="M 250 112 L 250 462" fill="none" stroke="#30363d" '
               'stroke-width="1.5" stroke-dasharray="5 5"/>')
    s.text(250, 104, "1.00×（原二進位）", 12, MUT, anchor="middle")

    s.text(48, 122, "AITer（4 個 code object）", 13, C["teal"], "700")
    s.text(886, 122, "家族幾何平均 1.09×", 12.5, MUT, anchor="end")
    s.text(48, 304, "Triton JIT（vLLM / SGLang，4 個 HSACO）", 13, C["blue"], "700")
    s.text(886, 304, "家族幾何平均 1.18×", 12.5, MUT, anchor="end")

    rows = [
        (132, "teal", "fmoe_fp8_blockscale", 1.310),
        (172, "teal", "fmha_hd128_fp8_causal", 1.007),
        (212, "teal", "fmha_hd192x128", 1.025),
        (252, "teal", "fmha_bwd_hd128", 1.049),
        (314, "blue", "gemm_a8w8_blockscale", 1.234),
        (354, "blue", "sglang_fused_moe", 1.025),
        (394, "blue", "fused_moe_kernel", 1.343),
        (434, "blue", "awq_gemm_kernel", 1.133),
    ]
    for y, col, name, val in rows:
        s.text(48, y + 17, name, 11.5, TXT)
        s.rect(X0, y, (val - 1) * PER, 24, fill=CARD2, stroke=C[col] + "77", rx=5)
        s.text(X0 + (val - 1) * PER + 10, y + 17, "%.3f×" % val, 12.5, C[col], "700")

    s.text(48, 486, "資料來源：論文 Table 3（名稱已縮短）。1.007、1.025、1.025 三個核心的增益落在門檻邊緣。",
           12, MUT)


# ---------------------------------------------------------------- 圖 6
def fig_open_questions(s):
    """限制不是免責聲明。"""
    cards = [
        (48, 120, "rose", "不是形式化驗證",
         ["差異測試只證明「測過的輸入」輸出相同", "換一個 shape 就要重新推輸入或抓 dispatch",
          "論文原話：empirical, not formal verification"]),
        (454, 120, "blue", "綁在 CDNA 上",
         ["還原與 metadata 重建照 CDNA 校準", "MI308X、MI300X 都是 CDNA3", "換架構要重新校準"]),
        (48, 258, "amber", "增益看剩餘空間",
         ["編譯器已調得很緊的 kernel 沒什麼可撿", "生產核心有三個只快 0.7%–4.9%"]),
        (454, 258, "violet", "沒有跟 NVIDIA 比",
         ["整篇沒有任何跨廠比較", "不能推論「AMD 追上 CUDA 生態」"]),
    ]
    for i, (x, y, col, title, lines) in enumerate(cards):
        s.rect(x, y, 398, 124, fill=CARD2, stroke=C[col] + "66", rx=12)
        s.badge(x + 24, y + 26, str(i + 1), C[col], r=13, size=13)
        s.text(x + 46, y + 31, title, 14.5, C[col], "700")
        for j, ln in enumerate(lines):
            s.text(x + 20, y + 66 + j * 24, ln, 12.5, TXT)

    s.text(48, 420, "這四件事，決定它離「產線工具」還差多遠。", 13.5, MUT)



FIGS = [
    ("asmevo-asm-landscape", "asmevo-amd-binary-kernel-zh", 1, 900, 470,
     "編譯完之後，還剩什麼可以改",
     "前面四格是傳統工具的地盤；AsmEvo 只站得住「二進位 K0」這一格",
     fig_landscape,
     "圖 1：一般的最佳化工具都站在「有原始碼」的那一側；AsmEvo 的起點是編譯完的 code object——"
     "原始碼在這裡已經斷掉了，唯一能碰的就是那個二進位檔，而它也順理成章變成「行為基準」。"
     "｜手繪 SVG 圖表"),
    ("asmevo-loop", "asmevo-amd-binary-kernel-zh", 2, 900, 540,
     "五步，加上一個守門員",
     "代理負責提想法；過不過關，由確定性的閘門決定",
     fig_loop,
     "圖 2：AsmEvo 的迴圈。前三步是搜尋（還原、找熱點、提議），後兩步是重建與閘門；"
     "沒過關的候選不會被丟掉，而是變成結構化回饋回到第 3 步。"
     "閘門的順序是刻意的：先檢查組不組得起來，再檢查 ABI，接著才是功能等價，最後才准計時。"
     "｜手繪 SVG 圖表"),
    ("asmevo-commit-rate", "asmevo-amd-binary-kernel-zh", 3, 900, 500,
     "137.8 個想法，7.0 個過關",
     "平均每個核心；論文自己公布：只有 5.1% 的候選能成為通過驗證的提交",
     fig_commit_rate,
     "圖 3：論文 Table 2 的平均嘗試與提交次數。長條越長代表想法越多——"
     "但換到的提交（下方那條短條）幾乎一樣少。Level 2 的想法最多（156.4 次），"
     "命中率卻最低（4.3%）。｜手繪 SVG 圖表"),
    ("asmevo-kernelbench", "asmevo-amd-binary-kernel-zh", 4, 900, 474,
     "KernelBench：30 個核心，29 個變快",
     "MI308X；實心長條是幾何平均，虛線框是該組最大值",
     fig_kernelbench,
     "圖 4：論文 Table 2 的加速比。幾何平均（1.56×／1.17×／1.35×）與最大值（3.88×／2.55×）"
     "共用同一條 1.00× 基線，所以看得到「平均值」與「最好的一個」差多遠——"
     "只引 3.88× 會嚴重高估整體。｜手繪 SVG 圖表"),
    ("asmevo-production", "asmevo-amd-binary-kernel-zh", 5, 900, 500,
     "8 個生產核心全部變快——但三個只快了一點",
     "MI300X；1.00× 是未改動的生產二進位",
     fig_production,
     "圖 5：論文 Table 3 的個別加速比。「全部都有改善」是真的，但 1.007×、1.025×、1.025× "
     "三個落在量測門檻邊緣；真正拉高家族平均的是 fmoe_fp8_blockscale（1.310×）與 "
     "vLLM 的 fused_moe_kernel（1.343×）。｜手繪 SVG 圖表"),
    ("asmevo-open-questions", "asmevo-amd-binary-kernel-zh", 6, 900, 440,
     "這篇沒有回答的四件事",
     "限制不是免責聲明，它決定這個結果能推到多遠",
     fig_open_questions,
     "圖 6：論文 Scope and Limitations 一節的四個要點。前三項是方法本身的邊界，"
     "第四項是它沒有做的比較——所以這篇不能拿來論證跨廠生態的排名。｜手繪 SVG 圖表"),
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
