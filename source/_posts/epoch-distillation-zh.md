---
title: 131 個模型的文風指紋：Epoch AI 怎麼用「像不像」追蒸餾
date: 2026-12-30 20:00:00
categories:
  - AI 研究札記
tags:
  - 蒸餾
  - distillation
  - Epoch AI
  - 模型相似度
  - 黃仁勳
  - 聽證會
  - Kimi
  - GLM
  - DeepSeek
index_img: /img/covers/epoch-distillation-zh.png
banner_img: /img/covers/epoch-distillation-zh.png
---


> 一句話：<strong>如果一個模型偷偷用別家的輸出來訓練，它的「文風」會留下指紋；Epoch AI 用 131 個模型、四種題材量了這道指紋——但它只敢說「相似」，不敢說「蒸餾」。</strong><br />
> 2026 年 12 月 18 日，Epoch AI 發表《Evidence of distillation in AI models' outputs》：替 131 個模型各訓練一個小小的「類比語言模型」，再交叉比對誰寫得像誰。<br />
> 結論分兩層：OpenAI、Anthropic、Google DeepMind 與 ByteDance 的模型<strong>通常最像自家前代</strong>；Kimi K3 與 GLM-5.3 <strong>最像 Anthropic 的 Claude Fable 5</strong>。<br />
> 這是「蒸餾的跡象」，不是「蒸餾的證明」——Epoch 在 key findings 就自己寫明：方法無法確認成因。<br />
> 本篇五張圖表全部是手繪內嵌 SVG；數字以一手來源為主，凡是二手整理都會標明。

## 這篇在回答什麼

<strong>蒸餾（distillation）</strong>是用一個強模型的「輸出」當訓練資料，去訓練另一個模型。同一家的話，這是省算力的正當手段；拿的是別家的輸出，就變成「未經授權地偷老師」。

這件事在 2026 年已經吵到國會。12 月 3 日，NVIDIA 執行長黃仁勳在美國參議院銀行委員會的聽證會上，被參議員 Andy Kim（民主黨，新澤西州）問：「你認為中國是否正在對美國的人工智慧模型和公司進行工業規模的人工智慧蒸餾？」他答的第一句是：<strong>「我認為幾乎每家模型公司都會進行某種形式的蒸餾。」</strong>

議員接著拿 Claude 那批「2.4 萬個欺詐帳戶、超過 1.6 億次互動」追問，他回答不熟悉這件事，「這些問題大概應該問 Anthropic」。

黃仁勳講的是「我認為」，那是判斷，不是證據。真正的難題是：訓練資料不對外公開，<strong>外人要怎麼知道誰蒸餾了誰？</strong>

Epoch AI 的答案：不看訓練資料，看「寫出來的樣子」。

## 1. 文風為什麼會留下指紋

模型的<strong>能力</strong>跟它的<strong>文風</strong>是兩件事。長期吃同一個老師的輸出，學生會連帶繼承老師的句子長度、段落節奏、開頭收尾的套路、轉折語——這些是最難洗掉的殘留物。

但同一件事也有另一面：就算完全沒有蒸餾，只要兩家模型讀過同一批公開資料、被人類用相似的偏好排序訓練過，文風一樣會趨同。所以「像」天生是雙向的證據——可以指向偷，也可以指向環境相同。

