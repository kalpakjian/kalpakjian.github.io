---
title: Optimus 的大腦不在雲端：Musk × LeCun 對話裡的 55 毫秒與語義壓縮
date: 2027-01-02 22:40:00
categories:
  - AI 研究札記
tags:
  - Optimus
  - Tesla
  - Yann LeCun
  - Elon Musk
  - 世界模型
  - JEPA
  - 語義壓縮
  - 具身智慧
  - SVG
  - 導讀
index_img: /img/covers/optimus-brain-musk-lecun-zh.png
banner_img: /img/covers/optimus-brain-musk-lecun-zh.png
---

> 一句話：<strong>Optimus 的難題不是「AI 不夠聰明」，是「每秒 18 次、靠電池、還要站得穩」</strong>。<br />
> 這篇逐字對過馬斯克與 LeCun 的原話，把 55 毫秒、110 毫秒與雙 SoC 流水線畫成六張圖；<br />
> 然後補上三個公開討論幾乎都講錯的地方：<strong>55 ms 不是機器人的即時性、110 ms 沒有被流水線解決、LeCun 的第一格其實還成立</strong>。<br />
> 全文六張圖表都是手繪內嵌 SVG（這批沒有用 AI 生圖）。

## 一句話總結

2027 年 1 月 1 日，圖靈獎得主、前 Meta 首席 AI 科學家 Yann LeCun 用一張「2030 年計分板」問馬斯克：Optimus 這次展示背後是什麼 AI 架構？

馬斯克沒有全盤托出，但承認了路線：<strong>卷積模組做初步的影像語義壓縮、接一串小型 Transformer、最後用「小得令人吃驚」的自回歸解碼器輸出動作</strong>。他還給了兩個工程數字：<strong>動作更新約 55 毫秒一次（約 18 次／秒）、視覺處理延遲約 110 毫秒</strong>。

值得記住的不是參數量，而是這條分工——<strong>智慧壓在 encoder、延遲壓在 decoder</strong>。整場對話真正的共識也只有一句：大型模型沒辦法在夠低的功耗與延遲下即時控制機器人。

## 1. 正確版本的對話：誰真的說了什麼

事情起於一位網友拿著 Optimus Gen 3 的影片調侃 LeCun，預測他到 2030 年也不會說「我錯了」。LeCun 的回應把自己變成一份可驗收的清單，四格選項，各配一句他到時候會說的話。

<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 540" role="img" aria-label="LeCun 的四個選項對上已確認的 Optimus｜只有第一格部分命中，世界模型與 JEPA 仍是空白" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="538.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LeCun 的計分板，對上已確認的 Optimus</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">左：LeCun 說 2030 年的機器人若是這四種大腦，他會說什麼。右：馬斯克這次實際確認到哪裡。</text>
<rect x="48" y="116" width="470" height="76" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<circle cx="80" cy="154.0" r="15" fill="#fbbf24" opacity="0.92"/>
<text x="80" y="159.32" font-size="14" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1</text>
<text x="108" y="151.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">離散 token 的 LLM</text>
<text x="108" y="172.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">我會說「我錯了」</text>
<rect x="540" y="116" width="312" height="76" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="556" y="151.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">部分命中</text>
<text x="556" y="172.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">解碼器是自回歸，仍輸出 token</text>
<rect x="48" y="206" width="470" height="76" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<circle cx="80" cy="244.0" r="15" fill="#58a6ff" opacity="0.92"/>
<text x="80" y="249.32" font-size="14" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2</text>
<text x="108" y="241.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">世界模型（World Model）</text>
<text x="108" y="262.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">我會說「我是對的」</text>
<rect x="540" y="206" width="312" height="76" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="556" y="241.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">未確認</text>
<text x="556" y="262.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">馬斯克沒有回答這一題</text>
<rect x="48" y="296" width="470" height="76" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<circle cx="80" cy="334.0" r="15" fill="#7d8590" opacity="0.92"/>
<text x="80" y="339.32" font-size="14" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3</text>
<text x="108" y="331.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">JEPA + 規劃能力</text>
<text x="108" y="352.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">我會說「我實在太對了」</text>
<rect x="540" y="296" width="312" height="76" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="556" y="331.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">未確認</text>
<text x="556" y="352.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這次沒有提到 JEPA</text>
<rect x="48" y="386" width="470" height="76" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<circle cx="80" cy="424.0" r="15" fill="#7d8590" opacity="0.92"/>
<text x="80" y="429.32" font-size="14" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4</text>
<text x="108" y="421.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">AMI Labs 的技術</text>
<text x="108" y="442.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">我會說「不客氣」</text>
<rect x="540" y="386" width="312" height="76" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="556" y="421.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒有提到</text>
<text x="556" y="442.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LeCun 自己的新創</text>
<circle cx="55" cy="496" r="7" fill="#fbbf24"/>
<text x="70" y="500" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">部分命中</text>
<circle cx="270" cy="496" r="7" fill="#58a6ff"/>
<text x="285" y="500" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">未確認（沒答）</text>
<circle cx="485" cy="496" r="7" fill="#7d8590"/>
<text x="500" y="500" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒有提到</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：LeCun 的四格計分板，對上馬斯克這次實際確認到的範圍。只有第一格（離散 token）部分命中——因為馬斯克自己說解碼器是自回歸的。｜手繪 SVG 圖表</figcaption>
</figure>

