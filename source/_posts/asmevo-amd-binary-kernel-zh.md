---
title: 只有二進位檔，也能再快 1.35 倍：AMD AsmEvo 直接改已編譯的 GPU 核心
date: 2027-01-01 21:30:00
categories:
  - AI 研究札記
tags:
  - AMD
  - GPU kernel
  - AsmEvo
  - 組語
  - 二進位
  - arXiv
  - 導讀
index_img: /img/covers/asmevo-amd-binary-kernel-zh.png
banner_img: /img/covers/asmevo-amd-binary-kernel-zh.png
---

> 一句話：<strong>就算原始碼不見了、專案也不能重新編譯，已經編譯好的 GPU 核心還是有油水可撈——前提是你有辦法證明「改完之後，算出來的答案一模一樣」。</strong><br />
> 2026 年 8 月 21 日，AMD 與南方科技大學的團隊放上 arXiv 的〈AsmEvo: Agentic Assembly-Level Optimization of AMD GPU Kernels with Functional Equivalence Verification〉（arXiv:2608.20711）。<br />
> 它做的事聽起來有點犯忌：拿一個已經編譯好的 AMD GPU 二進位檔（code object），不改原始碼、不重新編譯整個專案，直接在組合語言層級動手讓它變快。<br />
> 這篇把它的方法、數字、以及它自己承認的限制整理成一份報告。數字都回到論文核對過；核不到的地方我會直接說。

<!-- more -->

## 三十秒結論

| 問題 | 一句話回答 |
|---|---|
| 這是什麼 | 一個「代理式」最佳化器，直接改已編譯的 AMD GPU 二進位檔 |
| 需要原始碼嗎 | 不需要。原始二進位 <strong>K0</strong> 本身就是「行為基準」 |
| 怎麼確保沒改壞 | 每個候選都要過靜態檢查 → 功能等價（差異測試）→ 效能門檻，才准計時 |
| 效果（MI308X） | 30 個 KernelBench 核心改善 29 個，幾何平均 <strong>1.35 倍</strong>、最大 3.88 倍 |
| 效果（MI300X） | 8 個生產核心全部變快；AITer 幾何平均 1.09 倍、Triton 1.18 倍 |
| 代價 | 平均每核心 137.8 次嘗試，只換到 7.0 次提交（<strong>5.1%</strong>） |
| 最大的保留 | 驗證是經驗性的差異測試，不是形式化驗證；目前校準在 CDNA 類 AMD GPU |

## 一、先搞懂：什麼叫「只有二進位檔」

平常講「用 AI 加速 GPU kernel」，講的都是改原始碼：讓模型讀你的 Triton 或 CUDA 程式，重寫一份更快的，再編譯。這條路有一個沒人明講的前提——<strong>原始碼在你手上</strong>。

在真實的部署現場，這個前提經常不成立。論文第一段就把場景講清楚了：你手上可能只剩一個編譯好的 HSACO、一份 JIT 快取裡的產物，或是廠商交付的二進位檔（例如 AITer 的 code object）。想再快一點，你得在「看不到原始碼」的狀態下動刀。