<!-- FIG1 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 430" role="img" aria-label="圖 1：蒸餾與非蒸餾：兩條都會造成文風相似的路 (fig1)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="428.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩條路都會走到「文風相似」</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">蒸餾只是其中一條；共同的公開資料與相似的偏好訓練是另一條</text>
<rect x="48" y="108" width="430" height="214" rx="12" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="68" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">路徑 A：真的有蒸餾</text>
<rect x="64" y="178" width="106" height="56" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="117.0" y="210.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">老師模型</text>
<rect x="194" y="178" width="106" height="56" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="247.0" y="210.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">輸出文字</text>
<rect x="324" y="178" width="106" height="56" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="377.0" y="210.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">學生模型</text>
<path d="M 172 206 L 190 206" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 302 206 L 320 206" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="64" y="264" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">學生學到老師的句長、段落結構、轉折語</text>
<text x="64" y="288" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這是最難洗掉的殘留物</text>
<rect x="502" y="108" width="430" height="214" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="522" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">路徑 B：沒有蒸餾，也會像</text>
<rect x="522" y="168" width="390" height="46" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="717.0" y="195.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一批公開資料 ＋ 相似的偏好訓練</text>
<rect x="522" y="232" width="170" height="52" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="607.0" y="262.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">模型甲</text>
<rect x="742" y="232" width="170" height="52" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="827.0" y="262.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">模型乙</text>
<path d="M 607 216 L 607 230" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 827 216 L 827 230" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="522" y="302" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">環境一樣，文風也會被磨到很像</text>
<text x="48" y="366" font-size="14.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩條路都通向「文風相似」→ 所以相似度是線索，不是判決</text>
<text x="48" y="396" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Epoch 把跨實驗室「異常高」的相似度當成 potential distillation 的訊號，並明說方法無法確認成因。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：文風相似有兩個來源。左邊是刻意蒸餾（拿別人的輸出來訓練），右邊是環境相同（同一批公開資料、相似的偏好訓練）。所以「像」只能當線索，不能直接判定誰抄了誰。</figcaption>
</figure>
<!-- /FIG1 -->

## 2. 方法：把「像不像」變成一個數字

Epoch 的做法分四步（圖 2）：

1. <strong>材料</strong>：131 個模型，四個題材的長文輸出——法律（分析美國最高法院判決的法學院式文章）、科學（向一般讀者解釋一個發現）、小說、Python（一支能跑的 CLI 程式）。
2. <strong>每個模型一個 ALM</strong>（analog language model）：一個只學「這個模型怎麼寫」的小模型。
3. <strong>交叉預測</strong>：拿 A 的 ALM 去猜 B 寫的文字；猜得越準，A、B 的文風越接近。
4. <strong>校正</strong>：扣掉兩件事——「這個 ALM 本來就很會猜字」與「這個模型的文字本來就好猜」。剩下的才是風格上的相似。

方向（誰先誰後）則只靠<strong>發布日期</strong>推斷。

<!-- FIG2 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 512" role="img" aria-label="圖 2：Epoch AI 的類比語言模型方法管線 (fig2)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="510.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">把「像不像」變成一個可以算的數字</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">關鍵不是比答案對不對，而是比「同一個題材，兩個模型會怎麼寫」</text>
<rect x="48" y="116" width="884" height="66" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="490.0" y="147.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 材料：131 個模型 × 4 類題材的長文輸出</text>
<text x="490.0" y="169.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">法律（分析美國最高法院判決）、科學（向一般讀者解釋一個發現）、小說、Python（整支 CLI 程式）</text>
<path d="M 490 184 L 490 208" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="48" y="212" width="272" height="90" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="184.0" y="255.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② 每個模型一個 ALM</text>
<text x="184.0" y="277.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">小模型，只學「這個模型怎麼寫」</text>
<path d="M 322 257 L 342 257" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="346" y="212" width="272" height="90" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="482.0" y="255.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">③ 交叉預測</text>
<text x="482.0" y="277.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">拿 A 的 ALM 去猜 B 寫的文字</text>
<path d="M 620 257 L 640 257" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="644" y="212" width="288" height="90" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="788.0" y="255.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">④ 校正</text>
<text x="788.0" y="277.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">扣掉 ALM 的本事與文字好猜的程度</text>
<path d="M 788 304 L 788 332" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="48" y="336" width="884" height="72" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="490.0" y="370.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">⑤ 相似度分數　/　⑥ 候選方向</text>
<text x="490.0" y="392.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">分數越高＝文風越像；方向只靠發布日期：早於對方至少 30 天，才算「可能的老師」</text>
<text x="48" y="448" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">校正為什麼重要：不扣的話，「很會猜字的 ALM」與「本來就好猜的文字」會讓每一對都像。</text>
<text x="48" y="476" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">結果是 131 個模型的成對相似度，公開在 Model Similarity explorer，任何人都能回去查某一對的原始數值。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：每個模型先訓練一個小小的類比語言模型（ALM），再互相交叉預測；預測得準表示兩者文風接近，但要先扣掉「ALM 本來就很會猜」與「文字本來就好猜」兩個雜訊。方向只用發布日期推斷。</figcaption>
</figure>
<!-- /FIG2 -->

