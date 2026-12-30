---
title: 把 C 編譯器搬上 GPU：gpucc 的 49 倍原理拆解
date: 2026-12-29 20:00:00
categories:
  - 技術筆記
tags:
  - gpucc
  - CUDA
  - 編譯器
  - GPU
  - Linux 核心
  - RTX 3090
  - 前綴掃描
index_img: /img/covers/gpucc-principles-zh.png
banner_img: /img/covers/gpucc-principles-zh.png
---


> 一句話：<strong>gpucc 不是把 GCC 搬上 GPU，而是把編譯裡「必須一個接一個」的部分，改寫成「可以同時做一萬件」。</strong><br />
> 作者 Kristian Klemon 用 CUDA 寫了一個 C99／GNU-C 編譯器，在 GitHub 以 MIT 釋出；RTX 3090 編完 1,648 個檔案的 Linux 6.12.6 SMP 核心只要 0.56 秒，對比 31 vCPU 的 AMD EPYC 7H12 跑 GCC 的 27.60 秒，是 49 倍。<br />
> 這篇拆的是<strong>原理</strong>：GPU 明明最不擅長分支與指標追逐，為什麼還能贏、贏在哪、又打了幾折。<br />
> 前半所有數字來自作者 repo 的 docs；<strong>2026-12-30 已在 WSL2 的 Ubuntu 24.04 加 RTX 4090 上自行建置並重測</strong>，實測與對照見 §13。

## 這篇在回答什麼

三件事：<strong>哪一段真的上了 GPU</strong>、<strong>五個讓它能平行的手法</strong>、<strong>「49 倍」打了幾折</strong>。

先給結論，後面再逐項展開：加速<strong>不是</strong>來自「GPU 每件工作做得比較快」——恰恰相反，GPU 每條通路比 CPU 核心慢一個數量級。它贏在<strong>並行的寬度</strong>：RTX 3090 有 82 個 SM、約 5,248 條整數通路，對手只有 31 條主流。再加上把工作重新設計成「同質、無依賴」，最後扣掉一些其實跟 GPU 無關的功夫（去重、不做 `-O2`）。

## 1. 逆風開局：編譯器的工作，幾乎都是 GPU 的死穴

| 編譯器在做什麼 | 為什麼 GPU 不愛 |
|---|---|
| 逐字元跑狀態機（註解、字串、跳脫） | 第 n 個字的意義取決於前面所有字 → 天生序列 |
| 遞歸下降解析、走一棵樹 | 指標追逐、深度優先，每個節點只分兩三個枝 |
| 判斷 token 類型、型別相容 | 同一個 warp 的 32 條執行緒共用一條指令流，走不同分支就得排隊重播 |
| 查符號表、查型別表 | 隨機記憶體存取，快取命中率難看 |
| 最佳化（`-O2` 起碼三十種 pass） | 每一步都要看全函式的資料流，幾乎切不開 |

所以任何「GPU 編譯器」的成績單，都不是硬體直覺的勝利，而是<strong>演算法被重新造形的勝利</strong>。

<!-- FIG1 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 430" role="img" aria-label="圖 1：CPU 與 GPU 的設計取向對照 (fig1)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="428.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一道算術，兩種機器：延遲機與吞吐機</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">CPU 把資源押在「讓一條執行緒更快」；GPU 押在「同時養很多條執行緒」</text>
<rect x="48" y="108" width="430" height="250" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="68" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">CPU：延遲優先</text>
<text x="68" y="176" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">分支預測、亂序執行、大 L1／L2</text>
<rect x="68" y="194" width="82" height="80" rx="12" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="109" y="240" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">核心</text>
<rect x="166" y="194" width="82" height="80" rx="12" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="207" y="240" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">核心</text>
<rect x="264" y="194" width="82" height="80" rx="12" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="305" y="240" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">核心</text>
<text x="68" y="300" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每個核心：1 條主流，很會猜下一步</text>
<text x="68" y="336" font-size="14" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">31 個 vCPU ＝ 31 條主流</text>
<rect x="502" y="108" width="430" height="250" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="522" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">GPU：吞吐優先</text>
<text x="522" y="176" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">82 個 SM，每個 64 條 INT32 通路</text>
<rect x="522" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="540" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="558" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="576" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="594" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="612" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="630" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="648" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="666" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="684" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="702" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="720" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="738" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="756" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="774" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="792" y="188" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="522" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="540" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="558" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="576" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="594" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="612" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="630" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="648" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="666" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="684" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="702" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="720" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="738" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="756" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="774" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="792" y="206" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="522" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="540" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="558" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="576" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="594" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="612" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="630" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="648" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="666" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="684" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="702" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="720" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="738" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="756" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="774" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="792" y="224" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="522" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="540" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="558" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="576" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="594" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="612" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="630" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="648" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="666" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="684" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="702" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="720" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="738" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="756" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="774" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="792" y="242" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="522" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="540" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="558" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="576" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="594" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="612" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="630" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="648" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="666" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="684" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="702" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="720" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="738" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="756" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="774" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="792" y="260" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="522" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="540" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="558" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="576" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="594" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="612" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="630" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="648" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="666" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="684" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="702" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="720" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="738" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="756" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="774" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="792" y="278" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<text x="522" y="308" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每條通路很笨，但一次做 5,248 件事</text>
<text x="522" y="336" font-size="14" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">5,248 條整數通路</text>
<text x="48" y="398" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">編譯「很多件互不相干的小事」剛好是 GPU 的形狀；但它沒有分支預測，warp 走錯路就整批重播。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：CPU 是延遲機（少數核心、很會猜分支），GPU 是吞吐機（5,248 條整數通路、一次做很多件）。gpucc 的成績就是「怎麼把編譯擺成後者的形狀」。</figcaption>
</figure>
<!-- /FIG1 -->

## 2. 全景：七個階段，六個在 GPU

作者在開發過程試過四種後端架構（`--arch=A|B|C|D`），預設是 D：五段式、彼此解耦的 GPU pipeline。逐階段的實測（Linux SMP，總計 514.8 ms）：

| 階段 | 關鍵手法 | 實測 |
|---|---|---:|
| Host VFS（探索標頭、去重、上傳） | 多執行緒 `open／fstat` + SIMD 找 `#`，一次 bulk `cudaMemcpy` | 5.3 ms |
| 預處理 + Multi-PCH | 共用標頭閉包只做一次、1-bit include guard、Bloom filter | 119.7 ms |
| 詞法 + tokenize + 結構索引 | 9 態 DFA 幺半群前綴掃描、CUB 基數排序 | 28.2 ms |
| 宣告分析 | 建型別／struct／bitfield、平行 BFS 剪掉不可達 `static inline` | 174.8 ms |
| 解析 → IR | 16-byte `IrOp` arena、工作竊取、巨型函式拆 `switch` | 169.1 ms |
| IR 優化 + 暫存器分配 + x86-64 編碼 | peephole、迴圈加權的 callee-saved 分配 | 14.6 ms |
| ELF64 輸出 | 平行組裝 `.o`、pinned 雙緩衝寫回 | 8.5 ms |