<!-- FIG1 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" role="img" aria-label="編譯完之後，還剩什麼可以改｜前面四格是傳統工具的地盤；AsmEvo 只站得住「二進位 K0」這一格" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">編譯完之後，還剩什麼可以改</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">前面四格是傳統工具的地盤；AsmEvo 只站得住「二進位 K0」這一格</text>
<rect x="48" y="132" width="150" height="84" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="123.0" y="172.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">你的想法</text>
<text x="123.0" y="194.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Python / PyTorch</text>
<rect x="220" y="132" width="150" height="84" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="295.0" y="172.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原始碼</text>
<text x="295.0" y="194.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Triton / HIP / CUDA</text>
<rect x="392" y="132" width="150" height="84" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="467.0" y="172.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">編譯器</text>
<text x="467.0" y="194.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">lowering 與排程</text>
<rect x="564" y="132" width="150" height="84" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="639.0" y="172.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">二進位 K0</text>
<text x="639.0" y="194.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">AMDGPU code object</text>
<rect x="736" y="132" width="150" height="84" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="811.0" y="172.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">GPU 執行</text>
<text x="811.0" y="194.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">只認這個檔</text>
<path d="M 200 174 L 218 174" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 372 174 L 390 174" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 544 174 L 562 174" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 716 174 L 734 174" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 553 118 L 553 232" fill="none" stroke="#f472b6" stroke-width="2" stroke-dasharray="7 5"/>
<text x="553" y="108" font-size="12" fill="#f472b6" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原始碼在這裡斷掉</text>
<rect x="48" y="262" width="398" height="150" rx="12" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="68" y="296" font-size="15.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">有原始碼的世界</text>
<text x="68" y="328" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LLM 直接重寫 kernel</text>
<text x="68" y="354" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">autotuner 掃參數</text>
<text x="68" y="380" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">前提：原始碼 ＋ 參考實作</text>
<text x="68" y="406" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">改完要重新編譯整個專案</text>
<rect x="454" y="262" width="398" height="150" rx="12" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="474" y="296" font-size="15.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">AsmEvo 的世界</text>
<text x="474" y="328" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">手上只有已編譯的 K0</text>
<text x="474" y="354" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">反推組語 → 改 → 重組回二進位</text>
<text x="474" y="380" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">K0 自己就是行為基準</text>
<text x="474" y="406" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">不碰原始碼，也不重建專案</text>
<text x="48" y="442" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">傳統工具假設你有原始碼；AsmEvo 假設你只有一個檔——而且它能證明自己沒改壞。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：一般的最佳化工具都站在「有原始碼」的那一側；AsmEvo 的起點是編譯完的 code object——原始碼在這裡已經斷掉了，唯一能碰的就是那個二進位檔，而它也順理成章變成「行為基準」。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG1 -->

這就像外牆不能拆、水電圖也找不到，但你還是要換掉那根會漏的管線。AsmEvo 的做法是：<strong>先想辦法把二進位檔反推回一份「還能重新組裝的」組合語言，再在這份組語上改，最後重新組回二進位。</strong>

| 名詞 | 白話 |
|---|---|
| GPU kernel | 丟給 GPU 上萬個執行緒一起跑的一小段程式 |
| code object（HSACO） | 編譯完、可以直接載入 GPU 執行的二進位檔 |
| AMDGCN | AMD GPU 的指令集（這裡組語的「語言」） |
| ABI | 呼叫約定：參數怎麼放、descriptor 怎麼寫。改壞它，程式連啟動都不會啟動 |
| oracle（行為基準） | 拿來當「正確答案」的東西。這裡就是原始二進位 K0 |
| 差異測試 | 同一組輸入、同一組啟動設定，分別跑舊的與新的，比對輸出是否一致 |

## 二、它怎麼運作：五步，加上一個守門員

整個迴圈可以用一句話講完：<strong>代理負責提想法，能不能過關由確定性的閘門決定。</strong>分開的原因很簡單——它是唯一能防止「跑得很快但算錯」的機制。

