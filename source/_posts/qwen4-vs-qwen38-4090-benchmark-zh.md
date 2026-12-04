---
title: 兩顆 AI 大腦放上同一張 4090：Qwen4-35B-A3B 對 Qwen3.8-27B 的完整實測
date: 2026-12-05 20:00:00
categories:
  - AI 研究札記
tags:
  - Qwen4
  - Qwen3.8
  - llama.cpp
  - RTX 4090
  - 本地推論
  - MoE
  - 量化
  - MTP
index_img: /img/covers/qwen4-vs-qwen38-4090-benchmark-zh.png
banner_img: /img/covers/qwen4-vs-qwen38-4090-benchmark-zh.png
---

![封面：兩顆 AI 核心放在同一張工作檯上](/img/covers/qwen4-vs-qwen38-4090-benchmark-zh.png)

想像你只有一張書桌，卻同時拿到兩本剛出版的大字典：一本很厚但查字很快，另一本薄一點但每個字都要慢慢翻。你要留哪一本？

這次真的把兩個剛出爐的 AI 模型放進同一台電腦、同一張顯示卡裡比了一次：<strong>Qwen4-35B-A3B</strong>（2026-12-03 才發布）和 <strong>Qwen3.8-27B</strong>。全程在本機跑，沒有雲端、沒有別人的顯卡，數字都是自己量出來的。

<!-- more -->

> <strong>一句話總結</strong>：Qwen4 寫字快 2.6 倍、讀長題目快 2.3 倍，品質幾乎打平（27／28 對 28／28）；唯一輸的一項是「開思考又要嚴格 JSON」時會把答案講到斷掉。<br />
> 而且在動手之前，那份測試計劃裡有三個數字是錯的——模型大小、上下文長度、還有「舊程式能不能跑」。<br />
> 這篇從「計劃長什麼樣」講到「量到什麼數字」，中間怎麼踩雷、怎麼修，全部記下來。

## 0. 先把名詞翻成人話

不看表格會迷路，這五個詞先記住就好：

| 名詞 | 白話 | 在這場比賽裡的角色 |
|---|---|---|
| 模型（model） | 一個很會接話的腦袋，裡面是一堆數字 | 選手，兩個 |
| 量化（quantization） | 把彩色精裝字典印成四色版，體積變小、內容差不多 | 兩個選手都用約 4-bit 的版本，才塞得進顯卡 |
| MoE（專家混合） | 學校有 256 位專科老師，每次只叫其中最相關的 8 位 | Qwen4 的做法：總共 35B，一次只動 3B |
| tok/s | 每秒吐出幾個「字塊」，中文大約一到兩個字 | 越快，你等得越少 |
| 顯存（VRAM） | 顯示卡上的書桌大小，這張卡是 24 GB | 桌子不夠大，字典就得放到別的地方 |

還有兩個在後面會一直出現的動作：

- <strong>prefill（讀題）</strong>：模型把整段問題讀進去、算出「我大概要怎麼回答」的時間。題目越長越久。
- <strong>decode（寫字）</strong>：讀完之後，一個字一個字寫出來的速度。你盯著螢幕看它慢慢長出句子的那段。

## 1. 要比什麼，為什麼是這兩個

Qwen4-35B-A3B 是「很多專家、每次只叫幾個」的模型（MoE），理論上又聰明又省力；Qwen3.8-27B 是「每次全部一起動」的模型（dense），體積小一點、行為比較好預測。兩者都是 2026 年的新東西，都被社群拿來當「本機跑得動的最強選擇」在討論。

於是計劃很簡單：同一張 RTX 4090、同樣 32K 上下文、同樣的題目，量三件事——

1. <strong>速度</strong>：讀題多快、寫字多快、多久出第一個字。
2. <strong>顯存</strong>：載入後佔多少、峰值多少、會不會爆。
3. <strong>品質</strong>：28 道題答對幾題，開思考和不開思考各一次。

## 2. 開跑前，先撞到三件事

### 2.1 名字不能猜，要去倉庫一個一個對

第一個動作不是下載，是打開 Hugging Face 把檔名一個一個抄下來。因為這種剛發布的模型，社群里流傳的檔名常常是錯的、大小也常常是舊的。查完之後得到：Qwen4 的 4-bit 版本叫 `UD-IQ4_XS`，切成兩個檔案；另外還有一個 2 GB 的 `MTP` 小檔和一個 0.9 GB 的視覺投影檔。

### 2.2 舊的執行程式，兩個模型都載不動