<!-- FIG2 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 470" role="img" aria-label="圖 2：gpucc 的管線與各階段手法 (fig2)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一條管線、七個階段：除了上傳，其餘都在 GPU 上跑</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">方框下方的小字是該階段的關鍵手法；最後一排是 host CPU 仍然負責的事</text>
<rect x="48" y="140" width="110" height="78" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="103.0" y="177.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">VFS</text>
<text x="103.0" y="199.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一次上傳</text>
<rect x="179" y="140" width="110" height="78" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="234.0" y="177.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">預處理</text>
<text x="234.0" y="199.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Multi-PCH</text>
<path d="M 160 179.0 L 176 179.0" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="310" y="140" width="110" height="78" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="365.0" y="177.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">詞法</text>
<text x="365.0" y="199.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">monoid 掃描</text>
<path d="M 291 179.0 L 307 179.0" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="441" y="140" width="110" height="78" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="496.0" y="177.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">結構索引</text>
<text x="496.0" y="199.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">基數排序</text>
<path d="M 422 179.0 L 438 179.0" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="572" y="140" width="110" height="78" rx="10" fill="#161b22" stroke="#c084fc66" stroke-width="1.5"/>
<text x="627.0" y="177.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">宣告分析</text>
<text x="627.0" y="199.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DCE BFS</text>
<path d="M 553 179.0 L 569 179.0" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="703" y="140" width="110" height="78" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="758.0" y="177.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">解析→IR</text>
<text x="758.0" y="199.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">工作竊取</text>
<path d="M 684 179.0 L 700 179.0" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="834" y="140" width="110" height="78" rx="10" fill="#161b22" stroke="#3fb95066" stroke-width="1.5"/>
<text x="889.0" y="177.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">ELF64</text>
<text x="889.0" y="199.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">平行輸出</text>
<path d="M 815 179.0 L 831 179.0" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 179 232 L 944 232" fill="none" stroke="#2dd4bf" stroke-width="1.5"/>
<path d="M 179 232 L 179 240" fill="none" stroke="#2dd4bf" stroke-width="1.5"/>
<path d="M 944 232 L 944 240" fill="none" stroke="#2dd4bf" stroke-width="1.5"/>
<text x="561" y="258" font-size="13" fill="#2dd4bf" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">GPU 內、VRAM 常駐；Linux SMP 的預處理文字 495 MB、token 1.14 億</text>
<text x="48" y="292" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">host CPU 仍然負責：</text>
<rect x="48" y="302" width="290" height="86" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="64" y="342.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">標頭探索</text>
<text x="64" y="363.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">多執行緒 open／fstat + SIMD 找 #</text>
<rect x="354" y="302" width="290" height="86" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="370" y="342.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">內嵌組譯（核心約 8%）</text>
<text x="370" y="363.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">留在 host 的 mini assembler</text>
<rect x="660" y="302" width="290" height="86" rx="10" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="676" y="342.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">連結與 .S 檔</text>
<text x="676" y="363.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">仍是 host 的 gcc／ld 收尾</text>
<text x="48" y="430" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">host 端不做任何 C 解析：去重後的原始碼一次搬進 VRAM，啟動 kernel，最後把 .o 寫回硬碟。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：七個階段裡只有「VFS 上傳」在 host；其餘六個（含 ELF64 輸出）都在 GPU。CPU 仍做標頭探索、約 8% 的內嵌組譯、.S 檔與連結。</figcaption>
</figure>
<!-- /FIG2 -->

注意最後一列不等於「全部」：連結、`.S` 檔、還有約 8% 含複雜 GNU inline asm 的核心函式，仍然交給 host（作者在 host 內建一台組譯器，不 fork `/usr/bin/as`）。

## 3. 技巧一：把「狀態機」換成「幺半群 + 前綴掃描」

C 的詞法分析是一個 9 狀態的自動機：普通、`//` 註解、`/*` 註解、字串、字元、跳脫……你看到一個 `"` 是不是字串開頭，取決於前面是否在註解裡；而是否在註解裡，又取決於更前面有沒有 `/*`。

gpucc 的改寫是：把「一個字元」升級成「一整段 32 位元組」，然後換一個問題——

> 不要問「這一段結束時是什麼狀態」，要問「<strong>從 9 種狀態的任一種進來，這一段會把我帶到哪裡</strong>」。

這段文字就變成一個函數 f：`{0..8} → {0..8}`。而這種函數有一個禮物：<strong>合成滿足結合律</strong>。先算 c0 再算 c1，跟先算 c1 再算 c0 的「合併」，結果一樣；所以你可以任意分組、任意配對，怎麼切都不會算錯。

實作上更省：9 個輸出各 4 bit，共 36 bit，剛好塞進一個 `uint64_t`。於是「合併兩段」就是一次查表，而查表可以平行。用 work-efficient 前綴掃描（Blelloch），<strong>O(n) 的工作量、O(log n) 的深度</strong>：原本要走 n 步的事，現在只要 log n 輪。

實測吞吐：DFA 掃描 122–141 GB/s，大約是 936 GB/s 理論頻寬的 14%——考慮到每段要做 9 次查表，這個數字算合理。

代價要講清楚：同一件事的<strong>總工作量變大約 10 倍</strong>。在 CPU 上這會變慢，但 GPU 的 ALU 本來就空著；它換掉的是「延遲」，不是「吞吐」。

<!-- FIG3 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 560" role="img" aria-label="圖 3：9 態掃描與幺半群前綴掃描 (fig3)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="558.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">把序列的狀態機，換成可以同時算的「幺半群 + 前綴掃描」</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">重點不是變快，是讓「必須等前一步」這件事從演算法裡消失</text>
<rect x="48" y="120" width="432" height="250" rx="12" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="68" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">序列掃描：深度 n</text>
<rect x="64" y="190" width="80" height="52" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="104.0" y="221.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c0</text>
<rect x="164" y="190" width="80" height="52" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="204.0" y="221.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c1</text>
<path d="M 146 216 L 161 216" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="264" y="190" width="80" height="52" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="304.0" y="221.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c2</text>
<path d="M 246 216 L 261 216" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="364" y="190" width="80" height="52" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="404.0" y="221.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c3</text>
<path d="M 346 216 L 361 216" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="64" y="274" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">狀態要一步一步傳：深度 = n</text>
<text x="64" y="306" font-size="13" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">5,248 條通路有 5,247 條在等</text>
<rect x="500" y="120" width="432" height="250" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="520" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">平行前綴掃描：深度 log n</text>
<rect x="516" y="292" width="76" height="40" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="554.0" y="316.68" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c0</text>
<rect x="604" y="292" width="76" height="40" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="642.0" y="316.68" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c1</text>
<rect x="692" y="292" width="76" height="40" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="730.0" y="316.68" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c2</text>
<rect x="780" y="292" width="76" height="40" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="818.0" y="316.68" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">c3</text>
<rect x="542" y="232" width="112" height="38" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="598.0" y="255.68" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">合併 0+1</text>
<rect x="718" y="232" width="112" height="38" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="774.0" y="255.68" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">合併 2+3</text>
<rect x="606" y="172" width="160" height="38" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="686.0" y="195.68" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">全部合併 0+1+2+3</text>
<path d="M 554 291 L 598 272" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 642 291 L 598 272" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 730 291 L 774 272" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 818 291 L 774 272" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 598 231 L 686 212" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 774 231 L 686 212" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="516" y="356" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">各自算好「9 進 9 出」的表，再兩兩合併</text>
<rect x="48" y="392" width="884" height="150" rx="12" fill="#161b22" stroke="#c084fc66" stroke-width="1.5"/>
<text x="68" y="428" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一個 chunk 的貢獻 ＝ 一個 uint64</text>
<text x="68" y="452" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">低 36 bit：9 個狀態的輸出，各 4 bit</text>
<rect x="68" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="86" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0</text>
<rect x="104" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="122" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1</text>
<rect x="140" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="158" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2</text>
<rect x="176" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="194" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3</text>
<rect x="212" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="230" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4</text>
<rect x="248" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="266" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">5</text>
<rect x="284" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="302" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">6</text>
<rect x="320" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="338" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">7</text>
<rect x="356" y="466" width="36" height="34" rx="6" fill="#1c2230" stroke="#c084fc55" stroke-width="1.5"/>
<text x="374" y="524" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">8</text>
<rect x="392" y="466" width="200" height="34" rx="6" fill="#1c2230" stroke="#c084fc22" stroke-width="1.5"/>
<text x="492" y="488" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">剩下 28 bit</text>
<text x="630" y="462" font-size="12.5" fill="#e6edf3" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">合併 c_i 與 c_j：s → g(s) → f(g(s))</text>
<text x="630" y="488" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">結合律成立 → 任意分組都行</text>
<text x="630" y="514" font-size="13" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 只需 log n 輪並行合併</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：每個 32 位元組的小段先獨立算出「9 種進入狀態 → 9 種離開狀態」的轉移表，合成滿足結合律，所以只要 log n 輪就能解出所有位置的狀態。</figcaption>
</figure>
<!-- /FIG3 -->