<!-- FIG2 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 540" role="img" aria-label="五步，加上一個守門員｜代理負責提想法；過不過關，由確定性的閘門決定" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="538.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">五步，加上一個守門員</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">代理負責提想法；過不過關，由確定性的閘門決定</text>
<rect x="48" y="126" width="150" height="132" rx="12" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<circle cx="70" cy="148" r="13" fill="#2dd4bf" opacity="0.92"/>
<text x="70" y="152.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1</text>
<text x="90" y="153" font-size="14.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">還原</text>
<text x="62" y="188" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">反推可重組組語</text>
<text x="62" y="212" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">先驗 round-trip</text>
<text x="62" y="236" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">組不起來就停</text>
<rect x="220" y="126" width="150" height="132" rx="12" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<circle cx="242" cy="148" r="13" fill="#58a6ff" opacity="0.92"/>
<text x="242" y="152.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2</text>
<text x="262" y="153" font-size="14.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">找熱點</text>
<text x="234" y="188" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">硬體計數器</text>
<text x="234" y="212" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">指令取樣</text>
<text x="234" y="236" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">只挑最卡的窗口</text>
<rect x="392" y="126" width="150" height="132" rx="12" fill="#1c2230" stroke="#c084fc66" stroke-width="1.5"/>
<circle cx="414" cy="148" r="13" fill="#c084fc" opacity="0.92"/>
<text x="414" y="152.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3</text>
<text x="434" y="153" font-size="14.5" fill="#c084fc" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">提議</text>
<text x="406" y="188" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">代理改一小段</text>
<text x="406" y="212" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">wait counter</text>
<text x="406" y="236" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">排程、cache hint</text>
<rect x="564" y="126" width="150" height="132" rx="12" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<circle cx="586" cy="148" r="13" fill="#fbbf24" opacity="0.92"/>
<text x="586" y="152.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4</text>
<text x="606" y="153" font-size="14.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">重建</text>
<text x="578" y="188" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">保住 ABI</text>
<text x="578" y="212" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">metadata 同步</text>
<text x="578" y="236" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">保險：原地 patch</text>
<rect x="736" y="126" width="150" height="132" rx="12" fill="#1c2230" stroke="#3fb95066" stroke-width="1.5"/>
<circle cx="758" cy="148" r="13" fill="#3fb950" opacity="0.92"/>
<text x="758" y="152.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">5</text>
<text x="778" y="153" font-size="14.5" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">閘門</text>
<text x="750" y="188" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">靜態一致</text>
<text x="750" y="212" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">功能等價</text>
<text x="750" y="236" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">才輪到計時</text>
<path d="M 202 192 L 220 192" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 374 192 L 392 192" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 546 192 L 564 192" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 718 192 L 736 192" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 811 258 L 811 288" fill="none" stroke="#7d8590" stroke-width="2"/>
<path d="M 811 288 L 467 288" fill="none" stroke="#7d8590" stroke-width="2"/>
<path d="M 467 288 L 467 261" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="639" y="312" font-size="12.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒過關的候選 → 變成回饋，回到第 3 步</text>
<rect x="48" y="344" width="838" height="176" rx="12" fill="#161b22" stroke="#3fb95044" stroke-width="1.5"/>
<text x="72" y="376" font-size="15" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">閘門檢查的順序（論文的 Algorithm 1）</text>
<circle cx="92" cy="405" r="11" fill="#3fb950" opacity="0.92"/>
<text x="92" y="409.56" font-size="12" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1</text>
<text x="114" y="410" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">組得起來嗎？</text>
<text x="420" y="410" font-size="12.5" fill="#58a6ff" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">assembles</text>
<text x="700" y="410" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">否則 → asm_invalid</text>
<circle cx="92" cy="435" r="11" fill="#3fb950" opacity="0.92"/>
<text x="92" y="439.56" font-size="12" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2</text>
<text x="114" y="440" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">ABI 與資源宣告還一致嗎？</text>
<text x="420" y="440" font-size="12.5" fill="#58a6ff" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">StaticConsistent</text>
<text x="700" y="440" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">否則 → abi_invalid</text>
<circle cx="92" cy="465" r="11" fill="#3fb950" opacity="0.92"/>
<text x="92" y="469.56" font-size="12" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3</text>
<text x="114" y="470" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每個測試輸入的輸出都相同嗎？</text>
<text x="420" y="470" font-size="12.5" fill="#58a6ff" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">eq</text>
<text x="700" y="470" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">否則 → divergent</text>
<circle cx="92" cy="495" r="11" fill="#3fb950" opacity="0.92"/>
<text x="92" y="499.56" font-size="12" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4</text>
<text x="114" y="500" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">真的變快了嗎？</text>
<text x="420" y="500" font-size="12.5" fill="#58a6ff" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Eq. 2 的門檻</text>
<text x="700" y="500" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">否則 → insufficient speedup</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：AsmEvo 的迴圈。前三步是搜尋（還原、找熱點、提議），後兩步是重建與閘門；沒過關的候選不會被丟掉，而是變成結構化回饋回到第 3 步。閘門的順序是刻意的：先檢查組不組得起來，再檢查 ABI，接著才是功能等價，最後才准計時。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG2 -->

四道閘門的順序是刻意安排的：<strong>先檢查能不能組起來</strong>（組語語法），<strong>再檢查 ABI 與資源宣告有沒有被動到</strong>，<strong>接著才是功能等價</strong>（同輸入比對輸出），<strong>最後才輪到計時</strong>。論文寫得很直白：正確性必須嚴格走在計時前面，否則一個壞掉但很快的候選會拿到正的回饋訊號，把整個搜尋帶歪。