| 這個方法抓得到 | 這個方法抓不到 |
|---|---|
| 兩個模型在文風上的統計相似度 | 是否真的有蒸餾 |
| 「跨實驗室相似度異常高」這個訊號 | 相似的原因（蒸餾？巧合？共同資料？偏好訓練？） |
| 由發布日期推的候選方向 | 能力有沒有被轉移、轉移了多少 |

## 3. 結果：誰像誰

<!-- FIG3 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 736" role="img" aria-label="圖 3：誰像誰：各模型最像的對象（定性矩陣） (fig3)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="734.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">誰像誰：只有被點名的關係才上色</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">列＝模型，欄＝最像那一欄的實驗室；本圖是定性整理，不是相似度數值</text>
<text x="268" y="136" font-size="12.5" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">自家前代</text>
<text x="388" y="136" font-size="12.5" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Anthropic</text>
<text x="488" y="136" font-size="12.5" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OpenAI</text>
<text x="590" y="136" font-size="12.5" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Moonshot</text>
<text x="694" y="136" font-size="12.5" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DeepSeek</text>
<text x="790" y="136" font-size="12.5" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Zhipu</text>
<rect x="48" y="152" width="884" height="42" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1"/>
<text x="66" y="179" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OpenAI 前沿模型</text>
<circle cx="268" cy="173" r="7" fill="#2dd4bf"/>
<path d="M 383 173 L 393 173" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 483 173 L 493 173" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 585 173 L 595 173" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 689 173 L 699 173" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 785 173 L 795 173" fill="none" stroke="#3d4652" stroke-width="2"/>
<rect x="48" y="200" width="884" height="42" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1"/>
<text x="66" y="227" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Anthropic 前沿模型</text>
<circle cx="268" cy="221" r="7" fill="#2dd4bf"/>
<path d="M 383 221 L 393 221" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 483 221 L 493 221" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 585 221 L 595 221" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 689 221 L 699 221" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 785 221 L 795 221" fill="none" stroke="#3d4652" stroke-width="2"/>
<rect x="48" y="248" width="884" height="42" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1"/>
<text x="66" y="275" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Google DeepMind 前沿模型</text>
<circle cx="268" cy="269" r="7" fill="#2dd4bf"/>
<path d="M 383 269 L 393 269" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 483 269 L 493 269" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 585 269 L 595 269" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 689 269 L 699 269" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 785 269 L 795 269" fill="none" stroke="#3d4652" stroke-width="2"/>
<rect x="48" y="296" width="884" height="42" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1"/>
<text x="66" y="323" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">ByteDance（字節）</text>
<circle cx="268" cy="317" r="7" fill="#2dd4bf"/>
<path d="M 383 317 L 393 317" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 483 317 L 493 317" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 585 317 L 595 317" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 689 317 L 699 317" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 785 317 L 795 317" fill="none" stroke="#3d4652" stroke-width="2"/>
<rect x="48" y="344" width="884" height="42" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1"/>
<text x="66" y="371" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Kimi K3（Moonshot）</text>
<path d="M 263 365 L 273 365" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="388" cy="365" r="7" fill="#2dd4bf"/>
<path d="M 483 365 L 493 365" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 585 365 L 595 365" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 689 365 L 699 365" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 785 365 L 795 365" fill="none" stroke="#3d4652" stroke-width="2"/>
<rect x="48" y="392" width="884" height="42" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1"/>
<text x="66" y="419" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">GLM-5.3（Zhipu）</text>
<path d="M 263 413 L 273 413" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="388" cy="413" r="7" fill="#2dd4bf"/>
<path d="M 483 413 L 493 413" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 585 413 L 595 413" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 689 413 L 699 413" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 785 413 L 795 413" fill="none" stroke="#3d4652" stroke-width="2"/>
<rect x="48" y="440" width="884" height="42" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1"/>
<text x="66" y="467" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DeepSeek-V4-Pro</text>
<path d="M 263 461 L 273 461" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="388" cy="461" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="388" cy="461" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<circle cx="488" cy="461" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="488" cy="461" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<circle cx="590" cy="461" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="590" cy="461" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<path d="M 689 461 L 699 461" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="790" cy="461" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="790" cy="461" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<rect x="48" y="488" width="884" height="42" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1"/>
<text x="66" y="515" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Mistral Large 4</text>
<path d="M 261 502 L 275 516 M 261 516 L 275 502" fill="none" stroke="#f472b6" stroke-width="2" stroke-linecap="round"/>
<circle cx="388" cy="509" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="388" cy="509" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<path d="M 483 509 L 493 509" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="590" cy="509" r="7" fill="#2dd4bf"/>
<path d="M 689 509 L 699 509" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="790" cy="509" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="790" cy="509" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<rect x="48" y="536" width="884" height="42" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1"/>
<text x="66" y="563" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Thinking Machines Inkling</text>
<path d="M 263 557 L 273 557" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 383 557 L 393 557" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 483 557 L 493 557" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="590" cy="557" r="7" fill="#2dd4bf"/>
<path d="M 689 557 L 699 557" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 785 557 L 795 557" fill="none" stroke="#3d4652" stroke-width="2"/>
<rect x="48" y="584" width="884" height="42" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1"/>
<text x="66" y="611" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Reflection AI Beam 1.0</text>
<path d="M 263 605 L 273 605" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 383 605 L 393 605" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 483 605 L 493 605" fill="none" stroke="#3d4652" stroke-width="2"/>
<path d="M 585 605 L 595 605" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="694" cy="605" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="694" cy="605" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<path d="M 785 605 L 795 605" fill="none" stroke="#3d4652" stroke-width="2"/>
<circle cx="60" cy="660" r="7" fill="#2dd4bf"/>
<text x="76" y="665" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">強烈相似（原文點名）</text>
<circle cx="230" cy="660" r="7" fill="#fbbf24" opacity="0.35"/>
<circle cx="230" cy="660" r="7" fill="none" stroke="#fbbf24" stroke-width="1.6" opacity="0.35"/>
<text x="246" y="665" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">只在部分題材相似</text>
<path d="M 367 653 L 381 667 M 367 667 L 381 653" fill="none" stroke="#f472b6" stroke-width="2" stroke-linecap="round"/>
<text x="390" y="665" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">與自家前代明顯不同</text>
<path d="M 526 660 L 536 660" fill="none" stroke="#3d4652" stroke-width="2"/>
<text x="547" y="665" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原文未提及</text>
<text x="48" y="702" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">註：DeepSeek-V4-Pro 一列的「部分」＝原文說它依題材像不同實驗室的頂尖模型，但未逐題公布配哪一家。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：把自家前代當對照組。三大美國前沿與 ByteDance 的模型最像自家前代；Kimi K3 與 GLM-5.3 最像 Anthropic 的 Claude Fable 5；Mistral Large 4 反而與自家前代明顯不同。</figcaption>
</figure>
<!-- /FIG3 -->