容易被忽略的一點：詞法分析只佔總時間的 <strong>5.5%</strong>。它之所以關鍵，是因為它是整條管線的守門員——不做平行，後面 90% 再快都得排隊等它。

## 4. 技巧二：先建索引，再跳過

宣告分析要處理的是「哪個名字是什麼型別、struct 怎麼排版、哪些函式是 `static inline`」。這些工作本身平行不起來，但其中一大半（函式體）可以整段跳過。

要跳過，得先知道哪裡跳。gpucc 的做法很土也很聰明：

1. 對整份 token 流做一次花括號深度的<strong>前綴和</strong>（向量化的兩趟掃描）；
2. 用 `cub::DeviceRadixSort` 對 `(tu_id, depth)` 做基數排序，配出每個 `{` 對應的 `}`；
3. 得出一張 O(1) 查詢的配對表 `d_match[]`。

有了它，宣告分析「看到 `{` 就直接跳到配對的 `}`」。這不只是省了幾個 if，而是把「一棵樹的遞歸走訪」拆成「索引 + 扇出」兩個各自平行的工作——所以「宣告」與「函式體」可以變成兩個互不相依的 kernel。

<!-- FIG4 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 420" role="img" aria-label="圖 4：結構索引與 O(1) 跳過函式體 (fig4)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="418.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">先建索引，再跳過：O(1) 知道每個大括號配對到哪裡</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩趟向量化掃描算深度，再用 CUB 基數排序把 (tu_id, depth) 配成表</text>
<rect x="48" y="120" width="432" height="200" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="68" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 算深度：一趟前綴和</text>
<text x="68" y="176" font-size="13" fill="#e6edf3" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">void f(void) {</text>
<text x="460" y="176" font-size="13" fill="#58a6ff" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1</text>
<text x="68" y="202" font-size="13" fill="#e6edf3" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">    if (x) { g(); }</text>
<text x="460" y="202" font-size="13" fill="#58a6ff" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2</text>
<text x="68" y="228" font-size="13" fill="#e6edf3" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">    h();</text>
<text x="460" y="228" font-size="13" fill="#58a6ff" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1</text>
<text x="68" y="254" font-size="13" fill="#e6edf3" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">}</text>
<text x="460" y="254" font-size="13" fill="#58a6ff" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0</text>
<text x="68" y="292" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">深度 = 前面所有 { 與 } 的前綴和</text>
<path d="M 482 220 L 498 220" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="500" y="120" width="432" height="200" rx="12" fill="#161b22" stroke="#c084fc66" stroke-width="1.5"/>
<text x="520" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② 配對表：看到就直接跳</text>
<text x="520" y="176" font-size="13" fill="#e6edf3" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">d_match[ 6] = 34</text>
<text x="520" y="202" font-size="13" fill="#e6edf3" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">d_match[34] =  6</text>
<text x="520" y="238" font-size="13" fill="#c084fc" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">decl pass：看到 { 就跳到 }</text>
<text x="520" y="266" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">整個函式體一個字都不讀</text>
<text x="48" y="352" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">有了配對表，「宣告」與「函式體」就變成兩個互不相依的 kernel。</text>
<text x="48" y="380" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">前者 O(1) 跳過函式體，後者拿到函式清單後整批平行——這一步就是把樹的遞歸走訪拆成「索引 + 扇出」。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：先把花括號配對表算出來，宣告分析就能 O(1) 跳過整個函式體；「宣告」與「函式體」因此可以拆成兩個互不相依、完全資料平行的 kernel。</figcaption>
</figure>
<!-- /FIG4 -->

## 5. 技巧三：平行的單位，不是「檔案」

最直覺的 GPU 編譯器寫法：一個翻譯單元（`.c` 檔）配一條 CUDA 執行緒。作者的 `--arch=A` 正是這樣，結果很慘，文件裡直接寫 severe intra-warp SIMT divergence。

理由很具體：一個 warp 的 32 條執行緒<strong>共用一條指令流</strong>。32 條執行緒跑 32 份完全不同的程式碼，就只能排隊重播，有效吞吐掉到跟一條執行緒差不多。

真正能用的切法是反過來：<strong>一個函式交給一個 warp 或 block</strong>（指令流同質），再用工作竊取把函式派給空閒的 SM。巨型函式（例如 SQLite 的 `sqlite3VdbeExec`，一個幾千行的 `switch`）再把各 case 拆給不同 worker。另外，在產生程式碼前先用 GPU 平行 BFS 剪掉不可達的 `static inline`——146 萬行裡只有 134,353 個函式是活的。

