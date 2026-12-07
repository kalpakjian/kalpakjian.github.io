---
title: 那 20 GB 不是累贅：拆開 Qwen4-35B-A3B 的 n-gram 表，看它為什麼只用 3B 就能這麼聰明
date: 2026-12-07 10:30:00
categories:
  - AI 研究札記
tags:
  - Qwen4
  - n-gram
  - PLE
  - Engram
  - MoE
  - 本地推論
  - RTX 4090
index_img: /img/covers/qwen4-35b-ngram-ple-explained-zh.png
banner_img: /img/covers/qwen4-35b-ngram-ple-explained-zh.png
---

![封面：一張放在顯卡旁邊的巨大索引卡櫃](/img/covers/qwen4-35b-ngram-ple-explained-zh.png)

社群上常見一句抱怨：Qwen4-35B-A3B 多了一張 20 GB 的 n-gram 表，害 32 GB 的 5090 和 Mac 跑不動，不如等 Flash、等 Dense。

我的看法相反：<strong>就是這張表，讓一個「每次只叫 3B 專家」的模型，輸出品質能追上更大的模型</strong>。而且它不是速度的包袱——我在 24 GB 的 4090 上把這張表整個搬到主機記憶體，生成速度一個字都沒掉。

<!-- more -->

> <strong>一句話總結</strong>：這張表是模型的「第三個知識來源」，只在第二層查一次，之後幾十層專心做更高階的判斷。<br />
> 它變聰明是真的；但「快」不是它的功勞，是 MoE 只叫 8 位專家＋四層裡三層線性注意力。<br />
> 「20 GB」是 F16 的算法，你實際下載到的 4-bit 版本只有 10.7 GiB。

## 0. 先對齊三個名詞

| 名詞 | 白話 |
|---|---|
| token | 模型眼裡的「字塊」。一個中文字可能是一個 token，也可能兩個字才一個 |
| 殘差流（residual stream） | 一句話被切開之後，每個字塊帶著的那條「資訊輸送帶」，形狀從頭到尾不變 |
| 專家（expert） | MoE 模型裡的一組權重。Qwen4 有 256 組，每次只叫最相關的 8 組 |

## 1. 一個字是怎麼被猜出來的

Transformer 的殘差流形狀不變，意思是：每個字塊從第一層走到最後一層，身上那條輸送帶的寬度（2048 維）不會變，變的只是上面載的資訊。

傳統的更新來源有兩個：<strong>看旁邊的字</strong>（Attention）和<strong>用自己這層的權重</strong>（MLP／MoE）。Qwen4 多了第三個：<strong>拿前面兩三個字去查一張表</strong>。

<!-- FIG1 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 520" role="img" aria-label="殘差流示意：Attention、MoE 專家、第二層的 n-gram 查表三個知識來源匯入同一條殘差流" style="width:100%;height:auto;display:block">
<defs><marker id="m58a6ff" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#58a6ff"/></marker><marker id="mc084fc" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c084fc"/></marker><marker id="mfbbf24" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#fbbf24"/></marker><marker id="m2dd4bf" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#2dd4bf"/></marker><marker id="m3fb950" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#3fb950"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="518.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一個字是怎麼被猜出來的</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4 的殘差流上有三個更新來源：看前面的字、叫專家、查 n-gram 表</text>
<rect x="48" y="340" width="600" height="62" rx="10" fill="#161b22" stroke="#58a6ff88" stroke-width="1.5"/>
<text x="62" y="378" font-size="15" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">殘差流：40 層、形狀不變（2048 維）</text>
<rect x="48" y="132" width="190" height="78" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="64" y="168.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① Attention</text>
<text x="64" y="189.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">看前面的字，交換資訊</text>
<path d="M 143.0 212 L 143.0 336" fill="none" stroke="#58a6ff" stroke-width="2" marker-end="url(#m58a6ff)"/>
<rect x="250" y="132" width="190" height="78" rx="10" fill="#161b22" stroke="#c084fc66" stroke-width="1.5"/>
<text x="266" y="168.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② MoE 專家</text>
<text x="266" y="189.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">256 位專家叫 8 位</text>
<path d="M 345.0 212 L 345.0 336" fill="none" stroke="#c084fc" stroke-width="2" marker-end="url(#mc084fc)"/>
<rect x="452" y="132" width="200" height="78" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="468" y="168.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">③ n-gram 查表</text>
<text x="468" y="189.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">層 2 查表，取 16 個向量</text>
<path d="M 470 212 L 470 336" fill="none" stroke="#fbbf24" stroke-width="2" marker-end="url(#mfbbf24)"/>
<text x="560" y="252" font-size="12.5" fill="#fbbf24" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">查到的向量吻合 → gate 0.9（加 90%）</text>
<text x="560" y="274" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">撞號查到不相干 → gate 0.05（幾乎不加）</text>
<rect x="60" y="440" width="86" height="36" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1.5"/>
<text x="103" y="464" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">法國</text>
<rect x="156" y="440" width="86" height="36" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1.5"/>
<text x="199" y="464" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">的首</text>
<rect x="252" y="440" width="86" height="36" rx="8" fill="#1c2230" stroke="#30363d" stroke-width="1.5"/>
<text x="295" y="464" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">都是</text>
<path d="M 100 434 L 100 408" fill="none" stroke="#2dd4bf" stroke-width="2" marker-end="url(#m2dd4bf)"/>
<text x="356" y="472" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3 個 token 同時進入模型（實測 id 114545 / 102357 / 96878）</text>
<rect x="672" y="340" width="180" height="62" rx="10" fill="#161b22" stroke="#3fb95088" stroke-width="1.5"/>
<text x="762" y="366" font-size="13" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Logits → 下一個字</text>
<text x="762" y="390" font-size="20" fill="#3fb950" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">巴黎</text>
<path d="M 650 371.0 L 668 371.0" fill="none" stroke="#3fb950" stroke-width="2" marker-end="url(#m3fb950)"/>
<text x="48" y="500" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">三條路各自貢獻一點，加進同一條殘差流；愈後面的層負責「這是問題還是敘述」，不是負責拼出「巴黎」。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：Qwen4 的殘差流上有三個更新來源——看前面的字、叫 8 位專家、在第二層查 n-gram 表。三條路各自加一點，最後才變成「下一個字」的機率。</figcaption>
</figure>
<!-- /FIG1 -->