### 3.1 三大美國前沿：最像自家前代

原文 key findings 的第一句是：<strong>「許多實驗室的模型最像自家前代；這是 OpenAI、Anthropic、Google DeepMind 與 ByteDance 的典型模式。」</strong>注意用字：<em>typical pattern</em>，是「通常」，不是「絕對」，也不是「證明這三家沒有參考別人」。

### 3.2 ByteDance：只像自己

ByteDance 的模型彼此相似、不像其他實驗室。據 AI Seeker 對報告的整理，Epoch 亦提到 ByteDance 以不蒸餾聞名、數據與這個名聲一致——這叫「與說法一致」，仍不算證明。

### 3.3 中國幾家（不是全部）：Kimi K3、GLM-5.3 最像 Claude Fable 5

原文點名的是 Kimi K3 與 GLM-5.3 對 Claude Fable 5 的強烈相似。DeepSeek-V4-Pro 則是「依題材像不同實驗室的頂尖模型」——沒有單一老師，詳見第 4 節。

### 3.4 美國二線：相似度指向中國模型

| 模型 | 最像誰 | 備註 |
|---|---|---|
| Thinking Machines Inkling（2026-07） | K3 之前的 Kimi 系列 | 寫作題材 |
| Reflection AI Beam 1.0 | DeepSeek-V4.1-Flash | 只在法律與科學文章；小說、程式無單一近似 |