<!-- FIG5 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 450" role="img" aria-label="圖 5：SIMT divergence 與工作單位 (fig5)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="448.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">平行的單位是什麼，決定你會不會被 SIMT 懲罰</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一個 warp 的 32 條執行緒共用一條指令流：走不同分支就要排隊重播</text>
<rect x="48" y="120" width="432" height="220" rx="12" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="68" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">架構 A：1 條執行緒跑 1 個檔案</text>
<rect x="68" y="172" width="13" height="13" rx="3" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<rect x="86" y="172" width="13" height="13" rx="3" fill="#fbbf24" stroke="none" stroke-width="0"/>
<rect x="104" y="172" width="13" height="13" rx="3" fill="#c084fc" stroke="none" stroke-width="0"/>
<rect x="122" y="172" width="13" height="13" rx="3" fill="#f472b6" stroke="none" stroke-width="0"/>
<rect x="140" y="172" width="13" height="13" rx="3" fill="#58a6ff" stroke="none" stroke-width="0"/>
<rect x="158" y="172" width="13" height="13" rx="3" fill="#3fb950" stroke="none" stroke-width="0"/>
<rect x="176" y="172" width="13" height="13" rx="3" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<rect x="194" y="172" width="13" height="13" rx="3" fill="#fbbf24" stroke="none" stroke-width="0"/>
<rect x="212" y="172" width="13" height="13" rx="3" fill="#c084fc" stroke="none" stroke-width="0"/>
<rect x="230" y="172" width="13" height="13" rx="3" fill="#f472b6" stroke="none" stroke-width="0"/>
<rect x="248" y="172" width="13" height="13" rx="3" fill="#58a6ff" stroke="none" stroke-width="0"/>
<rect x="266" y="172" width="13" height="13" rx="3" fill="#3fb950" stroke="none" stroke-width="0"/>
<rect x="284" y="172" width="13" height="13" rx="3" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<rect x="302" y="172" width="13" height="13" rx="3" fill="#fbbf24" stroke="none" stroke-width="0"/>
<rect x="320" y="172" width="13" height="13" rx="3" fill="#c084fc" stroke="none" stroke-width="0"/>
<rect x="338" y="172" width="13" height="13" rx="3" fill="#f472b6" stroke="none" stroke-width="0"/>
<rect x="68" y="190" width="13" height="13" rx="3" fill="#58a6ff" stroke="none" stroke-width="0"/>
<rect x="86" y="190" width="13" height="13" rx="3" fill="#3fb950" stroke="none" stroke-width="0"/>
<rect x="104" y="190" width="13" height="13" rx="3" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<rect x="122" y="190" width="13" height="13" rx="3" fill="#fbbf24" stroke="none" stroke-width="0"/>
<rect x="140" y="190" width="13" height="13" rx="3" fill="#c084fc" stroke="none" stroke-width="0"/>
<rect x="158" y="190" width="13" height="13" rx="3" fill="#f472b6" stroke="none" stroke-width="0"/>
<rect x="176" y="190" width="13" height="13" rx="3" fill="#58a6ff" stroke="none" stroke-width="0"/>
<rect x="194" y="190" width="13" height="13" rx="3" fill="#3fb950" stroke="none" stroke-width="0"/>
<rect x="212" y="190" width="13" height="13" rx="3" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<rect x="230" y="190" width="13" height="13" rx="3" fill="#fbbf24" stroke="none" stroke-width="0"/>
<rect x="248" y="190" width="13" height="13" rx="3" fill="#c084fc" stroke="none" stroke-width="0"/>
<rect x="266" y="190" width="13" height="13" rx="3" fill="#f472b6" stroke="none" stroke-width="0"/>
<rect x="284" y="190" width="13" height="13" rx="3" fill="#58a6ff" stroke="none" stroke-width="0"/>
<rect x="302" y="190" width="13" height="13" rx="3" fill="#3fb950" stroke="none" stroke-width="0"/>
<rect x="320" y="190" width="13" height="13" rx="3" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<rect x="338" y="190" width="13" height="13" rx="3" fill="#fbbf24" stroke="none" stroke-width="0"/>
<text x="68" y="240" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">32 條執行緒跑 32 份不同的程式碼</text>
<text x="68" y="266" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">warp 內每條執行緒走不同分支</text>
<text x="68" y="302" font-size="14" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">後果：divergence，架構 A 被放棄</text>
<rect x="500" y="120" width="432" height="220" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="520" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">架構 D：一個函式交給一個 warp</text>
<rect x="520" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="538" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="556" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="574" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="592" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="610" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="628" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="646" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="664" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="682" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="700" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="718" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="736" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="754" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="772" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="790" y="172" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="520" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="538" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="556" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="574" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="592" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="610" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="628" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="646" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="664" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="682" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="700" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="718" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="736" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="754" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="772" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<rect x="790" y="190" width="13" height="13" rx="3" fill="#1f7a72" stroke="none" stroke-width="0"/>
<text x="520" y="240" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一份函式、同一條指令流</text>
<text x="520" y="266" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">工作竊取：哪個 SM 空閒就領下一個</text>
<text x="520" y="302" font-size="14" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">單位夠粗，才吃得到 82 個 SM</text>
<rect x="48" y="366" width="884" height="62" rx="12" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="68" y="402" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">巨型函式再切一層：sqlite3VdbeExec 的 switch 各 case 拆給不同 worker</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 5：一個 warp 只能走一條路。1 條執行緒 1 個檔案（架構 A）會嚴重分岔；真正能用的是「一個函式交給一個 warp／block」加分派工作，巨型函式再把 switch 的 case 拆開。</figcaption>
</figure>
<!-- /FIG5 -->

## 6. 技巧四：去重（跟 GPU 無關，但功勞很大）

Linux 核心每個 `.c` 檔都含一大堆相同標頭。1,648 個檔案、預處理後 495.5 MB——<strong>同一份文字被反覆處理</strong>。

gpucc 的 Multi-PCH：找出各翻譯單元共用的標頭閉包（K ≤ 20 個錨點），<strong>只預處理、只解析宣告一次</strong>，然後把狀態克隆給每個 TU。冷啟動要多花約 222 ms 建表，但熱 daemon 之後幾乎免費。再加上三個小去重：include guard 用 1 bit 跳過、每個 TU 一個 Bloom filter、pass 0 先把 `IS_ENABLED(CONFIG_*)` 折成常數（展開前就省掉）。

<!-- FIG6 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 460" role="img" aria-label="圖 6：Multi-PCH 去重 (fig6)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="458.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">去重：1,648 個檔案裡，同一份標頭被處理了 1,648 次</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Multi-PCH（K ≤ 20）：共用標頭閉包只預處理＋解析宣告一次，再克隆給每個 TU</text>
<rect x="48" y="120" width="432" height="262" rx="12" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="68" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒有 PCH：每個 TU 各自重做</text>
<rect x="68" y="176" width="60" height="66" rx="8" fill="#1c2230" stroke="#f472b666" stroke-width="1.5"/>
<text x="98" y="214" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">標頭</text>
<rect x="68" y="250" width="60" height="26" rx="8" fill="#1c2230" stroke="#7d859066" stroke-width="1.5"/>
<text x="98" y="267" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">本檔</text>
<rect x="148" y="176" width="60" height="66" rx="8" fill="#1c2230" stroke="#f472b666" stroke-width="1.5"/>
<text x="178" y="214" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">標頭</text>
<rect x="148" y="250" width="60" height="26" rx="8" fill="#1c2230" stroke="#7d859066" stroke-width="1.5"/>
<text x="178" y="267" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">本檔</text>
<rect x="228" y="176" width="60" height="66" rx="8" fill="#1c2230" stroke="#f472b666" stroke-width="1.5"/>
<text x="258" y="214" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">標頭</text>
<rect x="228" y="250" width="60" height="26" rx="8" fill="#1c2230" stroke="#7d859066" stroke-width="1.5"/>
<text x="258" y="267" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">本檔</text>
<rect x="308" y="176" width="60" height="66" rx="8" fill="#1c2230" stroke="#f472b666" stroke-width="1.5"/>
<text x="338" y="214" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">標頭</text>
<rect x="308" y="250" width="60" height="26" rx="8" fill="#1c2230" stroke="#7d859066" stroke-width="1.5"/>
<text x="338" y="267" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">本檔</text>
<text x="68" y="312" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一份標頭文字，被重複處理 1,648 次</text>
<text x="68" y="340" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">預處理後總計 495.5 MB</text>
<rect x="500" y="120" width="432" height="262" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="520" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">gpucc：做一次，再克隆</text>
<rect x="650" y="176" width="150" height="56" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="725.0" y="202.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">共用標頭閉包</text>
<text x="725.0" y="224.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">只算一次</text>
<path d="M 725 232 L 725 252" fill="none" stroke="#2dd4bf" stroke-width="1.5"/>
<path d="M 560 252 L 860 252" fill="none" stroke="#2dd4bf" stroke-width="1.5"/>
<path d="M 560 253 L 560 284" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 660 253 L 660 284" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 760 253 L 760 284" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 860 253 L 860 284" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="520" y="286" width="80" height="40" rx="8" fill="#1c2230" stroke="#2dd4bf55" stroke-width="1.5"/>
<text x="560" y="311" font-size="12.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TU0</text>
<rect x="620" y="286" width="80" height="40" rx="8" fill="#1c2230" stroke="#2dd4bf55" stroke-width="1.5"/>
<text x="660" y="311" font-size="12.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TU1</text>
<rect x="720" y="286" width="80" height="40" rx="8" fill="#1c2230" stroke="#2dd4bf55" stroke-width="1.5"/>
<text x="760" y="311" font-size="12.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TU2</text>
<rect x="820" y="286" width="80" height="40" rx="8" fill="#1c2230" stroke="#2dd4bf55" stroke-width="1.5"/>
<text x="860" y="311" font-size="12.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TU3</text>
<text x="882" y="242" font-size="12" fill="#2dd4bf" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">克隆</text>
<text x="520" y="344" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">冷啟動建表多花約 222 ms（SMP）</text>
<text x="520" y="368" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">熱 daemon 之後幾乎免費</text>
<text x="48" y="412" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">另外三個小去重：include guard 用 1 bit 跳過、每個 TU 一個 Bloom filter、</text>
<text x="48" y="438" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">pass 0 先把 IS_ENABLED(CONFIG_*) 折疊成常數，展開前就省掉。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 6：gcc 每個 TU 都重新預處理同一份標頭；gpucc 把共用閉包只做一次、狀態克隆給各 TU（K ≤ 20 個錨點）。這一步跟 GPU 無關，但功勞很大。</figcaption>
</figure>
<!-- /FIG6 -->