原本電腦上就有 llama.cpp（負責把模型跑起來的程式），想說直接用就好。結果新版模型的架構（arch）是 2026-12-03 才剛合併進去的，手上那兩份舊版連「這是什麼模型」都認不出來。

解法是抓當天最新的 Windows CUDA 版本（b12994）。這裡有個小陷阱：新版模型在檔案裡登記的架構名稱是 `qwen4exp`，不是文件上寫的 `qwen4_moe`。用錯名字不會報錯，只會在你以為跑起來的時候，發現某個開關根本沒生效。

### 2.3 模型根本不是 20.5 GB，是 29.8 GB

計劃上寫「約 20.5 GB」。實際下載完是 <strong>29.8 GB</strong>。

多出來的不是模型本體，而是一張「用字詞組合去查的小抄」——它記錄了大量三字詞的組合，讓模型看到前兩個字就能猜到第三個字大概長什麼樣。這張小抄本身就要 11 GB。24 GB 的顯卡放 29.8 GB，數學上就是放不下。

解法不是換小模型，而是<strong>搬家</strong>：把這張最冷門的小抄放到主機記憶體，只留本體在顯卡上。

<!-- FIG1 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 486" role="img" aria-label="顯存搬家示意：29.8 GB 的模型拆成本體與大字典，大字典搬到主機記憶體" style="width:100%;height:auto;display:block">
<defs><marker id="mfbbf24" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#fbbf24"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="484.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">24 GB 的書桌，放不下 30 GB 的模型</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4 UD-IQ4_XS 實測 29.8 GB：本體 18.8 GB ＋ 一張 11 GB 的 n-gram「大字典」</text>
<text x="48" y="128" font-size="16" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 照直放：爆掉</text>
<rect x="110" y="245.60000000000002" width="120" height="158.39999999999998" rx="10" fill="none" stroke="#58a6ff" stroke-width="2"/>
<rect x="110" y="279.92" width="120" height="124.08" rx="0" fill="#3fb950" stroke="none" stroke-width="1.5"/>
<rect x="110" y="245.60000000000002" width="120" height="34.32" rx="0" fill="#fbbf24" stroke="none" stroke-width="1.5"/>
<rect x="110" y="207.32" width="120" height="38.279999999999994" rx="4" fill="#f472b6" stroke="none" stroke-width="1.5"/>
<text x="170" y="344.6" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">本體 18.8</text>
<text x="170" y="262.76" font-size="11.5" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">字典 5.2</text>
<text x="240" y="225.8" font-size="12.5" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">多出 5.8 GB</text>
<text x="240" y="264.20000000000005" font-size="12" fill="#58a6ff" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">顯卡上限 24 GB</text>
<path d="M 237 258.20000000000005 L 232 245.60000000000002" fill="none" stroke="#58a6ff" stroke-width="1.5"/>
<text x="170" y="430" font-size="13.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">29.8 GB 全部塞進顯卡</text>
<text x="480" y="128" font-size="16" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② 把大字典搬到記憶體</text>
<rect x="520" y="245.60000000000002" width="120" height="158.39999999999998" rx="10" fill="none" stroke="#58a6ff" stroke-width="2"/>
<rect x="520" y="279.92" width="120" height="124.08" rx="0" fill="#3fb950" stroke="none" stroke-width="1.5"/>
<rect x="520" y="270.02" width="120" height="9.899999999999999" rx="0" fill="#58a6ff" stroke="none" stroke-width="1.5"/>
<rect x="740" y="330" width="110" height="64" rx="8" fill="#fbbf24" stroke="none" stroke-width="1.5"/>
<text x="580" y="344.6" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">本體 18.8</text>
<text x="795" y="366" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">字典 11</text>
<text x="514" y="291" font-size="11.5" fill="#58a6ff" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">KV 1.5</text>
<path d="M 640 246 L 736 322" fill="none" stroke="#fbbf24" stroke-width="2" marker-end="url(#mfbbf24)"/>
<text x="644" y="232" font-size="12.5" fill="#fbbf24" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">-ot .*ple.*=CPU</text>
<text x="580" y="430" font-size="13.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">顯卡 20.3 / 24 GB</text>
<text x="795" y="430" font-size="13.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">主機記憶體</text>
<text x="48" y="470" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">搬完之後 GPU 峰值 21.7 GB、載入 12.5 秒，速度沒有掉——只是把最冷門的那本字典放在離 CPU 比較近的書架。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：29.8 GB 的模型拆成「本體 18.8 GB」和「11 GB 的 n-gram 大字典」。把大字典搬到主機記憶體之後，顯卡只放 20.3 GB，就塞得進 24 GB 的桌子。</figcaption>
</figure>
<!-- /FIG1 -->