（這兩條由 Deep Tech Post 對報告的整理補上。）

### 3.5 Mistral Large 4：與自家前代斷裂

Mistral Large 4（2026 年 10 月）與自家 Medium 3.5（2026 年 4 月）及更早版本明顯不同：散文像 K3 之前的 Kimi，程式像近期的 Claude、Kimi 與 GLM。所以「Mistral 參考美國前沿 + 中國」這種寫法太粗——它分題材。

| 常見說法 | 原文實際寫什麼 | 可以這樣引用嗎 |
|---|---|---|
| 三大前沿「完全沒有參考別人」 | 通常最像自家前代（typical pattern） | 不可以，要加「通常」 |
| 「證實」中國模型蒸餾美國模型 | 高相似度是 potential distillation 的<em>訊號</em>，方法無法確認成因 | 不可以，要寫「跡象」 |
| 字節跳動「被證明沒蒸餾」 | 模型只像自己，與不蒸餾的名聲一致 | 只寫「與說法一致」 |
| 中國模型「都」蒸餾三大 | 點名的是 Kimi K3、GLM-5.3；DeepSeek 依題材 | 要寫「幾家」 |

## 4. 換一個題材，就換一個「老師」

<!-- FIG4 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 500" role="img" aria-label="圖 4：同一個模型在不同題材可以有不同答案 (fig4)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="498.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">換一個題材，可能就換一個「最像的對象」</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這四列是原文（與 Deep Tech Post 對原文的整理）明確點名的跨實驗室關係</text>
<rect x="48" y="112" width="434" height="152" rx="12" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="68" y="148" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DeepSeek-V4-Pro</text>
<text x="68" y="182" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">依題材像不同實驗室的頂尖模型</text>
<text x="68" y="206" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原文沒有逐題公布是配哪一家</text>
<text x="68" y="230" font-size="12.8" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 沒有單一「老師」</text>
<rect x="498" y="112" width="434" height="152" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="518" y="148" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Reflection AI Beam 1.0</text>
<text x="518" y="182" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">法律、科學 → DeepSeek-V4.1-Flash</text>
<text x="518" y="206" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">小說、程式 → 沒有單一近似</text>
<text x="518" y="230" font-size="12.8" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 只有一半題材像</text>
<rect x="48" y="284" width="434" height="152" rx="12" fill="#161b22" stroke="#c084fc66" stroke-width="1.5"/>
<text x="68" y="320" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Mistral Large 4（2026-10）</text>
<text x="68" y="354" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">散文（法律、科學、小說）→ K3 之前的 Kimi</text>
<text x="68" y="378" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">程式 → 近期 Claude、Kimi、GLM</text>
<text x="68" y="402" font-size="12.8" fill="#c084fc" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 與自家 Medium 3.5（2026-04）明顯不同</text>
<rect x="498" y="284" width="434" height="152" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="518" y="320" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Thinking Machines Inkling（2026-07）</text>
<text x="518" y="354" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">寫作題材 → K3 之前的 Kimi 系列</text>
<text x="518" y="378" font-size="12.8" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">程式題材 → 原文未點名</text>
<text x="518" y="402" font-size="12.8" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 只有寫作題材被點名</text>
<text x="48" y="476" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以「像誰」要跟著題材講：把一整個模型說成「蒸餾了某一家」，在數據上講不通。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：DeepSeek-V4-Pro 依題材像不同實驗室；Reflection AI 的 Beam 1.0 只在法律與科學像 DeepSeek-V4.1-Flash；Mistral Large 4 散文像 K3 之前的 Kimi、程式像近期 Claude、Kimi、GLM。</figcaption>
</figure>
<!-- /FIG4 -->