## 7. 技巧五：整趟只搬兩次

PCIe 很慢。所以 host 端先做完所有 I/O：多執行緒 `open／fstat／read`，用 SIMD 掃 `#` 走 BFS 找出所有標頭、去重，然後<strong>一次</strong> bulk `cudaMemcpy` 整批搬進 VRAM（5.3 ms）。之後 SMP 跑了 3 輪 wave，那份 VFS 一直常駐。最後 D2H 用 pinned memory 雙緩衝、非同步寫盤（24.3 ms）。

順帶一個影響很大的小設計：<strong>常駐 daemon</strong>。CUDA 冷啟動要 150–300 ms 的 driver／context 初始化，比整個編譯還久。`gpucc-client` 是 18 KB 的純 C 小程式，走 Unix socket（IPC < 0.5 ms），把工作丟給一直留在 VRAM 的 daemon。

<!-- FIG7 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 460" role="img" aria-label="圖 7：VRAM 常駐與 I/O 攤平 (fig7)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker><marker id="m2dd4bf" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#2dd4bf"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="458.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">整趟只搬兩次：一次上去、一次下來</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">PCIe 很慢，所以設計目標是搬最少次、每次搬最多，其餘時間都留在 VRAM</text>
<rect x="48" y="120" width="370" height="250" rx="12" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="68" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">HOST（CPU）</text>
<rect x="68" y="180" width="160" height="56" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="148.0" y="206.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原始碼 + 標頭</text>
<text x="148.0" y="228.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">去重後 14 MB</text>
<text x="68" y="268" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">多執行緒 open／fstat／read</text>
<text x="68" y="294" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">SIMD memchr('#') 走 BFS 找標頭</text>
<text x="68" y="320" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一次 cudaMemcpy 整批上傳</text>
<text x="68" y="346" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">D2H：pinned 雙緩衝、非同步寫盤</text>
<rect x="562" y="120" width="370" height="250" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="582" y="156" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">GPU（VRAM）</text>
<rect x="582" y="180" width="160" height="56" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="662.0" y="206.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">VRAM 常駐 VFS</text>
<text x="662.0" y="228.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">495 MB</text>
<text x="582" y="268" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">跨 wave 常駐：SMP 跑 3 輪不用重傳</text>
<text x="582" y="294" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">token 陣列 1.14 億個（SoA）</text>
<text x="582" y="320" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">daemon：CUDA context 常駐</text>
<text x="582" y="346" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">省下每次 150–300 ms 的初始化</text>
<path d="M 424 192 L 556 192" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="490" y="182" font-size="12" fill="#7d8590" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">H2D 5.3 ms</text>
<path d="M 556 232 L 424 232" fill="none" stroke="#2dd4bf" stroke-width="2" marker-end="url(#m2dd4bf)"/>
<text x="490" y="254" font-size="12" fill="#2dd4bf" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">D2H 24.3 ms</text>
<text x="48" y="410" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">全程只有兩次跨 PCIe 的搬運：5.3 ms 上去、24.3 ms 回來；其餘時間 kernel 都在 VRAM 內互相讀寫。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 7：host 端先用多執行緒探索標頭、去重，再一次搬進 VRAM（5.3 ms）；之後 3 輪 wave 都直接重用，最後雙緩衝寫回（24.3 ms）。</figcaption>
</figure>
<!-- /FIG7 -->

## 8. 反推：49 倍是怎麼除出來的

用最粗的算法，看加速的來源怎麼分配。

- gcc 花了 27.60 秒 × 31 vCPU ≈ <strong>855 核秒</strong>。
- gpucc 的 GPU 時間是 <strong>0.515 秒</strong>。
- 855 ÷ 0.515 ≈ <strong>1,660 核當量</strong>：要 1,660 個核心才追得上那個 0.515 秒。

而 RTX 3090 有 82 個 SM × 64 條 INT32 通路 = <strong>5,248 條</strong>。1,660 ÷ 5,248 ≈ 32%，也就是 GPU 只用到約三分一的等效效率，就已經贏了。

反過來看更清楚：如果把同一套編譯器「直覺地」搬上 GPU（1 TU 一條執行緒），等效效率大約 1%，那就只有 1.7 倍。所以<strong>真正的乘數是寬度，演算法只是把寬度的利用率從 1% 拉到 32%</strong>。

<!-- FIG8 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 420" role="img" aria-label="圖 8：49 倍反推的三條對照 (fig8)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="418.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">49 倍是怎麼除出來的</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">用總工作量反推：不是 GPU 每件做得更快，是它同時做很多件（橫條為對數刻度）</text>
<text x="48" y="174" font-size="14" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">EPYC 7H12（31 vCPU）</text>
<rect x="400" y="150" width="35.49450772732475" height="36" rx="6" fill="#fbbf24" stroke="none" stroke-width="0"/>
<text x="445.49450772732473" y="174" font-size="13" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">31 條主流</text>
<text x="48" y="244" font-size="14" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">gpucc 實際達到的等效並行度</text>
<rect x="400" y="220" width="356.14908084613927" height="36" rx="6" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<text x="766.1490808461392" y="244" font-size="13" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1,660 核當量</text>
<text x="48" y="314" font-size="14" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">RTX 3090 的 INT32 通路總數</text>
<rect x="400" y="290" width="448.8698226327007" height="36" rx="6" fill="#58a6ff" stroke="none" stroke-width="0"/>
<text x="858.8698226327007" y="314" font-size="13" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">5,248 條通路</text>
<text x="48" y="362" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">855 核秒（gcc -O2 27.60 s × 31 vCPU）÷ 0.515 秒（gpucc 的 GPU 時間）＝ 1,660 核當量</text>
<text x="48" y="390" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1,660 ÷ 5,248 ≈ 32%：GPU 只發揮了大約三分一的等效效率，已經足夠贏。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 8：用總工作量反推，gpucc 的 0.515 秒需要 1,660 個核心的當量；而 3090 有 5,248 條整數通路，等於只用到約三分之一。</figcaption>
</figure>
<!-- /FIG8 -->

## 9. 錢到底花在哪