拿「法國的首都是」當例子。我用真的權重跑了一次分詞：

```
114545 -> '法國'
102357 -> '的首'
 96878 -> '都是'
```

三個 token，而且「首都」真的被切開了——「首」在第二個 token、「都」在第三個。所以模型不能靠「看到『首』就知道下一個是『都』」，它得靠中間幾十層不斷更新，才拼回「這個人是在問法國的首都」。

而我們要預測的是第三個 token「都是」接下來會接什麼，所以看的是它那條輸送帶。

## 2. 第三個知識來源：一張 1000 萬行的表

Qwen4 在<strong>第二層</strong>（設定檔直接寫死 `ple_layer_ids: [2]`）插入了一個查表動作：

1. 用前面 2 個字、3 個字各自去雜湊，碰撞避開後各取 8 列，共 16 個向量。
2. 這 16 個向量帶著「常見的連續字組」的資訊，加進殘差流。
3. 加多少由一個 gate 決定：跟目前上下文吻合就加得多（例如 0.9），查到不相干的就幾乎不加（0.05）。

<strong>關鍵問題：這 16 列裡為什麼會有「巴黎」的線索？</strong>

一開始它們是隨機數字，什麼都不懂。是訓練把它們變成有用的：

1. 訓練資料裡有成千上萬次「法國的首都是巴黎」。
2. 模型讀到「法國／的首／都是」時，要在第三個位置猜下一個字，正確答案是「巴黎」。
3. 猜錯就調整所有相關權重——包含（法國, 的首, 都是）查到的那 8 列。
4. 次數夠多之後，這 8 列就被調成「一加進輸送帶，『巴黎』就更容易被預測出來」。

差別在時間點：本來這件事要等到第 30 層之後，注意力繞一大圈才自己發現；現在<strong>第二層就查表加進去了</strong>，後面幾十層可以專心判斷「這是問題還是敘述」「要不要開始寫答案」這種更高階的事。

一句話：<strong>表負責「想到」，後面的層負責「想清楚」。</strong>

## 3. 那 20 GB 的真相