計時也不是「跑一次就算」：先熱機，再取多次 event 計時的中位數，而且候選與原始二進位必須在同一顆 GPU、同一組啟動條件下量。沒過的候選不會被丟掉，而是變成一種<strong>結構化回饋</strong>回到搜尋端——組語無效、ABI 不一致、輸出分歧、執行期失敗、加速不足，這五種是不同的訊號。

## 三、代價：137.8 個想法，換 7.0 個提交

論文有一個數字比任何加速比都誠實：<strong>只有 5.1% 的候選改寫能成為通過驗證的提交</strong>。

<!-- FIG3 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" role="img" aria-label="137.8 個想法，7.0 個過關｜平均每個核心；論文自己公布：只有 5.1% 的候選能成為通過驗證的提交" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="498.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">137.8 個想法，7.0 個過關</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">平均每個核心；論文自己公布：只有 5.1% 的候選能成為通過驗證的提交</text>
<circle cx="55" cy="108" r="7" fill="#2dd4bf"/>
<text x="70" y="112" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">候選改寫（送進閘門）</text>
<circle cx="325" cy="108" r="7" fill="#3fb950"/>
<text x="340" y="112" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">通過驗證的提交</text>
<text x="48" y="146" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">全部 30 個核心</text>
<rect x="200" y="132" width="458.1585677749361" height="26" rx="6" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<rect x="200" y="166" width="23.273657289002557" height="26" rx="6" fill="#1c2230" stroke="#3fb95088" stroke-width="1.5"/>
<text x="886" y="149" font-size="13" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">137.8 次嘗試</text>
<text x="886" y="183" font-size="13" fill="#3fb950" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">7.0 次提交 = 5.1%</text>
<text x="48" y="246" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">KernelBench L1</text>
<rect x="200" y="232" width="396.64961636828644" height="26" rx="6" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<rect x="200" y="266" width="23.938618925831204" height="26" rx="6" fill="#1c2230" stroke="#3fb95088" stroke-width="1.5"/>
<text x="886" y="249" font-size="13" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">119.3 次嘗試</text>
<text x="886" y="283" font-size="13" fill="#3fb950" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">7.2 次提交 = 6.0%</text>
<text x="48" y="346" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">KernelBench L2</text>
<rect x="200" y="332" width="520.0" height="26" rx="6" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<rect x="200" y="366" width="22.60869565217391" height="26" rx="6" fill="#1c2230" stroke="#3fb95088" stroke-width="1.5"/>
<text x="886" y="349" font-size="13" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">156.4 次嘗試</text>
<text x="886" y="383" font-size="13" fill="#3fb950" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">6.8 次提交 = 4.3%</text>
<rect x="48" y="412" width="838" height="68" rx="12" fill="#161b22" stroke="#fbbf2444" stroke-width="1.5"/>
<text x="72" y="442" font-size="14.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">5.1% 的意思：大約 20 個想法裡，19 個會被丟掉。</text>
<text x="72" y="468" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">丟掉的不是白費——它們變成結構化回饋與記憶；但這確實是算力換來的。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：論文 Table 2 的平均嘗試與提交次數。長條越長代表想法越多——但換到的提交（下方那條短條）幾乎一樣少。Level 2 的想法最多（156.4 次），命中率卻最低（4.3%）。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG3 -->

換句話說，大約 20 個想法裡，19 個會被丟掉。這些丟掉的不是白費——它們變成了回饋與記憶，讓下一輪不要重複同樣的錯——但這確實是算力換來的：論文對每個核心給的預設預算是 <strong>0.5 天（12 小時）、4 個 GPU worker</strong>，搜尋代理用的是 Claude Opus 4.8。除以 137.8 次嘗試，平均每個想法大約只分到 5 分鐘。

再對照一層：這些嘗試並不平均。Level 1 是 119.3 次嘗試換 7.2 次提交（6.0%），Level 2 是 156.4 次說服不了評審、只換到 6.8 次（4.3%）——<strong>越複雜的融合算子，想法越難過關。</strong>

## 四、結果（MI308X）：30 個核心，29 個變快