<!-- FIG9 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 420" role="img" aria-label="圖 9：Linux SMP 逐階段耗時堆疊條 (fig9)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="418.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">錢到底花在哪：Linux SMP 的 514.8 ms</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">六個 GPU 階段的實測佔比；上傳 5.3 ms 與寫回 24.3 ms 另外算</text>
<rect x="48.0" y="140" width="205.54545454545456" height="54" rx="3" fill="#2dd4bf" stroke="none" stroke-width="0"/>
<rect x="253.54545454545456" y="140" width="48.42424242424243" height="54" rx="3" fill="#58a6ff" stroke="none" stroke-width="0"/>
<rect x="301.969696969697" y="140" width="300.1616161616162" height="54" rx="3" fill="#c084fc" stroke="none" stroke-width="0"/>
<rect x="602.1313131313132" y="140" width="290.3737373737374" height="54" rx="3" fill="#fbbf24" stroke="none" stroke-width="0"/>
<rect x="892.5050505050506" y="140" width="25.070707070707073" height="54" rx="3" fill="#3fb950" stroke="none" stroke-width="0"/>
<rect x="917.5757575757576" y="140" width="14.595959595959597" height="54" rx="3" fill="#f472b6" stroke="none" stroke-width="0"/>
<circle cx="64" cy="245" r="7" fill="#2dd4bf"/>
<text x="84" y="250" font-size="13.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">預處理 + Multi-PCH　119.7 ms（23.3%）</text>
<circle cx="64" cy="281" r="7" fill="#58a6ff"/>
<text x="84" y="286" font-size="13.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">詞法 + token + 索引　28.2 ms（5.5%）</text>
<circle cx="64" cy="317" r="7" fill="#c084fc"/>
<text x="84" y="322" font-size="13.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">宣告分析 + 排序　174.8 ms（34.0%）</text>
<circle cx="520" cy="245" r="7" fill="#fbbf24"/>
<text x="540" y="250" font-size="13.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">解析 → IR　169.1 ms（32.8%）</text>
<circle cx="520" cy="281" r="7" fill="#3fb950"/>
<text x="540" y="286" font-size="13.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">IR 優化 + 降階　14.6 ms（2.8%）</text>
<circle cx="520" cy="317" r="7" fill="#f472b6"/>
<text x="540" y="322" font-size="13.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">ELF64 輸出　8.5 ms（1.7%）</text>
<text x="48" y="352" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">詞法＋索引合計只佔 5.5%：真正的成本在預處理、宣告分析、解析。</text>
<text x="48" y="380" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以「前綴掃描」的價值不是省時間，而是把這 5% 從序列變成平行，不擋住後面 90%。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 9：Linux SMP 的 514.8 ms 裡，前處理 23%、宣告 34%、解析 33%，詞法加索引只有 5.5%。</figcaption>
</figure>
<!-- /FIG9 -->

| 階段 | 時間 | 佔比 |
|---|---:|---:|
| 預處理 + Multi-PCH | 119.7 ms | 23.3% |
| 詞法 + tokenize + 索引 | 28.2 ms | 5.5% |
| 宣告分析 + 排序 | 174.8 ms | 34.0% |
| 解析 → IR | 169.1 ms | 32.8% |
| IR 優化 + 降階 | 14.6 ms | 2.8% |
| ELF64 輸出 | 8.5 ms | 1.7% |
| 合計 | 514.8 ms | 100% |

## 10. 「49 倍」的五個折扣

1. <strong>熱身 vs 冷啟動</strong>：0.56 秒是熱 daemon。冷啟動 1.10 秒（約 25 倍），Multi-PCH 冷建再加約 222 ms。gcc 沒有對應的常駐紅利。
2. <strong>最佳化等級不對等</strong>：Linux 內核要 `-O2` 才編得動（`BUILD_BUG_ON`），gpucc 只有 `-O0`／`-O1` 等級（peephole 加迴圈加權的暫存器分配，沒有 inlining、沒有迴圈最佳化）。也就是說 gcc 其實做了更多工作。
3. <strong>產物品質</strong>：執行期比 `gcc -O2` 慢 2–7 倍（Lua `fib(32)`：0.908 秒對 0.198 秒；mbedTLS SHA-256：0.674 秒對 0.093 秒），體積也大（SQLite 的 `.text` 2,411 KB 對 1,216 KB）。
4. <strong>不是整個 build</strong>：完整 Kbuild `make -j32` 是 54.5 秒（SMP），不是 27.6 秒。連結、`.S` 檔、約 8% 含複雜 GNU inline asm 的函式都還在 CPU。
5. <strong>平台與語言</strong>：只支援 Linux x86_64 host 加 NVIDIA GPU（sm_75 以上）、C99／GNU-C，診斷訊息極弱；是一人概念驗證，數字是作者自報、未經第三方覆核。

## 11. 這五個技巧可以搬去哪裡

| 手法 | 可轉移的場景 | 前提 |
|---|---|---|
| 幺半群 + 前綴掃描 | 任何 DFA 掃描：JSON／CSV 解析、正則、log 過濾 | 狀態數少、轉移可編碼成定長整數 |
| 先建索引再跳過 | 掃全檔找特定結構（括號、縮排、區塊） | 結構能用前綴和或排序算出來 |
| 工作單位粗到整條指令流同質 | 任何 SIMT 移植 | 千萬不要「一筆資料一執行緒」硬上 |
| 去重（Multi-PCH） | 問自己：這份工作是不是在做第 1,648 次 | — |
| 常駐與批量搬運 | I/O 貴、初始化貴的場合 | — |

什麼時候它會輸：<strong>真正的語意相依</strong>——符號解析、型別推導、跨翻譯單元。這也是為什麼作者的 roadmap 還把「GPU 原生連結」列成未勾的待辦。

## 12. 參考與查證