<!-- FIG2 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" role="img" aria-label="長條圖與搬家示意：29.8 GiB 的模型由 18.8 GiB 主體與 10.7 GiB 的 n-gram 表組成，表搬到主機記憶體後速度不變" style="width:100%;height:auto;display:block">
<defs><marker id="mfbbf24" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#fbbf24"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">那 20 GB 的真相：F16 是 20.5 GB，你下載到的是 10.7 GiB</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一張表，換一個精度就差一半——24 GB 顯卡的救贖就在這裡</text>
<rect x="100" y="180.34" width="120" height="199.66" rx="10" fill="none" stroke="#30363d" stroke-width="1.5"/>
<rect x="100" y="254.04" width="120" height="125.96000000000001" rx="0" fill="#3fb950" stroke="none" stroke-width="1.5"/>
<rect x="100" y="180.34" width="120" height="71.891" rx="0" fill="#fbbf24" stroke="none" stroke-width="1.5"/>
<text x="160" y="319.7" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">主體 18.8</text>
<text x="160" y="212.5" font-size="12" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">表 10.7</text>
<text x="160" y="172.34" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">29.8 GiB</text>
<text x="250" y="199.1" font-size="12.5" fill="#fbbf24" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同樣這張表在 F16 是 20.5 GB</text>
<text x="250" y="220.54" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">「20 GB」是 F16 的算法</text>
<rect x="520" y="150" width="160" height="110" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="600" y="185" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">顯卡 21.7 GB</text>
<text x="600" y="210" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">主體＋KV＋緩衝</text>
<rect x="740" y="150" width="130" height="110" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="805" y="185" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">記憶體 10.7 GB</text>
<text x="805" y="210" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">那張表</text>
<path d="M 684 205 L 736 205" fill="none" stroke="#fbbf24" stroke-width="2" marker-end="url(#mfbbf24)"/>
<text x="560" y="290" font-size="13" fill="#fbbf24" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">-ot .*ple.*=CPU</text>
<text x="520" y="322" font-size="13" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">搬走之後 decode 還是 135 tok/s</text>
<text x="520" y="344" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">（搬走前後一樣，因為表只在層 2 查一次）</text>
<text x="48" y="448" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">整套總足跡：顯卡 21.7 GB ＋ 記憶體 10.7 GB ≈ 32.4 GB。這比「35B 要 57 GB」好防守，因為兩個數字都能量。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：同一張表，F16 是 20.5 GB、4-bit 版本只有 10.7 GiB。把它搬到主機記憶體之後，顯卡只用 21.7 GB，而生成速度仍然是 135 tok/s。</figcaption>
</figure>
<!-- /FIG2 -->

| 狀態 | 大小 |
|---|---|
| 這張表在 F16 | 20.5 GB ← 大家說的「20 GB」 |
| 你下載的 4-bit 版本裡 | **10.73 GiB** |
| 主體（36 層＋專家） | 18.8 GiB |
| 全套 | **29.8 GiB** |

為什麼 4-bit 版本裡它還有 10.7 GiB？因為這張表在量化時被<strong>刻意留在較高精度</strong>，沒有跟著主體壓到 4-bit。這是好事：它值 20 GB 的知識，只佔 10.7 GB 的位置。

也因此「35B 要用到 57 GB 記憶體」這種說法對不上——我量到的是檔案 29.8 GiB、顯存峰值 21.7 GB。

## 4. 把表搬走，速度沒掉

這是整篇最反直覺的一件事。

llama.cpp 有一個參數可以指定「哪些張量放 CPU」：

```powershell
llama-server -m Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf -c 32768 -ngl 999 -fa on --jinja -ot .*ple.*=CPU
```

我把那張 10.7 GiB 的表整個丟到主機記憶體，顯卡只留主體與 KV，結果：

| | 表放顯卡 | 表放記憶體 |
|---|---|---|
| 生成速度 | 135 tok/s | **135 tok/s** |
| 顯存峰值 | 放不下（29.8 > 24） | **21.7 GB** |

如果這張表在速度路徑上，搬走 10.7 GB 應該立刻崩。它沒有——因為<strong>表只在第二層被查一次</strong>，後面幾十層照常跑。

一句話：<strong>這張表的代價是「顯存」，不是「速度」。</strong>

## 5. 為什麼它敢喊 100 萬上下文