這四格很好笑，但它其實是<strong>可證偽的賭注</strong>：2030 年的人形機器人若建立在離散 token 的 LLM 上，他認錯；若是世界模型，他算對；若是 JEPA 加規劃，他算太對；若是他自己新創 AMI Labs 的技術，他說「不客氣」。

接著他問了那句關鍵的話：<strong>「純粹好奇，你知道這次 Optimus 展示背後採用了什麼 AI 架構嗎？」</strong>

馬斯克親自回覆，第一句就是讓步（原話）：

> 「你說的有一部分正確：沒有任何大型模型能以足夠低的功耗與延遲，即時控制一台機器人。真正困難的問題，是把大量連續影像語義壓縮，並且大約每 50 毫秒處理一次，產生足夠複雜的輸出位元流，來驅動人形（通用）機器人的高自由度（high DoF）。」

LeCun 立刻猜：為了效率最大化，底層應該是卷積模組（或至少是「像卷積的局部時空注意力」），高層再交給 Transformer。馬斯克回：「<strong>確實如此，該肯定的地方就該肯定</strong>」，然後補上架構細節。

## 2. 馬斯克揭露的三層架構

他這句話資訊量很大，值得逐字看：

> 「卷積模組對<strong>初步的語義影像壓縮步驟</strong>極其高效。之後需要的是一系列<strong>智慧密度極高的小型 Transformer</strong>。絕大部分的智慧在 encoder 側，解碼端則是一個<strong>小得令人吃驚的自回歸 Transformer</strong>。這跟大型模型非常不同。」

把三層與「智慧分布」畫在一起：

<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" role="img" aria-label="Optimus 的三層：卷積壓縮、小型 Transformer、極小的自回歸解碼器｜智慧幾乎全在 encoder 側" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="418.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">馬斯克揭漏的架構：智慧在 encoder，decoder 小得吃驚</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原話：CNN 做初步語義壓縮、之後一串高智慧密度的小 Transformer、最後用「小得令人吃驚」的解碼器</text>
<text x="56" y="132" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">相機畫面（連續影像）</text>
<text x="844" y="132" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">關節動作</text>
<rect x="56" y="150" width="240" height="120" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="176.0" y="208.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">卷積模組（CNN）</text>
<text x="176.0" y="230.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">影像 → 語義壓縮</text>
<rect x="340" y="150" width="250" height="120" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="465.0" y="208.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">小型 Transformer ×N</text>
<text x="465.0" y="230.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">時空關係、高智慧密度</text>
<rect x="634" y="150" width="210" height="120" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="739.0" y="208.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">自回歸解碼器</text>
<text x="739.0" y="230.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">shockingly small</text>
<path d="M 298 210 L 338 210" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 592 210 L 632 210" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="48" y="330" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">智慧分布（依馬斯克描述，比例為示意）</text>
<rect x="48" y="344" width="683" height="30" rx="10" fill="#123a36" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="389.5" y="364" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">encoder 側：絕大部分智慧</text>
<rect x="731" y="344" width="121" height="30" rx="10" fill="#3a2f12" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="791.5" y="364" font-size="12" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">解碼</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：馬斯克描述的三層架構。智慧分布的佔比是示意（他只說「絕大部分在 encoder 側」），不是實測比例。｜手繪 SVG 圖表</figcaption>
</figure>