這張圖把四列明講：DeepSeek-V4-Pro 依題材像不同實驗室；Reflection AI 的 Beam 1.0 只有法律與科學像 DeepSeek-V4.1-Flash；Mistral Large 4 散文像早期 Kimi、程式像近期 Claude／Kimi／GLM；Thinking Machines 的 Inkling 只在寫作題材被點名。

換言之，同一個模型在不同題材可以有不同「最像的對象」——這正是為什麼「把一整個模型說成蒸餾了某一家」在數據上講不通。

## 5. 從「像」到「抄」：三道關卡

<!-- FIG5 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 384" role="img" aria-label="圖 5：從相似度走到蒸餾結論的三道關卡 (fig5)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="382.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">從「像」到「抄」：中間卡著三道關卡</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每一道都是 Epoch 自己在報告裡寫下的限制</text>
<rect x="48" y="110" width="280" height="190" rx="12" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="68" y="146" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">關卡 1｜成因</text>
<text x="68" y="172" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">相似度高，可能是蒸餾，</text>
<text x="68" y="196" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">也可能是巧合、共同資料</text>
<text x="68" y="220" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">或相同的偏好訓練。</text>
<text x="68" y="244" font-size="12.5" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原文：cannot confirm</text>
<text x="68" y="268" font-size="12.5" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">that distillation is the cause</text>
<rect x="350" y="110" width="280" height="190" rx="12" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="370" y="146" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">關卡 2｜方向</text>
<text x="370" y="172" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒有訓練資料，只能靠</text>
<text x="370" y="196" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">發布日期推方向：</text>
<text x="370" y="220" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">早於對方 &gt;= 30 天，</text>
<text x="370" y="244" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">才算「可能的老師」。</text>
<text x="370" y="268" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">先後順序是推定的。</text>
<path d="M 330 205 L 346 205" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="652" y="110" width="280" height="190" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="672" y="146" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">關卡 3｜能力</text>
<text x="672" y="172" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">文風像，不等於能力像。</text>
<text x="672" y="196" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原文：writing patterns do</text>
<text x="672" y="220" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">not necessarily indicate</text>
<text x="672" y="244" font-size="12.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">similar capabilities.</text>
<text x="672" y="268" font-size="12.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以也不能說能力被搬走。</text>
<path d="M 632 205 L 648 205" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="48" y="340" font-size="14.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">結論：這份報告停在「potential」——可以當風險訊號，不能寫成判決書。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 5：Epoch 自己列出的三道限制：方法無法確認成因、方向只靠發布日期推斷、文風相似不代表能力相似。三段合起來，就是為什麼全文只敢說「蒸餾的跡象」。</figcaption>
</figure>
<!-- /FIG5 -->

三段原文都寫在報告裡，不是我的補充：

1. <strong>成因</strong>：高相似度只是 potential distillation 的訊號，方法不能確認成因。
2. <strong>方向</strong>：沒有訓練資料，「誰先誰後」只能靠發布日期推定。
3. <strong>能力</strong>：writing patterns 相似，不代表 capabilities 相似。

所以這份報告停在「potential」。這不是客氣話，是它的設計：它的產出是一張<strong>可查的表</strong>，不是一份判決。

## 6. 原文沒說、但我覺得更重要的 6 件事