| 項目 | 連結 | 內容 |
|---|---|---|
| gpucc（MIT 授權） | [kklemon/gpucc](https://github.com/kklemon/gpucc) | 功能、基準表、限制、roadmap |
| 架構文件 | [docs/architecture.md](https://github.com/kklemon/gpucc/blob/master/docs/architecture.md) | 四種後端架構、VFS、Multi-PCH、9 態 DFA 幺半群 |
| 基準數據 | [docs/benchmarks.md](https://github.com/kklemon/gpucc/blob/master/docs/benchmarks.md) | 冷／熱時間、逐階段拆解、產物品質 |
| Daemon | [docs/daemon.md](https://github.com/kklemon/gpucc/blob/master/docs/daemon.md) | 常駐模式與 `gpucc-client` |
| 核心開機 | [docs/linux-kernel.md](https://github.com/kklemon/gpucc/blob/master/docs/linux-kernel.md) | QEMU 開機與核心 ABI 細節 |

> <strong>查證說明</strong>：2026-12-29 直接讀 repo 的 README 與 docs，數字逐條對照原表格；<br />
> 2026-12-30 已在 WSL2 Ubuntu 24.04 ＋ RTX 4090 上自行建置並重跑基準（commit 15c7fcf），實測見 §13。<br />
> 作者自報的數字已在 §13 重現：`.text` 差 <0.5%、熱啟動更快、冷啟動多 0.3 秒（WSL2 的 CUDA context）。

> <strong>圖表與封面</strong>：文中九張圖表全部是手繪內嵌 SVG（深色圖卡、每個標籤都是真的 `<text>`）；<br />
> 帶中文標籤的圖交給 AI 生圖只會崩成方塊，所以圖表走 SVG。封面已換成 Qwen-Image 2.1 的無文字意境圖（seed 7303：一整片平行小方塊陣列，一道光脈衝斜掃過去）。

## 13. 本機重跑（2026-12-30，RTX 4090 ＋ WSL2 Ubuntu 24.04）

上面 §1–§12 的數字全部來自作者 repo 的 docs。2026-12-30 我在自己的機器上把 gpucc 建起來、重跑了一輪，環境同作者唔同：<strong>Windows 11 之上的 WSL2（Ubuntu 24.04.5）</strong>，唔係裸機 Linux。

| 項目 | 值 |
|---|---|
| GPU | RTX 4090，24,564 MiB，sm_89（compute_cap 8.9）|
| Driver | KMD 621.47／NVIDIA-SMI 620.85.01 |
| CUDA Toolkit | 12.9.86（nvcc `release 12.9, V12.9.86`；NVIDIA wsl-ubuntu repo，冇裝任何 Linux 驅動）|
| gcc／clang | 13.3.0／18.1.3 |
| CPU | i7-13700K，24 邏輯核 |
| Kernel／OS | 6.18.58.1-microsoft-standard-WSL2／Ubuntu 24.04.5 LTS |
| RAM | 31 GiB |
| gpucc commit | 15c7fcf（2026-12-27，initial commit）|

`make -j24`：<strong>250.80 秒、rc=0、零警告</strong>；時間幾乎全在 `ptxas -O2/-O3`（`arch_abc.cu`、`arch_d.cu` 兩個 kernel，各 100% CPU 跑兩三分鐘）。`make test`：<strong>rc=0、2.54 秒</strong>——C99 torture <strong>39 通過 0 失敗</strong>、kernel features ALL PASSED、inline-asm ALL PASSED。`gpucc-client` 有編出（17,608 B），`--help` 正常，`return 42` 煙霧測試 exit=42。

撞到一個坑：Makefile 靠 `nvidia-smi` 偵測 sm 版本，但 WSL 的 `nvidia-smi` 在 `/usr/lib/wsl/lib`，非 login shell 的 PATH 冇佢 → 會靜靜退化成 `-arch=sm_75`。加返 PATH 才偵測到 `sm_89`，重建。

<strong>冷啟動 vs 熱啟動</strong>（wall clock，每項 3 跑；`--arch=D --profile`，batch size 跟作者 `scripts/bench.py`）：

| 目標 | 檔案 | 冷（3 跑，秒） | 冷中位數 | 熱（3 跑，秒） | 熱中位數 | 作者冷 | 作者熱 |
|---|---:|---|---:|---|---:|---:|---:|
| c99_torture | 1 | 0.6413／0.5123／0.5231 | <strong>0.5231</strong> | 0.0118／0.0117／0.0112 | <strong>0.0117</strong> | 0.150 | 0.0159 |
| zlib | 15 | 0.5343／0.5664／0.5615 | 0.5615 | 0.0152／0.0139／0.0154 | 0.0152 | 0.159 | 0.0210 |
| Lua | 33 | 0.6654／0.6215／0.5764 | 0.6215 | 0.0213／0.0216／0.0223 | 0.0216 | 0.171 | 0.0295 |
| zstd | 32 | 0.6841／0.6546／0.7066 | 0.6841 | 0.0248／0.0258／0.0260 | 0.0258 | 0.198 | 0.0344 |
| mbedTLS | 96 | 1.0190／0.8760／0.9317 | 0.9317 | 0.0417／0.0425／0.0467 | 0.0425 | 0.319 | 0.0487 |
| SQLite | 2 | 0.7468／0.7311／0.7569 | 0.7468 | 0.0608／0.0552／0.0543 | 0.0552 | 0.212 | 0.0628 |

兩句結論：

1. <strong>熱啟動全部比作者快 12–28%</strong>（4090 對 3090）；SQLite 的 `GPU_Total` 是 57.94 ms，同作者表上的 57.8 ms 差 0.14 ms（0.2%）。
2. <strong>冷啟動全部慢 ~3.5×</strong>，而且是<strong>加性常數</strong>：冷 wall 減 gpucc 自報的 `Wall_Total`（c99：0.6413 − 0.2777；SQLite：0.7468 − 0.4354）都是 <strong>0.31–0.36 秒</strong>，同檔數無關。即係 WSL2 每個新 CUDA process 的 driver／context 初始化——裸機 Linux 冇這一筆。

<!--SEC13-A-->

<strong>逐階段（`--profile`）</strong>，單檔 c99_torture.c、Arch D（原文照貼）：

```
[gpucc profile] Arch=D TUs=1 Waves=1 Funcs=17 Tokens=12754 PP=0.07MB Code=13.6KB
  HostVFS+H2D=0.28ms | PP=44.65ms | DFA=0.02ms | Tok=1.01ms | Idx=0.50ms | Decl=2.24ms | Sort=1.05ms | ParseIR=3.75ms | OptRA=0.23ms | Lower=0.38ms | ELF=0.27ms | D2H=0.07ms | Disk=0.08ms
  GPU_Total=54.11ms | Wall_Total=277.69ms
```

```
[gpucc profile] Arch=D TUs=1 Waves=1 Funcs=17 Tokens=12754 PP=0.07MB Code=13.6KB [Daemon]
  HostVFS+H2D=0.18ms | PP=2.94ms | DFA=0.02ms | Tok=0.09ms | Idx=0.09ms | Decl=2.07ms | Sort=0.73ms | ParseIR=3.11ms | OptRA=0.23ms | Lower=0.53ms | ELF=0.06ms | D2H=0.05ms | Disk=0.06ms
  GPU_Total=9.88ms | Wall_Total=11.17ms
```

SQLite 熱版：`GPU_Total=57.94ms | Wall_Total=60.09ms`（PP 13.88 ms、Decl+Sort 17.03 ms、ParseIR 15.75 ms）——同 §9 的表同一個形狀，前處理與宣告分析仍然佔大頭。

<strong>產物品質（`python3 scripts/bench_runtime.py` 原封不動跑得通）</strong>：

| Workload | gpucc `.text` | gcc -O0 | gcc -O2 | gpucc 執行 | gcc -O0 | gcc -O2 |
|---|---:|---:|---:|---:|---:|---:|
| zlib（4 MB） | 140.4 KB | 123.4 KB | 79.6 KB | 0.0422 s | 0.0454 s | 0.0159 s |
| Lua（fib 32） | 497.3 KB | 310.4 KB | 230.3 KB | 0.4008 s | 0.1432 s | 0.0760 s |
| zstd（4 MB） | 791.5 KB | 1600.6 KB | 640.6 KB | 0.0223 s | 0.0102 s | 0.0047 s |
| mbedTLS（SHA-256） | 1329.9 KB | 807.3 KB | 621.8 KB | 0.3072 s | 0.0715 s | 0.0419 s |
| SQLite（10K rows） | 2410.0 KB | 1405.8 KB | 1215.6 KB | 0.0443 s | 0.0270 s | 0.0112 s |

跟作者 §3 的表逐項比：`.text` 大小<strong>差 <0.5%</strong>（例如 SQLite 2,410.0 KB 對 2,411 KB、zstd 791.5 KB 對 792 KB），說明「zstd 的 `.text` 比 gcc -O0 細一半」與「gpucc 對 gcc -O2 慢 2–7×」都重現到。執行時間我快 2–3×（單核：i7-13700K 對 EPYC 7H12），同 GPU 無關。

<strong>FFmpeg 7.1</strong>：作者用的 1,891 檔清單不在 repo（佢在 `/tmp/flist_ffmpeg_full.txt`）。我自己由原始碼數 6 個 lib 的 `.c`＝2,987 檔；剔除非 x86 架構 → 2,668；再剔除 `/x86/`（對應作者 configure 的 `--disable-x86asm`）→ <strong>2,527 檔</strong>。

| | 3 跑（秒） | 中位數 |
|---|---:|---:|
| 冷 | 2.1746／1.9451／1.8316 | <strong>1.9451</strong> |
| 熱 | 1.3048／1.2572／1.2813 | <strong>1.2813</strong> |

profile：`TUs=2527 Waves=2 Funcs=40188 Tokens=26866498 PP=121.36MB`，峰值 VRAM <strong>23.7／24.5 GB</strong>。作者係 1,891 檔、PP 93 MB、Waves=1——所以呢兩個數唔可以直接比（檔多 1.34×、多一個 wave、VRAM 貼頂）。

<strong>未測</strong>（有原因，冇用估算）：

- <strong>Linux 6.12.6（UP 695／SMP 1,648）</strong>：`fetch_benchmarks.sh --all` 在 `make ARCH=x86_64 defconfig` 就停在 `/bin/sh: 1: flex: not found`；而且作者的 expanded kernel config 同 1,648 檔清單不在 repo（`bench.py` 硬讀 `/tmp/linux_boot_ext_cfiles.txt`）。
- <strong>QEMU 開機</strong>：要上面嗰批核心物件，加作者的 `/tmp/swap_and_boot*.py`（不在 repo）。

<strong>兩個對想重現的人有影響的發現</strong>：

1. `python3 scripts/bench.py` <strong>原封不動跑唔到</strong>：一 import 就 `FileNotFoundError: /tmp/ff_util_sws.txt`（有 4 個 `/tmp` 檔不在 repo）。要麼自己補呢 4 個清單檔，要麼自己寫 harness（我重用佢的 `PROJECTS` 清單與 flags）。
2. 上面 §8 的編譯時間對比，作者係裸機 Linux；WSL2 下冷啟動固定多 0.3 秒——<strong>只比熱啟動才公平</strong>。

<strong>完整報告</strong>：`C:\Users\princ\OneDrive\gpucc-bench\2026-12-30-MIKE.md`（26,385 bytes，sha256 `c381b20a33804c10272300f31c1f4ccb4e60ecdf1c9569d85b4114f161052192`），11 個錯誤原文與繞過方法、21 個原始 log 在同目錄 `gpucc-bench\logs\`。

## 附錄：實測提示詞（給 Omarchy／Linux 上的 AI agent）

§1–§12 的數字都是作者自報。這份提示詞原本是為 Omarchy（Arch Linux 加 Hyprland）寫的；<strong>2026-12-30 實際執行係 WSL2 的 Ubuntu 24.04（RTX 4090）</strong>——包管理 pacman 換成 apt、CUDA 改由 NVIDIA 的 wsl-ubuntu repo 安裝（避免拉到 Linux 驅動），其餘照跑，結果見 §13。它會建置 gpucc、跑一輪基準，把報告寫進 OneDrive 或 Google Drive，然後在 Windows 讀。

```text
角色：你是一台 Linux（Arch／Omarchy）機器上的 coding agent。任務是把 gpucc（用 CUDA 寫的 C 編譯器）建起來、跑一輪可重現的基準，把結果寫成檔案。不要改任何既有文章、不要 push 到 GitHub、不要動系統設定。

一、先回報環境（只讀，永遠先做這一步）
  - nvidia-smi：型號、VRAM、driver 版本
  - nvcc --version（沒有就記「未安裝」）、gcc --version、clang --version、uname -a
  - lscpu | grep -E 'Model name|^CPU\(s\)'
  - df -h . 與 free -g（Linux 核心測試要留約 1 GB 以上的暫存）
  - 判斷：VRAM 小於 24 GB、或根本不是 NVIDIA 卡 → 註明「大型測試預期跑不動」，小測試照做，不要硬裝驅動

二、安裝相依（只用發行版套件）
  - 只有缺 CUDA Toolkit 才裝：先 pacman -Ss cuda 查套件名，通常 sudo pacman -S --needed cuda cuda-tools base-devel git python
  - 裝完 nvcc --version 必須能跑，否則停下來回報

三、取得與建置
  - git clone https://github.com/kklemon/gpucc && cd gpucc
  - 先 cat Makefile 看它怎麼偵測 sm 版本（README 說是用 nvidia-smi 自動偵測）
  - make -j$(nproc)，記總 wall time；編譯警告與錯誤原文要留著
  - make test（C99／kernel features／inline-asm torture suite），記通過與失敗數
  - ./build/gpucc --help，並確認 gpucc-client 也編出來了

四、基準（每一項跑 3 次，記全部 3 個數字與中位數，一律記 wall clock）
  1. 冷啟動：完全不預熱，直接 ./build/gpucc 跑單一 .c 檔
  2. 熱啟動：先起 daemon（見 docs/daemon.md），再用 ./build/gpucc-client 跑同一個檔
  3. 逐階段：./build/gpucc --profile，整張表貼進報告
  4. 專案：bash scripts/fetch_benchmarks.sh（先抓 SQLite／zlib 等小專案）；FFmpeg 與 Linux 核心另外抓（--all），先讀 scripts/bench.py 確認它會做什麼，再決定要不要跑全套
  5. Linux 6.12.6 SMP（1,648 檔）跑得動就記檔案數、LOC、wall time；跑不動寫「未測」加原因
  6. 產物品質：scripts/bench_runtime.py 跑得動就記執行期時間與 .text 大小，跟 gcc -O0／-O2 並排
  7. 有時間才做：QEMU 開機測試（docs/linux-kernel.md）；沒有 /dev/kvm 就標「未測」

五、輸出（唯一硬要求：要寫成檔案，不能只留在對話裡）
  - 先找雲端路徑：ls -d ~/OneDrive ~/GoogleDrive ~/Google\ Drive ~/gdrive 2>/dev/null；有 rclone 就 rclone listremotes
  - 建目錄 <雲端根>/gpucc-bench/
  - 寫一份 Markdown：<雲端根>/gpucc-bench/YYYY-MM-DD-<hostname>.md，至少要有
      * 機器規格表（GPU／VRAM／driver／CUDA／CPU／kernel／gcc）
      * 建置結果：成功或失敗、wall time、make test 通過數
      * 每個基準的 3 次數據與中位數、冷啟動對熱啟動
      * 逐階段的 profile 表
      * 與作者 docs/benchmarks.md 的對照：哪一項差多少、你判斷的原因
      * 每一個錯誤的原文（前後 5 行）與你怎麼繞過去
  - 原始輸出另存 <雲端根>/gpucc-bench/logs/*.txt
  - 最後印出報告的絕對路徑與 sha256sum

六、不要做
  - 不要用 sudo 安裝跟編譯 gpucc 無關的東西；不要改核心參數、不要停系統服務
  - 不要 push 到 GitHub、不要開公網 port、不要刪別人的檔案
  - 做不到的項目一律寫「未測 + 原因」，不要拿估算值冒充實測
  - 沒有 NVIDIA GPU 就只回報環境然後停手
```

> <strong>回來之後</strong>：報告已收到，在 `C:\Users\princ\OneDrive\gpucc-bench\2026-12-30-MIKE.md`（原始 log 在同目錄 `logs\`）；<br />
> 實測數字與對照已補在 §13，開頭那句「不是我在這台機器跑出來的」也已改。