一個關鍵詞是 <strong>intelligence density（智慧密度）</strong>：他不是說「小模型比較好」，是說<strong>單位參數能榨出多少決策能力</strong>才是這個位置的指標。這也解釋了為什麼智慧要壓在 encoder：encoder 可以離線重訓、蒸餾、換算、用大模型當老師來教；decoder 必須在 55 毫秒的節拍上交件，所以只能小。

他還順手拋了一個定義爭議：「<strong>『LLM』這個縮寫該退休了，現在所有大模型都是多模態的，它就是一個大模型。</strong>」

## 3. 兩個數字：55 ms 與 110 ms 為什麼不矛盾

馬斯克後來補的兩個數字，第一次看會覺得互相打架：

| 數字 | 意思 |
|---|---|
| 約 55 毫秒 | 動作更新間隔，約每秒 18 次 |
| 約 110 毫秒 | 視覺處理延遲 |

視覺延遲是動作週期的兩倍——那機器人豈不是一直用過期兩拍的畫面在動？先把兩件事放在同一條時間軸上：

<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 450" role="img" aria-label="動作每 55 毫秒一次、視覺每 110 毫秒一個週期｜所以每兩個動作才有一個新畫面" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="448.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩個數字為什麼不矛盾：動作 55 ms、視覺 110 ms</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">馬斯克給的數字：動作約每 55 毫秒更新一次（約 18 次／秒），視覺處理延遲約 110 毫秒。</text>
<path d="M 210.0 130 L 826 130" fill="none" stroke="#30363d" stroke-width="2"/>
<circle cx="210.0" cy="130" r="6" fill="#2dd4bf" opacity="1.0"/>
<path d="M 210.0 136 L 210.0 169" fill="none" stroke="#30363d" stroke-width="1.5"/>
<circle cx="364.0" cy="130" r="6" fill="#2dd4bf" opacity="1.0"/>
<path d="M 364.0 136 L 364.0 169" fill="none" stroke="#30363d" stroke-width="1.5"/>
<circle cx="518.0" cy="130" r="6" fill="#2dd4bf" opacity="1.0"/>
<path d="M 518.0 136 L 518.0 169" fill="none" stroke="#30363d" stroke-width="1.5"/>
<circle cx="672.0" cy="130" r="6" fill="#2dd4bf" opacity="1.0"/>
<path d="M 672.0 136 L 672.0 169" fill="none" stroke="#30363d" stroke-width="1.5"/>
<rect x="190.0" y="170" width="40" height="28" rx="6" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="210.0" y="189" font-size="13" fill="#2dd4bf" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">A</text>
<rect x="344.0" y="170" width="40" height="28" rx="6" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="364.0" y="189" font-size="13" fill="#2dd4bf" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">A</text>
<rect x="498.0" y="170" width="40" height="28" rx="6" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="518.0" y="189" font-size="13" fill="#58a6ff" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">B</text>
<rect x="652.0" y="170" width="40" height="28" rx="6" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="672.0" y="189" font-size="13" fill="#58a6ff" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">B</text>
<rect x="210" y="230" width="308" height="40" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="364" y="255" font-size="12" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">視覺批次 1（0 → 110 ms）</text>
<rect x="518" y="230" width="308" height="40" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="672" y="255" font-size="12" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">視覺批次 2（110 → 220 ms）</text>
<text x="48" y="135" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">動作指令</text>
<text x="48" y="189" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">用的畫面</text>
<text x="48" y="255" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">視覺批次</text>
<path d="M 210 300 L 826 300" fill="none" stroke="#30363d" stroke-width="1.5"/>
<path d="M 210.0 294 L 210.0 306" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="210.0" y="324" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0</text>
<path d="M 364.0 294 L 364.0 306" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="364.0" y="324" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">55</text>
<path d="M 518.0 294 L 518.0 306" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="518.0" y="324" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">110</text>
<path d="M 672.0 294 L 672.0 306" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="672.0" y="324" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">165</text>
<path d="M 826.0 294 L 826.0 306" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="826.0" y="324" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">220</text>
<text x="48" y="324" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">毫秒</text>
<text x="48" y="360" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 動作每 55 ms 一次，但新畫面每 110 ms 才到 → 一半的動作是用同一張舊畫面算的</text>
<text x="48" y="388" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② t=55 ms 那一刻，手上的畫面已經舊了；要動得準，得靠本體感覺與外推來補</text>
<text x="48" y="416" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">③ 兩個數字都來自馬斯克口述，沒有第三方量測</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：同一條時間軸上的動作與視覺。視覺一個週期 110 ms，動作卻每 55 ms 出一次——一半的動作是用同一張舊畫面算的。｜手繪 SVG 圖表</figcaption>
</figure>