<!-- FIG4 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 474" role="img" aria-label="KernelBench：30 個核心，29 個變快｜MI308X；實心長條是幾何平均，虛線框是該組最大值" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="472.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">KernelBench：30 個核心，29 個變快</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MI308X；實心長條是幾何平均，虛線框是該組最大值</text>
<circle cx="55" cy="114" r="7" fill="#2dd4bf"/>
<text x="70" y="118" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">幾何平均</text>
<circle cx="285" cy="114" r="7" fill="#fbbf24"/>
<text x="300" y="118" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">該組最大值</text>
<path d="M 200 124 L 200 300" fill="none" stroke="#30363d" stroke-width="1.5"/>
<path d="M 400 124 L 400 300" fill="none" stroke="#30363d" stroke-width="1" stroke-dasharray="4 6"/>
<path d="M 600 124 L 600 300" fill="none" stroke="#30363d" stroke-width="1" stroke-dasharray="4 6"/>
<path d="M 800 124 L 800 300" fill="none" stroke="#30363d" stroke-width="1" stroke-dasharray="4 6"/>
<text x="48" y="155" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Level 1</text>
<text x="48" y="177" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">15／15 個改善</text>
<rect x="200" y="140" width="112.00000000000001" height="22" rx="6" fill="#1c2230" stroke="#2dd4bf77" stroke-width="1.5"/>
<text x="322.0" y="156" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.56×</text>
<rect x="200" y="166" width="576.0" height="22" rx="6" fill="none" stroke="#fbbf24" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="786.0" y="182" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3.88×</text>
<text x="48" y="209" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Level 2</text>
<text x="48" y="231" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">14／15 個改善</text>
<rect x="200" y="194" width="33.999999999999986" height="22" rx="6" fill="#1c2230" stroke="#2dd4bf77" stroke-width="1.5"/>
<text x="244.0" y="210" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.17×</text>
<rect x="200" y="220" width="309.99999999999994" height="22" rx="6" fill="none" stroke="#fbbf24" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="520.0" y="236" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2.55×</text>
<text x="48" y="263" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">合計 30 個</text>
<text x="48" y="285" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">29／30 個改善</text>
<rect x="200" y="248" width="70.00000000000001" height="22" rx="6" fill="#1c2230" stroke="#2dd4bf77" stroke-width="1.5"/>
<text x="280.0" y="264" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.35×</text>
<rect x="200" y="274" width="576.0" height="22" rx="6" fill="none" stroke="#fbbf24" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="786.0" y="290" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3.88×</text>
<path d="M 196 308 L 826 308" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="200.0" y="328" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1×</text>
<text x="400.0" y="328" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2×</text>
<text x="600.0" y="328" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3×</text>
<text x="800.0" y="328" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4×</text>
<text x="48" y="348" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">軸為倍率：1.00× = 未改動的原二進位</text>
<rect x="48" y="366" width="838" height="84" rx="12" fill="#161b22" stroke="#fbbf2444" stroke-width="1.5"/>
<text x="72" y="396" font-size="14.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">基準不是 PyTorch</text>
<text x="72" y="422" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這 30 個 HIP 版本已由 GEAK 式代理 ＋ GPT-5.0 精煉五輪、且全部快於 PyTorch：1.35 倍是加在已經最佳化的二進位上。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：論文 Table 2 的加速比。幾何平均（1.56×／1.17×／1.35×）與最大值（3.88×／2.55×）共用同一條 1.00× 基線，所以看得到「平均值」與「最好的一個」差多遠——只引 3.88× 會嚴重高估整體。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG4 -->

| 分組 | 核心數 | 改善 | 幾何平均 | 最大 | 平均嘗試／核心 | 平均提交／核心 |
|---|---|---|---|---|---|---|
| KernelBench Level 1 | 15 | 15（100%） | 1.56× | 3.88×（depthwise Conv2D） | 119.3 | 7.2 |
| KernelBench Level 2 | 15 | 14（93%） | 1.17× | 2.55×（Matmul+Swish+Sum+GroupNorm） | 156.4 | 6.8 |
| <strong>合計</strong> | 30 | 29（97%） | <strong>1.35×</strong> | 3.88× | 137.8 | 7.0 |