## 3. 怎麼比才算公平

這種比較最容易出現的作弊（通常是無意的）就是：這一組開了加速、那一組忘了關；這一組題目短、那一組題目長。所以先立四條規矩：

1. <strong>一次只改一個變數。</strong> 要比量化就只動量化，要比 MTP 就只動 MTP，其他參數全部寫死。
2. <strong>每一項跑三次，取中位數</strong>，順便記下最大和最小值。只跑一次很容易被背景程式干擾。
3. <strong>換模型之前完全卸載</strong>，並且等顯存回到載入前的基準才跑下一組。不然前一組的殘留會讓下一組「看起來」比較吃顯存。
4. <strong>題目同一份、溫度固定 0。</strong> 溫度 0 代表「每次都選最有可能的字」，同樣的題目會得到同樣的答案，才比得出來。

還有一件事：題目的長度不是用「字數」估的，是丟給模型自己數 token，數到 1K、8K、32K 才送出去。差一個字就差幾十個 token，估的會失準。


## 4. 速度：一個「讀得快」，一個「寫得快」

<!-- FIG2 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 430" role="img" aria-label="速度對照長條圖：生成 51 對 135 對 195 tok/s，32K 讀題 3209 對 7402 tok/s" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="428.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩個數字決定體感：讀題多快、寫字多快</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一張 4090、同樣 32K 上下文，取三次中位數</text>
<text x="48" y="132" font-size="15" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">寫答案速度（tok/s，越高越好）</text>
<text x="48" y="191" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen3.8-27B</text>
<rect x="200" y="176" width="73.95" height="26" rx="5" fill="#58a6ff" stroke="none" stroke-width="1.5"/>
<text x="281.95" y="194" font-size="13" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">51</text>
<text x="48" y="243" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4-35B-A3B</text>
<rect x="200" y="228" width="195.75" height="26" rx="5" fill="#2dd4bf" stroke="none" stroke-width="1.5"/>
<text x="403.75" y="246" font-size="13" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">135</text>
<text x="48" y="295" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4 ＋ MTP</text>
<rect x="200" y="280" width="282.75" height="26" rx="5" fill="#c084fc" stroke="none" stroke-width="1.5"/>
<text x="490.75" y="298" font-size="13" fill="#c084fc" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">195</text>
<path d="M 200 160 L 200 330" fill="none" stroke="#30363d" stroke-width="1"/>
<text x="200" y="352" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每秒吐出的字塊數</text>
<text x="520" y="132" font-size="15" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">讀題速度（32K 上下文，tok/s）</text>
<text x="520" y="191" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen3.8-27B</text>
<rect x="672" y="176" width="75.4115" height="26" rx="5" fill="#58a6ff" stroke="none" stroke-width="1.5"/>
<text x="755.4115" y="194" font-size="13" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3209</text>
<text x="520" y="243" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4-35B-A3B</text>
<rect x="672" y="228" width="173.947" height="26" rx="5" fill="#2dd4bf" stroke="none" stroke-width="1.5"/>
<text x="853.947" y="246" font-size="13" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">7402</text>
<path d="M 672 160 L 672 260" fill="none" stroke="#30363d" stroke-width="1"/>
<text x="672" y="300" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">讀完 3 萬字題目的秒數：4.4 秒 vs 10.2 秒</text>
<text x="48" y="402" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4 的專家一次只叫 8 位（全部 256 位），所以「寫」快 2.6 倍；而它的混合注意力讓長題目也讀得快 2.3 倍。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：同一張卡、同樣 32K 上下文。Qwen4 寫字快 2.6 倍、讀長題目快 2.3 倍；MTP 再快 44%，代價是讀題慢一半。</figcaption>
</figure>
<!-- /FIG2 -->

三次取中位數，單位都是 tok/s：

| 項目 | Qwen4-35B-A3B | Qwen4 ＋ MTP | Qwen3.8-27B |
|---|---|---|---|
| 讀題 1K | 5744 | 4000 | 2829 |
| 讀題 8K | 7907 | 3814 | 3546 |
| 讀題 32K | 7402 | 2320 | 3209 |
| 寫字 200 字 | 136 | 195 | 51 |
| 寫字 2000 字 | 133 | 195 | 51 |
| 第一個字出現 | 0.20 秒 | 0.30 秒 | 0.40 秒 |
| 顯存峰值 | 21.7 GB | 23.8 GB | 18.9 GB |
| 載入時間 | 12.5 秒 | 12.0 秒 | 13.7 秒 |

三件值得注意的事：