答案是<strong>流水線（pipelining）</strong>：Tesla 把神經網路運算分到 AI4 的兩顆 SoC 上，讓不同批次的影像重疊處理。

<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" role="img" aria-label="兩顆 SoC 交錯 55 毫秒｜吞吐變一倍，但每批結果仍然慢 110 毫秒" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩顆 SoC 的流水線：把吞吐拉高一倍，延遲沒有變小</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">AI4 有兩顆 SoC。把同一條 110 毫秒的視覺管線錯開 55 毫秒，就變成每 55 毫秒交件一次。</text>
<rect x="200" y="150" width="220" height="40" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="310" y="174" font-size="12" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">批次 1（0 → 110 ms）</text>
<rect x="420" y="150" width="220" height="40" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="530" y="174" font-size="12" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">批次 3（110 → 220 ms）</text>
<rect x="310" y="210" width="220" height="40" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="420" y="234" font-size="12" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">批次 2（55 → 165 ms）</text>
<rect x="530" y="210" width="220" height="40" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="640" y="234" font-size="12" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">批次 4（165 → 275 ms）</text>
<text x="48" y="175" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">SoC A</text>
<text x="48" y="235" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">SoC B</text>
<text x="48" y="305" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">動作輸出</text>
<path d="M 200 300 L 750 300" fill="none" stroke="#30363d" stroke-width="2"/>
<circle cx="200" cy="300" r="6" fill="#fbbf24" opacity="1.0"/>
<circle cx="310" cy="300" r="6" fill="#fbbf24" opacity="1.0"/>
<circle cx="420" cy="300" r="6" fill="#fbbf24" opacity="1.0"/>
<circle cx="530" cy="300" r="6" fill="#fbbf24" opacity="1.0"/>
<circle cx="640" cy="300" r="6" fill="#fbbf24" opacity="1.0"/>
<circle cx="750" cy="300" r="6" fill="#fbbf24" opacity="1.0"/>
<path d="M 200 340 L 760 340" fill="none" stroke="#30363d" stroke-width="1.5"/>
<path d="M 200 334 L 200 346" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="200" y="364" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0</text>
<path d="M 310 334 L 310 346" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="310" y="364" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">55</text>
<path d="M 420 334 L 420 346" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="420" y="364" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">110</text>
<path d="M 530 334 L 530 346" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="530" y="364" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">165</text>
<path d="M 640 334 L 640 346" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="640" y="364" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">220</text>
<path d="M 750 334 L 750 346" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="750" y="364" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">275</text>
<text x="48" y="364" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">毫秒</text>
<text x="48" y="404" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 兩顆 SoC 交錯 55 ms → 每 55 ms 就有一批新視覺交件（吞吐變成兩倍）</text>
<text x="48" y="432" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② 但每一批仍然要 110 ms 才算完（延遲沒有變小）——這是拿延遲換吞吐</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：兩顆 SoC 各跑一條 110 ms 管線、錯開 55 ms 啟動。吞吐變兩倍，延遲沒有變小——這是交換，不是消除。｜手繪 SVG 圖表</figcaption>
</figure>

講白話：兩顆 SoC 各自跑一條 110 毫秒的管線，但錯開 55 毫秒啟動，於是<strong>每 55 毫秒就有一批新的視覺結果交件</strong>。