這裡有一個很容易被漏掉、但決定怎麼讀這張表的細節：<strong>基準不是 PyTorch。</strong>這 30 個核心的輸入，是先讓一個 GEAK 式代理搭配 GPT-5.0 把 PyTorch 算子精煉五輪、再編譯成二進位，才交給 AsmEvo 的。論文自己補了一句：這些輸入<strong>全部比它們的 PyTorch 算子快</strong>，所以 K0 不是一個弱基準。

換句話說，1.35 倍是加在「已經被最佳化過的二進位」上，不是從 PyTorch 那種未優化的起點算。這一點決定了它的分量：能在這裡再挖出 35%，比在原始碼層從頭寫一個快 kernel 難得多。

## 五、結果（MI300X）：8 個生產核心，全部變快

生產核心的數字更值得看個別的，因為平均值會把話說得比事實好聽。

<!-- FIG5 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" role="img" aria-label="8 個生產核心全部變快——但三個只快了一點｜MI300X；1.00× 是未改動的生產二進位" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="498.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">8 個生產核心全部變快——但三個只快了一點</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MI300X；1.00× 是未改動的生產二進位</text>
<path d="M 250 112 L 250 462" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="250" y="104" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.00×（原二進位）</text>
<text x="48" y="122" font-size="13" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">AITer（4 個 code object）</text>
<text x="886" y="122" font-size="12.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">家族幾何平均 1.09×</text>
<text x="48" y="304" font-size="13" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Triton JIT（vLLM / SGLang，4 個 HSACO）</text>
<text x="886" y="304" font-size="12.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">家族幾何平均 1.18×</text>
<text x="48" y="149" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">fmoe_fp8_blockscale</text>
<rect x="250" y="132" width="465.00000000000006" height="24" rx="5" fill="#1c2230" stroke="#2dd4bf77" stroke-width="1.5"/>
<text x="725.0" y="149" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.310×</text>
<text x="48" y="189" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">fmha_hd128_fp8_causal</text>
<rect x="250" y="172" width="10.499999999999844" height="24" rx="5" fill="#1c2230" stroke="#2dd4bf77" stroke-width="1.5"/>
<text x="270.49999999999983" y="189" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.007×</text>
<text x="48" y="229" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">fmha_hd192x128</text>
<rect x="250" y="212" width="37.499999999999865" height="24" rx="5" fill="#1c2230" stroke="#2dd4bf77" stroke-width="1.5"/>
<text x="297.4999999999999" y="229" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.025×</text>
<text x="48" y="269" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">fmha_bwd_hd128</text>
<rect x="250" y="252" width="73.4999999999999" height="24" rx="5" fill="#1c2230" stroke="#2dd4bf77" stroke-width="1.5"/>
<text x="333.4999999999999" y="269" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.049×</text>
<text x="48" y="331" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">gemm_a8w8_blockscale</text>
<rect x="250" y="314" width="351.0" height="24" rx="5" fill="#1c2230" stroke="#58a6ff77" stroke-width="1.5"/>
<text x="611.0" y="331" font-size="12.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.234×</text>
<text x="48" y="371" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">sglang_fused_moe</text>
<rect x="250" y="354" width="37.499999999999865" height="24" rx="5" fill="#1c2230" stroke="#58a6ff77" stroke-width="1.5"/>
<text x="297.4999999999999" y="371" font-size="12.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.025×</text>
<text x="48" y="411" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">fused_moe_kernel</text>
<rect x="250" y="394" width="514.5" height="24" rx="5" fill="#1c2230" stroke="#58a6ff77" stroke-width="1.5"/>
<text x="774.5" y="411" font-size="12.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.343×</text>
<text x="48" y="451" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">awq_gemm_kernel</text>
<rect x="250" y="434" width="199.5" height="24" rx="5" fill="#1c2230" stroke="#58a6ff77" stroke-width="1.5"/>
<text x="459.5" y="451" font-size="12.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.133×</text>
<text x="48" y="486" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">資料來源：論文 Table 3（名稱已縮短）。1.007、1.025、1.025 三個核心的增益落在門檻邊緣。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 5：論文 Table 3 的個別加速比。「全部都有改善」是真的，但 1.007×、1.025×、1.025× 三個落在量測門檻邊緣；真正拉高家族平均的是 fmoe_fp8_blockscale（1.310×）與 vLLM 的 fused_moe_kernel（1.343×）。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG5 -->