第一，<strong>Qwen4 在長題目上沒有變慢</strong>。8K 是 7907、32K 是 7402，幾乎水平。27B 則是 3546 掉到 3209。這是因為兩個模型都用了「只讓少數幾層做完整注意力」的設計，長度拉長時成本長得比較慢。

第二，<strong>MTP 是拿「讀題」換「寫字」</strong>。它的做法是先偷猜下一個字，猜對就一次寫兩個。結果寫字從 135 衝到 195（快 44%），但讀題從 7907 掉到 3814——因為每一輪都要多算一次「這樣猜對不對」。所以聊天、寫程式這種「題目短、答案長」的情境開它很划算；丟一整份文件進去問問題，開了反而更慢。

第三，<strong>顯存不是愈小愈好，是「放不放得下」</strong>。27B 只用 18.9 GB，比 Qwen4 的 21.7 GB 少，但那是因為它是 dense 模型、體積本來就小；Qwen4 的 21.7 GB 已經是把 11 GB 大字典搬走之後的結果。

## 5. 品質：28 題，差在「有沒有開思考」

<!-- FIG3 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 380" role="img" aria-label="品質對照長條圖：28 題中 Qwen4 開思考 27 題、Qwen3.8 開思考 28 題" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="378.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">28 題對答案：差別只在「有沒有開思考」</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一份題庫（數學 7、程式 7、中文 6、工具 5、長文 3），溫度固定在 0</text>
<text x="48" y="147" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4 · 思考關</text>
<rect x="300" y="132" width="484.5" height="24" rx="5" fill="#2dd4bf" stroke="none" stroke-width="1.5"/>
<rect x="300" y="132" width="532" height="24" rx="10" fill="none" stroke="#30363d" stroke-width="1"/>
<text x="772.5" y="149" font-size="12.5" fill="#08141a" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">25.5</text>
<text x="300" y="172" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">錯 M5、M7；改寫題只拿半分</text>
<text x="48" y="203" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen4 · 思考開</text>
<rect x="300" y="188" width="513" height="24" rx="5" fill="#2dd4bf" stroke="none" stroke-width="1.5"/>
<rect x="300" y="188" width="532" height="24" rx="10" fill="none" stroke="#30363d" stroke-width="1"/>
<text x="801" y="205" font-size="12.5" fill="#08141a" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">27</text>
<text x="300" y="228" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">錯 T5：JSON 被思考吃掉額度、截斷</text>
<text x="48" y="259" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen3.8-27B · 思考關</text>
<rect x="300" y="244" width="484.5" height="24" rx="5" fill="#58a6ff" stroke="none" stroke-width="1.5"/>
<rect x="300" y="244" width="532" height="24" rx="10" fill="none" stroke="#30363d" stroke-width="1"/>
<text x="772.5" y="261" font-size="12.5" fill="#08141a" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">25.5</text>
<text x="300" y="284" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">錯 M1、M5；語氣題只拿半分</text>
<text x="48" y="315" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Qwen3.8-27B · 思考開</text>
<rect x="300" y="300" width="532" height="24" rx="5" fill="#58a6ff" stroke="none" stroke-width="1.5"/>
<rect x="300" y="300" width="532" height="24" rx="10" fill="none" stroke="#30363d" stroke-width="1"/>
<text x="820" y="317" font-size="12.5" fill="#08141a" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">28</text>
<text x="300" y="340" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">全對</text>
<text x="48" y="372" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">答對題數（滿分 28）。開思考幾乎都變好，但會多花一倍以上的字；關思考省時間，代價是陷阱題會咬人。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：28 題裡，四個組合的差別幾乎只在「有沒有開思考」。關掉思考兩邊都掉 2.5 分，而且錯的是同一種題型——要一步一步算的那種。</figcaption>
</figure>
<!-- /FIG3 -->

題庫五類：數學 7、程式 7、中文 6、工具與 JSON 5、長文檢索 3。能自動判斷的（算數字、比對 JSON 欄位、抓關鍵字）用程式評分；「改寫成國中生看得懂」和「改成正式語氣」這兩題由人給 0／0.5／1。

| 組合 | 數學 | 程式 | 中文 | 工具 | 長文 | 合計 |
|---|---|---|---|---|---|---|
| Qwen4 · 思考關 | 5 | 7 | 5.5 | 5 | 3 | 25.5 |
| Qwen4 · 思考開 | 7 | 7 | 6 | 4 | 3 | 27 |
| 27B · 思考關 | 5 | 7 | 5.5 | 5 | 3 | 25.5 |
| 27B · 思考開 | 7 | 7 | 6 | 5 | 3 | 28 |