⚠️ 但這裡要小心一個常見的誤讀：<strong>流水線提高的是吞吐，不是降低延遲。</strong> 每一批影像從進來到交出結果，還是要 110 毫秒。所以機器人每一刻拿到的視覺資訊，最少也舊了半個週期以上。

## 4. 55 ms 不是「即時性」：三個時間尺度

這裡是整篇最容易被誤導的地方。18 Hz 對一台需要站穩的人形機器人來說，<strong>太慢了</strong>——慢到無法維持平衡。所以 55 毫秒只可能是<strong>上層重規劃</strong>的節奏，底下必然還有一層高頻控制器在兜底：

<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 400" role="img" aria-label="18 Hz 不是物理即時性｜決策層 18 Hz 重新規劃，底層幾百到上千 Hz 兜底" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="398.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">55 毫秒是「重新決定」的節奏，不是「維持平衡」的節奏</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">18 Hz 只夠決策層重新規劃。關節伺服與 IMU 平衡圈路是幾百到上千 Hz 的另一層。</text>
<text x="48" y="122" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">高層動作指令（Optimus 這次公開的數字）</text>
<rect x="48" y="130" width="89" height="30" rx="10" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="149" y="150" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">18 Hz ／ 55 ms</text>
<text x="48" y="182" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">關節伺服／PD 環路（典型值）</text>
<rect x="48" y="190" width="450" height="30" rx="10" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="510" y="210" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">500 Hz ／ 2 ms</text>
<text x="48" y="242" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">IMU 與力矩安全層（典型值）</text>
<rect x="48" y="250" width="525" height="30" rx="10" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="585" y="270" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1 kHz ／ 1 ms</text>
<text x="48" y="330" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一個身體、兩個時間尺度：決策層 18 Hz 重新規劃，底層幾百 Hz 維持不跌倒。</text>
<text x="48" y="358" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以「55 ms」不是 Optimus 的即時性上限——它是上層重規劃的週期。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 5：三個時間尺度。18 Hz 是決策層重新規劃的節奏；要維持平衡靠的是下面那兩層。｜手繪 SVG 圖表</figcaption>
</figure>

換句話說，馬斯克講的 55 毫秒是「<strong>多久重新決定一次要做什麼</strong>」，不是「<strong>多久修正一次不要跌倒</strong>」。後者按業界慣例在數百到上千 Hz，跟他公開的數字是兩個不同層。

這一點對判斷「Optimus 到底多厲害」很關鍵：展示影片裡看起來流暢的動作，<strong>大部分不是那個 18 Hz 的大腦在管</strong>，而是底層控制與既有控制器在管。大腦決定「我要去踢那顆球」，身體這一層決定「怎麼不跌倒地把腳送出去」。

## 5. 語義壓縮：一張畫面裡該丟掉什麼

馬斯克說「真正難的問題」是語義壓縮。用踢足球那一幕來看最清楚——相機拍到的一格畫面裡，草地紋理、樹葉、建築、光影、觀眾全都在，但射門這件事真正需要的只有幾樣：