| 來源 | 核心 | 加速 |
|---|---|---|
| AITer | aiter_fmoe_fp8_blockscale（subgu256） | 1.310× |
| AITer | aiter_fmha_hd128_fp8_causal | 1.007× |
| AITer | new_aiter_fmha_hd192x128（bf16_causal） | 1.025× |
| AITer | new_aiter_fmha_bwd_hd128（bf16_causal_a32） | 1.049× |
| vLLM | gemm_a8w8_blockscale | 1.234× |
| SGLang | sglang_fused_moe（lora_kernel） | 1.025× |
| vLLM | fused_moe_kernel | 1.343× |
| SGLang | awq_gemm_kernel | 1.133× |

AITer 四個的核心平均 1.09 倍、Triton 四個平均 1.18 倍，「全部都有改善」是真的；但個別看，<strong>有三個只快了 0.7% 到 4.9%</strong>，另一個 1.310 倍一枝獨秀。這符合論文的說法：增益的大小取決於「編譯完之後還剩多少空間」，而生產二進位檔往往已經被調得很緊。

還有一個實務細節值得記：這些生產核心用的是<strong>真實抓下來的啟動參數</strong>。理由是它們有混合資料型別與指標密集的記憶體佈局，靠「推測」湊不出合法的輸入——所以論文為此準備了 Tier 2 的真實 dispatch 抓取，而不是只靠合成輸入。

## 六、限制：這篇沒有回答的四件事

<!-- FIG6 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 440" role="img" aria-label="這篇沒有回答的四件事｜限制不是免責聲明，它決定這個結果能推到多遠" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="438.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這篇沒有回答的四件事</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">限制不是免責聲明，它決定這個結果能推到多遠</text>
<rect x="48" y="120" width="398" height="124" rx="12" fill="#1c2230" stroke="#f472b666" stroke-width="1.5"/>
<circle cx="72" cy="146" r="13" fill="#f472b6" opacity="0.92"/>
<text x="72" y="150.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1</text>
<text x="94" y="151" font-size="14.5" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">不是形式化驗證</text>
<text x="68" y="186" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">差異測試只證明「測過的輸入」輸出相同</text>
<text x="68" y="210" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">換一個 shape 就要重新推輸入或抓 dispatch</text>
<text x="68" y="234" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">論文原話：empirical, not formal verification</text>
<rect x="454" y="120" width="398" height="124" rx="12" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<circle cx="478" cy="146" r="13" fill="#58a6ff" opacity="0.92"/>
<text x="478" y="150.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2</text>
<text x="500" y="151" font-size="14.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">綁在 CDNA 上</text>
<text x="474" y="186" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">還原與 metadata 重建照 CDNA 校準</text>
<text x="474" y="210" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MI308X、MI300X 都是 CDNA3</text>
<text x="474" y="234" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">換架構要重新校準</text>
<rect x="48" y="258" width="398" height="124" rx="12" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<circle cx="72" cy="284" r="13" fill="#fbbf24" opacity="0.92"/>
<text x="72" y="288.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3</text>
<text x="94" y="289" font-size="14.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">增益看剩餘空間</text>
<text x="68" y="324" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">編譯器已調得很緊的 kernel 沒什麼可撿</text>
<text x="68" y="348" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">生產核心有三個只快 0.7%–4.9%</text>
<rect x="454" y="258" width="398" height="124" rx="12" fill="#1c2230" stroke="#c084fc66" stroke-width="1.5"/>
<circle cx="478" cy="284" r="13" fill="#c084fc" opacity="0.92"/>
<text x="478" y="288.94" font-size="13" fill="#08141a" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4</text>
<text x="500" y="289" font-size="14.5" fill="#c084fc" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒有跟 NVIDIA 比</text>
<text x="474" y="324" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">整篇沒有任何跨廠比較</text>
<text x="474" y="348" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">不能推論「AMD 追上 CUDA 生態」</text>
<text x="48" y="420" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這四件事，決定它離「產線工具」還差多遠。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 6：論文 Scope and Limitations 一節的四個要點。前三項是方法本身的邊界，第四項是它沒有做的比較——所以這篇不能拿來論證跨廠生態的排名。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG6 -->

把限制講清楚，才知道這個結果能推到多遠：