<strong>最明顯的差別是「關掉思考」。</strong> 兩個模型關掉之後都掉到 25.5，而且錯的題型幾乎一樣：都是「要一步一步算」的題目。例如：

- 農夫有 17 隻羊，「除了 9 隻以外全部死掉」，剩幾隻？<strong>27B 關思考時回答 8</strong>（17 − 9），答案是 9。
- 今天是星期三，100 天後是星期幾？<strong>兩個模型關思考時都算錯</strong>（一個答星期三、一個答星期四），正確是星期五。
- 火車長 200 公尺、隧道 400 公尺、速度 20 m/s，幾秒通過？<strong>Qwen4 關思考時答 60 秒</strong>，正確是 30 秒（要加上車身自己的長度）。

開啟思考之後，這些題目全部答對，代價是<strong>平均多花一倍的字</strong>：同一份題目，Qwen4 開思考用了 88 個 token 解數學題，27B 要 170 個。

反過來，<strong>Qwen4 開思考時唯一失分的是工具題</strong>：它把「輸出 JSON」這件事想得太久，思考就把 1536 個 token 的額度吃光，JSON 寫到一半被截斷。這不是它不會，是「想太多加上額度太緊」的組合問題——把上限放寬就過了。

而 27B 開思考時 28 題全對，工具題平均用 255 個 token，和 Qwen4 的 253 差不多，但沒有被截斷。

## 6. 給一般人的三個結論

<strong>一、日常就選 Qwen4，而且把思考打開。</strong> 寫字快 2.6 倍、讀長文快 2.3 倍、答對 27／28，沒有理由不用。MTP 只在「問題短、答案長」的時候開。

<strong>二、要機器吐乾淨的 JSON 給程式接，27B 比較穩。</strong> 它 28 題全對，而且同樣答對的情況下不會突然把額度用完。如果你的流程不能改 `max_tokens`，這一點比速度重要。

<strong>三、24 GB 不是「跑不跑得動」的問題，是「要不要搬家」。</strong> Qwen4 全部 29.8 GB 一定放不下，但把 11 GB 的小抄搬到主機記憶體之後，GPU 只佔 20.3 GB，速度一點都沒掉。這招不是作弊，是官方文件就建議的用法。

## 7. 這份數據哪裡不能信

寫數字的人有義務說清楚限制：

- <strong>溫度固定在 0。</strong> 這是為了讓答案可重現，但模型卡建議的是溫度 1.0、top_p 0.95。要判斷「主觀上哪個寫得比較好看」，得用建議設定重跑。
- <strong>顯存數字含桌面殘留。</strong> 開跑時 Windows 桌面帳面上佔了 22 GB（實際可用也是 22 GB，桌面會被系統搬走），所以表上的峰值會比「乾淨的機器」高一點。要對外公布，先關瀏覽器。
- <strong>兩個量化不是完全同級。</strong> Qwen4 用 `UD-IQ4_XS`，27B 用 `Q4_0`，都是 4-bit，但動態量化通常比固定量化好一點。下一輪應該兩邊都換成同系列的 `UD-Q4_K_XL`。
- <strong>沒測到的四件事</strong>：128K 上下文（27B 光 KV cache 就要 8.6 GB，要開 q8_0 才塞得下）、多模態看圖（缺測試圖，只量到視覺投影檔多佔 1.1 GB）、30 分鐘壓力測試（看會不會降頻）、思考預算掃描（1K／4K／8K 對分數的影響）。

## 8. 原始資料

| 項目 | 位置 |
|---|---|
| Qwen4-35B-A3B 權重 | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) |
| Qwen4 GGUF（含 MTP、視覺投影） | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) |
| Qwen3.8-27B 權重 | [Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) |
| Qwen3.8 GGUF | [unsloth/Qwen3.8-27B-GGUF](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF) |
| 推論程式 | llama.cpp b12994（`qwen4` 於 2026-12-03 合併） |
| 測試腳本與原始紀錄 | 本機 `bench\`（`bench.py`、`config.json`、`questions.jsonl`、`results\*.jsonl`） |

> <strong>查證說明</strong>：所有模型檔名、檔案大小、架構名稱都在 2026-12-05 直接讀取一手來源（Hugging Face 檔案清單、下載後的 GGUF 標頭、llama.cpp 的架構表）確認；速度與分數是本機實測，三次取中位數。<br />
> <strong>封面與圖表</strong>：封面由本機 ComfyUI 的 Qwen-Image 生成（刻意不含文字）；三張圖表是手繪內嵌 SVG，因為含中文標籤的圖交給 AI 生圖會變成方塊。