1. <strong>缺一組「正對照」</strong>。要說「這個相似度＝蒸餾」，最起碼要拿一組已知是蒸餾的模型對（例如同一家自己發布的蒸餾小模型）當對照組。若連已知的蒸餾對都到不了「異常高」的門檻，門檻本身就值得再談。Epoch 把「蒸餾如何影響能力」列為下一階段研究，說明這條線還沒接上。
2. <strong>「像自己」不等於健康</strong>。同實驗室前後代很像，可以是技術累積，也可以是後訓練資料與配方沒換過。對買家來說，這只說明它沒有換老師，不說明它變強了。
3. <strong>題材效應沒有被排除</strong>。同一個 DeepSeek-V4-Pro 依題材像不同實驗室：要嘛它有好幾個老師，要嘛這把尺量到的是「題材自己的文體」而不是血緣。Substack 下方的讀者留言也正是這個質疑：共同的公開資料與共同偏好訓練，不用偷任何一個 token 也能造出相似。
4. <strong>二手整理會加料</strong>。AI Seeker 的報導多了一條「MiniMax M3.1 Flash 接近 GPT-5.6」，這條不在 Epoch 的 key findings；要引用請先回 Model Similarity explorer 找原始數值。
5. <strong>政治會跑在論文前面</strong>。Deep Tech Post 提到一家獨立 fact-check 站，把「Epoch 證明了中國實驗室蒸餾美國前沿模型」這類說法評為 HALF-TRUE。轉述這份報告時把 caveat 一起搬走，否則等於幫它改了結論。
6. <strong>聽證會那句話要連上下文一起引</strong>。黃仁勳說的是「我認為」，「其中最優秀的——」還沒講完就被議員打斷；被追問 Claude 的 2.4 萬個帳戶時，他答不熟悉、要問 Anthropic。把「幾乎每家都會蒸餾」單獨抽出來當證據，兩邊都在做。

## 7. 我的實務結論

- <strong>當判決書用：不行。</strong>報告自己的措辭就是「訊號」。
- <strong>當風險訊號用：可以。</strong>如果你要加第二家供應商，而它的文風高度像你正在用的第一家，你的「備援」可能只是在備援同一個盲點——這點正好是 Substack 讀者提到的企業用途。
- <strong>自己測一次</strong>：挑兩類題材、同一組題目各問一次，至少能回答「換題材還像不像」。這一步不必 131 個模型也做得到。
- <strong>最值錢的是 explorer，不是結論</strong>：131 個模型的成對相似度公開、可重算、可反駁。這比「實驗室指控實驗室」強的地方，全在這裡。

## 8. 原文與延伸

| 項目 | 內容 | 我在 2026-12-30 的查證方式 |
|---|---|---|
| [Epoch AI 報告](https://epoch.ai/publications/evidence-of-distillation) | Evidence of distillation in AI models' outputs（2026-12-18） | 直接讀原文（key findings、方法、結論） |
| [Epoch 摘要版](https://epochai.substack.com/p/evidence-of-distillation-in-ai-models) | Gradient Updates 電子報 | 直接讀；下方讀者留言另見「題材效應」質疑 |
| Model Similarity explorer | 131 個模型的成對相似度 | 原文內有連結；本文未逐對核對數值 |
| [聽證會逐字稿](https://www.techpolicy.press/transcript-of-nvidia-ceo-jensen-huangs-testimony-before-the-senate-banking-committee/) | TechPolicy.Press，2026-12-03 | 自動轉錄，可能有誤，引用前對官方視頻 |
| [中譯全文（下篇）](https://blog.eimoon.com/p/huang-senate-hearing-transcript-part-2/) | 月球基地，含 Andy Kim 那段問答 | 逐字稿的中譯 |
| [Deep Tech Post 整理](https://deeptechpost.com/story/epoch-ai-131-model-output-similarity-distillation-study) | 題材題數、ALM 參數、30 天門檻、Mistral／Reflection／Inkling 細節 | 二手，本文標明 |
| [AI Seeker 整理](https://aiseeker.dev/en/models/epoch-ai-131-model-output-similarity-distillation/) | 字節「不蒸餾」名聲、MiniMax M3.1 Flash | 二手，本文標明 |

> <strong>查證說明</strong>：本篇於 2026-12-30 直接讀 Epoch 報告、Substack 摘要與聽證會逐字稿（含中譯）。<br />
> 三項細節屬二手整理、我未在 Epoch 主文核到：每個題材的題數（20／20／20／10）、ALM 的參數量（共用核心 3–11M、每個模型約 1M）、方向判定的 30 天門檻。<br />
> 圖 3、圖 4 是定性繪製（只有被點名的關係才上色），不是相似度數值重算；要數值請用 explorer。<br />

> <strong>封面與圖表</strong>：封面已換成 Qwen-Image 2.1 的無文字意境圖（seed 7302：兩條指紋波紋在放大鏡下交疊）。<br />
> 五張圖表都是手繪內嵌 SVG——含中文標籤的圖表交給 AI 生圖只會爛成方塊。