- <strong>不是形式化驗證。</strong>差異測試證明的是「測過的那些輸入、那些啟動設定」輸出相同，不是「所有輸入都等價」。換一個 shape，就要重新推輸入或重新抓 dispatch。
- <strong>綁在 CDNA 上。</strong>論文說整體框架與架構無關，但目前的還原與 metadata 重建是照 CDNA 類 AMD GPU 校準的；實驗用的 MI308X 與 MI300X 都是 CDNA3。
- <strong>增益看剩餘空間。</strong>編譯器已經做得很好的 kernel，就沒什麼可撿——這也解釋了為什麼有三個生產核心只快了一點。
- <strong>沒有跟 NVIDIA 比。</strong>整篇論文沒有跨廠比較，NVIDIA 只出現在相關工作（CuAsmRL、NVBit）。所以不能拿這篇說「AMD 追上 CUDA 生態」。

另外，論文提到生產家族時用的字是「四個 <strong>retained</strong> 的 AITer 核心」，但沒有交代為什麼是「保留」——是篩選過、還是原本就只能取到這四個，文中沒有說。這件事值得追問。

## 七、我的實務結論

如果你在評估要不要試這種做法，我的判準很簡單：

1. <strong>手上有沒有「改不動」的二進位檔？</strong>如果原始碼在、CI 也建得起來，先回去改原始碼——那條路的空間通常更大，也更好維護。
2. <strong>有沒有可靠的「行為基準」？</strong>差異測試的前提是你抓得到啟動參數，也就是有一份能重播的 dispatch。抓不到，這條路就走不通。
3. <strong>算不算得過帳？</strong>每個核心 12 小時 × 4 GPU，才換來 7 次可用的提交。這個成本只對「會一直被呼叫、而且改不動」的熱核心合理。

至於它的價值：它把「已部署的二進位還有可回收空間」這件事做成了可重複的流程，而且把「可不可信」交給確定性的閘門，而不是交給代理的自我宣稱。這個分層設計，比那 1.35 倍更值得帶走。

## 八、查證表：聽到的說法 vs 我實讀到的

| 說法 | 我實際查到 |
|---|---|
| 「論文編號 2608.20711 有誤」 | <strong>編號正確</strong>：arXiv:2608.20711，2026-08-21 投稿，cs.CL，AMD ＋ 南方科技大學共 21 位作者。壞的只有連結格式（原貼文寫成「arxiv. org」，中間多一個空格） |
| 29/30 改善、1.35× 幾何平均、3.88× 最大 | 一致（摘要與 Table 2） |
| Level 1 15/15、1.56×；Level 2 14/15、1.17× | 一致；最大值分別落在 depthwise Conv2D 與 Matmul+Swish+Sum+GroupNorm |
| 8 個生產核心全部改善 | 一致：4 個 AITer code object ＋ 4 個 vLLM/SGLang 的 Triton HSACO |
| 「四個 AITer 一大多小」 | 一致：1.310、1.007、1.025、1.049 |
| 5.1% 候選成為提交 | 一致，論文原文逐字 |
| 未與 NVIDIA／CUDA 比較 | 一致：NVIDIA 只出現在相關工作 |
| （原貼文沒提）基準是什麼 | KernelBench 輸入是 GEAK 式代理 ＋ GPT-5.0 精煉五輪的 HIP 版本再編譯；論文自稱 K0 全部快於 PyTorch |

## 論文與延伸

- 論文：[AsmEvo: Agentic Assembly-Level Optimization of AMD GPU Kernels with Functional Equivalence Verification](https://arxiv.org/abs/2608.20711)（[PDF](https://arxiv.org/pdf/2608.20711.pdf)）
- 本站相關：[Claude 用三天搬上 AMD GPU：CUDA 護城河裂了多大一條縫？](/2026/11/16/mythos-amd-mi355x-cuda-moat-zh/)

<strong>一句話收尾</strong>：這篇論文的貢獻不是「AI 又會寫 kernel 了」，而是把「改二進位」這件原本靠手感的危險工作，拆成<strong>搜尋</strong>與<strong>驗證</strong>兩件事——搜尋可以靠 AI 試錯，驗證必須是確定性的。這個切法，讓「在已編譯的產物上再最佳化」第一次有了可討論的流程，而不是一次性魔術。