<!-- FIG3 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" role="img" aria-label="兩張對照圖：每 token 的 KV 快取 Qwen4 是 20 KB、27B 是 64 KB；讀完 3 萬字 Qwen4 花 4.4 秒、27B 花 10.2 秒" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">為什麼它敢喊 100 萬上下文</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">關鍵不是「顯存大」，是「每說一個字，要記住的東西只有別人的三分之一」</text>
<text x="48" y="128" font-size="15" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每吐一個 token，KV 快取長多少</text>
<text x="48" y="188" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4-35B-A3B</text>
<rect x="190" y="170" width="62.0" height="26" rx="5" fill="#2dd4bf" stroke="none" stroke-width="1.5"/>
<text x="260.0" y="188" font-size="13" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">20 KB</text>
<text x="190" y="216" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">40 層裡只有 10 層是完整注意力</text>
<text x="48" y="266" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen3.8-27B</text>
<rect x="190" y="248" width="198.4" height="26" rx="5" fill="#58a6ff" stroke="none" stroke-width="1.5"/>
<text x="396.4" y="266" font-size="13" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">64 KB</text>
<text x="190" y="294" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">64 層裡有 16 層是完整注意力</text>
<text x="48" y="340" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 32K 上下文：Qwen4 0.65 GB、27B 2.1 GB；1M 上下文 Qwen4 要 21 GB</text>
<text x="520" y="128" font-size="15" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">讀完 3 萬字要幾秒</text>
<text x="520" y="188" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4</text>
<rect x="600" y="170" width="86.24000000000001" height="26" rx="5" fill="#2dd4bf" stroke="none" stroke-width="1.5"/>
<text x="694.24" y="188" font-size="13" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4.4 s</text>
<text x="520" y="244" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">27B</text>
<rect x="600" y="226" width="199.92" height="26" rx="5" fill="#58a6ff" stroke="none" stroke-width="1.5"/>
<text x="807.92" y="244" font-size="13" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">10.2 s</text>
<text x="520" y="300" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">讀題速度 7402 vs 3209 tok/s</text>
<text x="520" y="324" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">題目從 8K 拉到 32K，Qwen4 只掉 6%</text>
<text x="48" y="448" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">四層裡有三層是線性注意力：它記的是固定大小、不隨長度膨脹。這是「敢喊 1M」的真正原因，不是顯存大。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：40 層裡只有 10 層是完整注意力，所以每吐一個 token 的 KV 只有 20 KB（27B 是 64 KB）；讀完 3 萬字只要 4.4 秒。</figcaption>
</figure>
<!-- /FIG3 -->

上下文不是喊的，是被 KV 快取吃掉的。Qwen4 有 40 層，但只有<strong>10 層</strong>是完整注意力，其餘 30 層是線性注意力（記固定大小、不隨長度膨脹）。

| | Qwen4-35B-A3B | Qwen3.8-27B |
|---|---|---|
| 每吐一個 token，KV 長多少 | **20 KB** | **64 KB** |
| 32K 上下文的 KV | 0.65 GB | 2.1 GB |
| 1M 上下文的 KV | 21 GB | — |

每說一個字，要記住的東西只有別人的三分之一。這就是「1M 上下文」在架構上可行的原因——不是因為顯存大，而是因為它記得省。

## 6. 但「快」不是這張表給的

這點要說清楚，否則會把功勞記錯人。

| 項目 | Qwen4 | 27B dense |
|---|---|---|
| 生成速度 | 136 tok/s | 51 tok/s |
| 讀 8K 題目 | 7907 tok/s | 3546 tok/s |
| 讀 32K 題目 | 7402 tok/s | 3209 tok/s |
| 顯存峰值 | 21.7 GB | 18.9 GB |

真正的原因是：<strong>40 層裡每層有 256 位專家，每次只叫 8 位</strong>，所以每吐一個字只動 3B 參數。這是 2.6 倍速差的來源。

而且從 8K 拉到 32K，Qwen4 的讀題速度只掉 6%——那是線性注意力的功勞，也不是查表。

所以精準的講法是：<strong>表買「聰明」，MoE 和線性注意力買「快」。</strong>

## 7. 所以，24 GB 的卡該怎麼用

1. 用 4-bit 的 UD 量化，全套 29.8 GiB，<strong>不要</strong>期待整包進顯卡。
2. 加 `-ot .*ple.*=CPU`，把表放到主機記憶體（64 GB RAM 就很夠）。顯卡留 21.7 GB，速度不變。
3. 想要再快 44% 就掛 MTP：`--spec-draft-model mtp-…gguf --spec-type draft-mtp`（代價是讀長題目變慢）。

附帶一句：這件事也是為什麼 Ollama 跑起來會慢——它只能「整層搬」，沒有「只搬這張表」的旋鈕，而官方 tag 是 37 GB。

## 8. 查證說明

| 數字 | 來源 |
|---|---|
| 三個 token 的 id | 本機 `llama-tokenize` 對真的 Qwen4 權重實測 |
| 29.8 GiB／10.73 GiB／18.8 GiB | 下載後的檔案實際大小 |
| 135 tok/s、21.7 GB、7402 tok/s | 本機 4090＋llama.cpp 實測，三次取中位數 |
| 20 KB／64 KB 的 KV | 由 `config.json` 的層數與 head 數推算，不是量測 |
| `ple_layer_ids: [2]` | 官方 `config.json` |
| 「第五層就預測到第十二層」 | 論文說法，我沒有實測 |

> <strong>名詞提醒</strong>：這張表在 GGUF 裡的名字是 `ple`（per-layer embeddings），架構叫 `qwen4exp`；DeepSeek 把類似機制叫 Engram，社群文件常混用。用 `-ot engram.*=CPU` 會<strong>完全不匹配而且不報錯</strong>，一定要寫 `.*ple.*`。