<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 440" role="img" aria-label="語義壓縮在幹什麼｜丟掉草地紋理與觀眾，留下球的位置、速度與自己的姿態" style="width:100%;height:auto;display:block">
<defs><marker id="m2dd4bf" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#2dd4bf"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="438.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">語義壓縮：一張畫面裡，哪些東西該被丟掉</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">馬斯克說「真正難的問題」就是這個：每約 50 毫秒把大量連續影像壓成夠用的表徵。</text>
<rect x="56" y="120" width="300" height="250" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<rect x="544" y="120" width="300" height="250" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="56" y="112" font-size="14" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">相機看到什麼</text>
<text x="544" y="112" font-size="14" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">射門需要什麼</text>
<circle cx="72" cy="156" r="3" fill="#7d8590" opacity="1.0"/>
<text x="92" y="160" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">草地紋理</text>
<circle cx="72" cy="191" r="3" fill="#7d8590" opacity="1.0"/>
<text x="92" y="195" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">樹葉與樹影</text>
<circle cx="72" cy="226" r="3" fill="#7d8590" opacity="1.0"/>
<text x="92" y="230" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">建築物與看台</text>
<circle cx="72" cy="261" r="3" fill="#7d8590" opacity="1.0"/>
<text x="92" y="265" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">光影變化</text>
<circle cx="72" cy="296" r="3" fill="#7d8590" opacity="1.0"/>
<text x="92" y="300" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">觀眾</text>
<circle cx="560" cy="156" r="3" fill="#2dd4bf" opacity="1.0"/>
<text x="580" y="160" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">球的位置與速度</text>
<circle cx="560" cy="191" r="3" fill="#2dd4bf" opacity="1.0"/>
<text x="580" y="195" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">對手的移動方向</text>
<circle cx="560" cy="226" r="3" fill="#2dd4bf" opacity="1.0"/>
<text x="580" y="230" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">自己的身體姿態</text>
<circle cx="560" cy="261" r="3" fill="#2dd4bf" opacity="1.0"/>
<text x="580" y="265" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">時間與空間關係</text>
<path d="M 372 245 L 520 245" fill="none" stroke="#2dd4bf" stroke-width="2" marker-end="url(#m2dd4bf)"/>
<text x="446" y="226" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">語義壓縮</text>
<text x="446" y="274" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">約 50 ms 一次</text>
<text x="48" y="400" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">留下來的不是「畫面」，而是能拿來決策的狀態：球在哪、往哪走、我在哪、能不能碰到。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 6：語義壓縮的取捨。左邊是相機拍到的，右邊是射門真正需要的，中間那道壓縮是每 50 毫秒要做一次的事。｜手繪 SVG 圖表</figcaption>
</figure>

所以「為什麼不直接塞一個大 LLM」的答案不是「模型不夠聰明」，而是<strong>這個位置根本不接受通用性</strong>：

| 需求 | 大 LLM 的現實 | 後果 |
|---|---|---|
| 每 55 毫秒交一次動作 | 單次呼叫常是數百毫秒到數秒 | 節奏對不上，身體早就倒了 |
| 靠電池供電 | 功耗高一個數量級以上 | 發熱、續航、機構重量全部連坐 |
| 同時協調幾十個自由度 | 輸出的是文字 token，不是關節指令 | 中間要接的那座橋本身就是難題 |

## 6. 原文沒說、但我覺得更重要的六件事

1. <strong>55 ms 不是物理即時性。</strong> 那是重規劃週期。把它當成「Optimus 的反應時間是 18 Hz」，會同時低估它的低階控制、高估它的決策能力。
2. <strong>110 ms 沒有被流水線解決，只是被攤平。</strong> 用一張舊了 110 毫秒的畫面決定現在的動作，中間必須有外推或延遲補償（用本體感覺、用上一批視覺、用已知的運動學）。這正是 LeCun 說的世界模型在做的事——但馬斯克<strong>沒有</strong>說 Optimus 用了 JEPA。
3. <strong>LeCun 的第一格嚴格講還是成立。</strong> 馬斯克自己說解碼器是「自回歸」的，也就是逐步輸出離散 action token。他接著用「LLM 這縮寫該退休，現在都是多模態大模型」把定義搬走一步——那是定義之爭，不是技術共識。
4. <strong>共識比標題窄得多。</strong> 雙方同意的只有「大型 LLM 不能當即時低層控制器」。「世界模型是答案」這件事馬斯克沒答應，他只回了「部分正確」。
5. <strong>所有數字目前只有一個來源。</strong> 沒有參數量、沒有訓練方法（示範學習？RL？蒸餾？）、沒有抖動（jitter）分布、沒有第三方量測。而且據報導馬斯克說四月要換 AI5、算力約 12 倍——到時 110 毫秒這個數字就過期了，<strong>這比現在這兩個毫秒數更值得追蹤</strong>。
6. <strong>「自主、無遙操作」仍是單方說法。</strong> 報導明確標示 Tesla 的說法未被獨立驗證；同一批報導也列出別家的難看數字（Figure 在 30 個未見過的家裡成功 237/420 約 56%、1X 的 NEO 認錯人又走去撞門）。看 demo 學架構可以，把 demo 當基準測試就不行。

## 7. 我的實務結論：四條路線，四個時間尺度

把這場對話放回整個人形機器人產業，會看到一條正在成形的分工——與其說大家在比「誰的模型大」，不如說在比<strong>誰把對的東西放在對的時間尺度上</strong>：

| 層 | 時間尺度 | 誰在做 | 這一層管什麼 |
|---|---|---|---|
| 任務規劃 | 秒級 | 大模型、雲端 | 「把沙發搬進客廳」「去踢那顆球」 |
| 世界預測 | 100 毫秒級 | 世界模型、JEPA | 半秒後球在哪、對手會怎麼動 |
| 高層動作 | 約 55 ms（18 Hz） | 小型 Transformer ＋ 小解碼器 | 這一次往哪踩、手張多開 |
| 關節與平衡 | 1–2 ms（數百 Hz 以上） | 傳統控制器 | 不要跌倒 |

如果你也在做具身智慧，我會給兩條很具體的建議：

- <strong>先把延遲預算拆開算，再談模型大小。</strong>「encoder 可以花 40 毫秒、decoder 只能花 5 毫秒」這種逐段預算表，比「我們用了多大的模型」有用得多。
- <strong>encoder 是唯一能靠大模型便宜換品質的地方。</strong> 它可以離線蒸餾、可以換老師、可以慢一點；decoder 不行。馬斯克那句「絕大部分智慧在 encoder 側」其實是一份工程資源配置表，不是謙虛。

## 8. 來源與查證

| 主張 | 來源層級 | 查證結果 |
|---|---|---|
| LeCun 的四格計分板、馬斯克兩輪回覆原話 | 一手（X 原始貼文） | 逐字相符 |
| 卷積模組 → 小型 Transformer → 極小自回歸解碼器 | 一手 | 逐字相符 |
| 智慧在 encoder、decoder「shockingly small」 | 一手 | 逐字相符 |
| 55 ms 動作間隔、110 ms 視覺延遲、AI4 兩顆晶片 | 二手（報導引述馬斯克） | 有報導，無第三方量測 |
| 是否採用世界模型或 JEPA | — | <strong>馬斯克沒有回答</strong> |
| 轉往 AI5、算力約 12 倍、時間約四月 | 二手（轉述） | 未見一手 |
| 展示「完全自主、無遙操作」 | 一手僅 Tesla 說法 | 未經獨立驗證 |
| Figure 56%、1X NEO 出錯、GPT 模型 6.3 秒／次 | 二手 | 未核到一手 |

原始貼文（[鏡像](https://elonmuskarchive.org/)）：

- [LeCun 的計分板 ＋ 馬斯克第一輪回覆](https://elonmuskarchive.org/posts/2139032942047318245)（2027-01-01）
- [LeCun 猜 CNN ＋ 馬斯克揭露架構](https://elonmuskarchive.org/posts/2139054172116840614)（2027-01-01）

報導：

- [Humanoids Daily：Musk and LeCun Find Common Ground on Robot Brains](https://www.humanoidsdaily.com/features/musk-lecun-optimus-architecture-robot-brains)（2027-01-02）
- [AIciety：Musk and LeCun agree robots need small, fast AI brains](https://aiciety.net/musk-lecun-optimus-gen-3-small-models-robot-control-latency/)（2027-01-02）

> <strong>查證說明</strong>：引文於 2027-01-02 直接讀原始貼文（X 內容以鏡像站讀取），並對照上列兩篇報導。<br />
> 55 ms／110 ms、AI4 雙晶片、AI5 算力倍數都是馬斯克口述或二手轉述，<strong>沒有第三方量測</strong>；世界模型與 JEPA 是否採用，馬斯克沒有回答。<br />
> 「自主、無遙操作」是 Tesla 單方說法，報導明確標示未經獨立驗證。<br />
> <strong>封面與圖表</strong>：封面是本機 PIL 畫的示意圖（刻意不含文字）；六張圖表全是手繪內嵌 SVG。<br />
> 這批圖刻意不走 AI 生圖：含中文標籤的圖表交給生圖模型會爛成方塊，而且當天 GPU 正在跑別的重活。
