---
title: 睡，還是不睡？「大睡理論」的科學版：一個迷因、34 條價格史、一條定理
date: 2027-01-01 20:00:00
categories:
  - AI 研究札記
tags:
  - 人工智慧
  - 大睡理論
  - AI 進展
  - arXiv
  - 導讀
index_img: /img/covers/big-sleep-theory-zh.png
banner_img: /img/covers/big-sleep-theory-zh.png
---

> 一句話：<strong>先睡一覺等更強的模型，有時是聰明的策略——前提是你分得清手上的工作屬於哪一種，也設好了鬧鐘。</strong><br />
> 「大睡理論」的口號是「AI 負責卷，人負責睡」。它的說法很直白：今天熬夜也解不開的難題，下一代模型可能一下就解決，所以不如把身體留給更強的模型。<br />
> 2026 年 12 月 23 日，Zhiyang Liu 與 Rui Zheng 把這個網路迷因寫成論文〈The Big Sleep Theory: When to Sleep in the Era of AI?〉（arXiv:2612.38354）：有模型、有定理，也用公開資料做了檢驗。<br />
> 本文把論文的主張、資料口徑與作者自己承認的限制整理成一份報告。數字都回到論文核對過；核不到、或與其他來源對不上的地方，我會標出來。

## 一句話總結

論文其實只講了兩件事：<strong>AI 確實變強又變便宜，但不是每一種工作都會跟著作廢；會作廢的那些值得等，不會作廢的那些現在就該做。</strong>

而且等待的判準不是「等到某一天」，而是「等到專案縮小到某個門檻」。這個差別，是整篇論文最實用的地方。

## 1. 從迷因長成論文

「大睡理論」2026 年 10 月起在小紅書流傳，後來紅到海外社群媒體（[報導](https://www.bastillepost.com/hongkong/article/17441877)）。它的說法很直白：熬夜也解不開的難題，下一代模型可能一下就解決，所以不如「把更好的身體留給更強的模型」。

12 月 23 日，Liu 與 Zheng 把它寫成一篇有模型、有定理、也有附錄數值驗證的論文。論文的自我定位很清楚：不是叫人躺平，而是回答一個成本問題——<strong>現在動手，還是再等一個更便宜的模型？</strong>

大睡定理（Big Sleep Theorem）的一句話版本是：

> 單打獨鬥的團隊應該先睡，直到更好的 AI 把專案縮小到某個門檻，再動工。

門檻由三個數字決定，這是全篇的地基。

## 2. 只有三個數字在決定

<!-- FIG1 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 460" role="img" aria-label="拆開來看：只有三個數字在決定要不要睡｜W 是量、θ 是鎖定、κ 是成本——「該不該等」被化成一句可以算的話" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="458.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">拆開來看：只有三個數字在決定要不要睡</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">W 是量、θ 是鎖定、κ 是成本——「該不該等」被化成一句可以算的話</text>
<rect x="48" y="116" width="256" height="196" rx="12" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="68" y="150" font-size="15.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">W　專案大小</text>
<text x="68" y="174" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">用今天的工具要做幾個月</text>
<text x="68" y="210" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">11 種規模都測過</text>
<text x="68" y="234" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">從 2 週到 3 年</text>
<text x="68" y="258" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">W 越大，等待越划算</text>
<rect x="322" y="116" width="256" height="196" rx="12" fill="#1c2230" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="342" y="150" font-size="15.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">θ　鎖定 lock-in</text>
<text x="342" y="174" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">開工後，後來的進步還進不進來</text>
<text x="342" y="210" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">θ=1　綁進權重、硬件</text>
<text x="342" y="234" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">θ=0　資料、測試、證明</text>
<text x="342" y="258" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">θ&lt;0　邊做邊學會</text>
<rect x="596" y="116" width="256" height="196" rx="12" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="616" y="150" font-size="15.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">κ　努力成本</text>
<text x="616" y="174" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一個月的工作等於延後幾個月</text>
<text x="616" y="210" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">κ=0　只在乎完工日期</text>
<text x="616" y="234" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">κ=1　工等於錢與機會</text>
<text x="616" y="258" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">κ 越大，門檻越低</text>
<rect x="48" y="336" width="804" height="100" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="72" y="370" font-size="14.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">等待划不划算，只由這三個數字決定</text>
<text x="72" y="398" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">W 大於門檻 → 先睡；W 小於門檻 → 現在開工。門檻由 θ 與 κ 算出來。</text>
<text x="72" y="422" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">門檻是一個「大小」，不是日曆上的一天——這是整篇論文最實用的一句。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：論文的模型只有三個輸入——專案有多大（W）、成果有多黏在今天的工具上（θ）、一個月的工作相當於延後多久（κ）。判準是一條不等式，不是日曆上的一個日期。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG1 -->

| 符號 | 是什麼 | 論文怎麼取值 |
|---|---|---|
| W | 專案大小：用今天的工具要花幾個月 | 測了 11 種規模，從 2 週到 3 年 |
| θ | 鎖定：開工以後，後來的進步還進不進來 | θ=1 綁在模型權重或固定硬件；θ=0 可以直接搬到新模型；θ<0 邊做邊學會（論文叫負鎖定） |
| κ | 努力成本：一個月的工作，相當於延後幾個月 | κ=0 只在乎完工日期；κ=1 一個月的工作和等一個月一樣難受 |

論文自己算的關鍵一步是這樣：以過去的降價速度，<strong>等一個月平均省下綁定型專案約 14%</strong>。所以在「只在乎完工日期」（κ=0）的情況下，門檻大約是 <strong>7 個月</strong>。

「用今天的工具要做超過七個月，就先睡」這句話，就是從這裡推出來的——它是一條推導的結論，不是一句格言。

## 3. 為什麼等待可能划算：價格每 2.5 個月減半

<!-- FIG2 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" role="img" aria-label="為什麼等待可能划算：能力價格每 2.5 個月減半｜示意圖：真實價格史是階梯，這裡畫的是 34 條歷史的平均節奏" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="498.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">為什麼等待可能划算：能力價格每 2.5 個月減半</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">示意圖：真實價格史是階梯，這裡畫的是 34 條歷史的平均節奏</text>
<path d="M 110 140 L 650 140" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="98" y="144" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">$100</text>
<path d="M 110 188 L 650 188" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="98" y="192" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">$50</text>
<path d="M 110 236 L 650 236" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="98" y="240" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">$25</text>
<path d="M 110 284 L 650 284" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="98" y="288" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">$12.5</text>
<path d="M 110 332 L 650 332" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="98" y="336" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">$6.3</text>
<path d="M 110 380 L 650 380" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="98" y="384" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">$3.1</text>
<path d="M 110 140 H 210 V 188 H 310 V 236 H 410 V 284 H 510 V 332 H 610 V 380 H 650" fill="none" stroke="#2dd4bf" stroke-width="3"/>
<path d="M 104 396 L 650 396" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="110" y="424" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0</text>
<text x="230" y="424" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3</text>
<text x="350" y="424" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">6</text>
<text x="470" y="424" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">9</text>
<text x="590" y="424" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">12</text>
<text x="636" y="424" font-size="12" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">個月</text>
<text x="110" y="120" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每單位固定能力的價格（今天視為 $100）</text>
<rect x="660" y="130" width="192" height="310" rx="12" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="676" y="162" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">資料怎麼來</text>
<text x="676" y="188" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・34 條價格史</text>
<text x="676" y="208" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・119 次降價</text>
<text x="676" y="228" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・3 個公開來源</text>
<text x="676" y="248" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">　Epoch AI　14 條</text>
<text x="676" y="268" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">　Aider 排行榜　12 條</text>
<text x="676" y="288" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">　mini-SWE-agent　8 條</text>
<path d="M 676 306 L 844 306" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="676" y="332" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">每 2.5 個月減半</text>
<text x="676" y="356" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">95% 區間 2.2–2.8 個月</text>
<text x="676" y="376" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一年後：$100 → 約 $3.5</text>
<text x="676" y="396" font-size="11.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">階梯式：每月平均省 14%</text>
<text x="676" y="416" font-size="11.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">（平滑趨勢是 28%）</text>
<text x="110" y="470" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">降價是階梯，不是斜坡：等的時候，可能碰上很久沒有更便宜的新模型。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：固定能力的價格每 2.5 個月減半（34 條公開價格史、119 次降價）。階梯只是示意——真實降價是跳躍的，所以論文規劃時用每月 14% 的階梯速率，而不是 28% 的平滑趨勢。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG2 -->

支撐那個 14% 的，是 34 條公開價格史，共 119 次降價：

- 14 條來自 Epoch AI 的模型價格；
- 12 條是 Aider 程式碼編輯排行榜上，跑一次完整評測的成本；
- 8 條是 mini-SWE-agent（一個約百行、能跑任何模型的 agent）在 SWE-bench Verified 上跑一次的完整成本。

每條歷史各自跟到資料結束（2024 年 12 月至 2026 年 2 月）。合起來，固定能力的價格每 <strong>2.5 個月減半</strong>（95% 區間 2.2–2.8 個月）：今天要 $100 的事，一年後大約 $3.5。

一個容易被跳過的細節：降價是<strong>階梯</strong>，不是斜坡。論文把「可能碰上什麼樣的未來」平均掉之後，規劃用的速率是每月約 14%，而不是平滑趨勢的 28%——因為有時候會等很久都沒有更便宜的新模型。

<strong>查證落差</strong>：論文自己引用的 Epoch AI 2026 年研究，用「跑一次任務的成本」算，降得慢一些——每季 47%，也就是每 3.3 個月減半；而且新能力剛出現時降最快（每季 66%），兩年後放緩到每季 32%。所以「2.5 個月」是這 34 條歷史的平均，不是物理常數。

## 4. 大睡定理：答案是「大小」，不是「日期」

<!-- FIG3 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 440" role="img" aria-label="大睡定理的答案是一個「大小」，不是一個日期｜同樣 12 個月的專案，三個團隊的門檻差了 3 倍以上" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="438.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">大睡定理的答案是一個「大小」，不是一個日期</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同樣 12 個月的專案，三個團隊的門檻差了 3 倍以上</text>
<path d="M 514.0 130 L 514.0 372" fill="none" stroke="#30363d" stroke-width="1.5" stroke-dasharray="5 5"/>
<text x="524.0" y="124" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">12 個月的專案</text>
<text x="238" y="166" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">機器人新創</text>
<text x="238" y="186" font-size="11" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">θ=1、κ=0　自己訓 robot policy</text>
<rect x="250" y="148" width="158.4" height="44" rx="8" fill="#fbbf2422" stroke="#fbbf2488" stroke-width="1.5"/>
<text x="264" y="175" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">7.2 個月</text>
<text x="420.4" y="175" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">先睡</text>
<text x="238" y="246" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">博士生</text>
<text x="238" y="266" font-size="11" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">θ=0、κ=1　大型計畫搬到新語言</text>
<rect x="250" y="228" width="125.4" height="44" rx="8" fill="#2dd4bf22" stroke="#2dd4bf88" stroke-width="1.5"/>
<text x="264" y="255" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">5.7 個月</text>
<text x="387.4" y="255" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">先做研究、再等</text>
<text x="238" y="326" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">軟體公司</text>
<text x="238" y="346" font-size="11" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">θ=0.25、κ=0　vendor 模型上的 agent</text>
<rect x="250" y="308" width="506.0" height="44" rx="8" fill="#3fb95022" stroke="#3fb95088" stroke-width="1.5"/>
<text x="264" y="335" font-size="12.5" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">23.0 個月</text>
<text x="768.0" y="335" font-size="12.5" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">現在開工</text>
<text x="48" y="414" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">門檻＝等待仍然划算的最大專案大小；由降價速度、鎖定 θ、努力成本 κ 決定。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：論文附錄的三個算例，三個團隊的專案都是 12 個月，但門檻差了 3 倍以上。論文對機器人新創列出三個量測（7.2、4.9、10.8 個月），圖中畫的是規劃用的 7.2。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG3 -->

論文附錄給出四個算例，其中三個畫在圖 3 裡。三個團隊的專案都是 12 個月，但門檻差了 3 倍以上：

- 機器人新創自己訓 robot policy（θ=1、κ=0）：門檻 7.2 個月 → 先睡。論文對這個情境列出三個量測（7.2、4.9、10.8 個月），圖中畫的是規劃用的 7.2。
- 博士生要把大型科學計畫搬到新語言（θ=0、κ=1）：門檻 5.7 個月 → 先做研究，再等。
- 軟體公司在商用模型上做 coding agent（θ=0.25、κ=0）：門檻 23 個月 → 現在開工。



### 4.1 用 34 條價格史檢驗

<!-- FIG4 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 440" role="img" aria-label="依大小決定，比事先訂一個日期好得多｜34 條價格史 × 11 種規模 × 3 種鎖定 × 3 種努力成本" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="438.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">依大小決定，比事先訂一個日期好得多</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">34 條價格史 × 11 種規模 × 3 種鎖定 × 3 種努力成本</text>
<path d="M 250 130 L 250 280" fill="none" stroke="#30363d" stroke-width="1.5"/>
<text x="238" y="175" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">依大小決定（論文規則）</text>
<rect x="250" y="150" width="410.0" height="40" rx="8" fill="#2dd4bf1a" stroke="#2dd4bf88" stroke-width="1.5"/>
<rect x="605.0" y="150" width="55.0" height="40" rx="8" fill="#2dd4bf66" stroke="#2dd4bf" stroke-width="1.5"/>
<text x="672.0" y="175" font-size="13.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">71–82%</text>
<text x="238" y="255" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">事先訂一個固定日期</text>
<rect x="250" y="230" width="235.0" height="40" rx="8" fill="#7d85901a" stroke="#7d859088" stroke-width="1.5"/>
<rect x="385.0" y="230" width="100.0" height="40" rx="8" fill="#7d859066" stroke="#7d8590" stroke-width="1.5"/>
<text x="497.0" y="255" font-size="13.5" fill="#7d8590" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">27–47%</text>
<text x="48" y="118" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">抓到理論上最好節省的幾成</text>
<rect x="48" y="300" width="400" height="110" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="68" y="334" font-size="14" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">差在哪裡</text>
<text x="68" y="362" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">固定日期不看實際出了什麼模型：可能在大降價</text>
<text x="68" y="384" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">之後多睡，也可能在降價前一刻醒來。</text>
<rect x="460" y="300" width="400" height="110" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="480" y="334" font-size="14" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一直等也不行</text>
<text x="480" y="362" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1 個月的專案等到下一個模型，平均慢 4.6 倍；</text>
<text x="480" y="384" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">4 個月的慢 50%；8 個月打平。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：在 34 條價格史上，「依大小決定」的規則抓到理論最好節省的 71–82%，事先訂一個日期只有 27–47%。但一直等也不是答案：小專案一等等就慢好幾倍。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG4 -->

論文把規則放進 34 條價格史、11 種專案規模（2 週到 3 年）、3 種鎖定、3 種努力成本去跑：

- 「依大小決定」的規則，抓到理論上最好節省的 <strong>71–82%</strong>；
- 事先訂一個固定日期只有 <strong>27–47%</strong>，因為它不知道中間到底出了什麼模型（可能在大降價之後多睡，也可能在降價前一刻醒來）；
- 12 個月的綁定型專案，完工時間中位數縮短 <strong>37%</strong>；
- 在 92% 的情況不劣於「現在就開工」；剩下 8% 是 8–16 個月的專案剛好遇上降價來得太晚，中位晚 20%。

反過來，一直等也不行：1 個月的專案等到下一個模型，平均要 4.6 倍時間才完成；4 個月的專案慢 50%；8 個月打平；12 個月快 19%。

論文給了一個具體例子：2025 年 5 月看，這是一個 12 個月的綁定型專案；睡到 8 月，專案只剩 9.1 個月（繼續睡）；睡到 12 月，只剩 0.9 個月（醒）。結果在 12 月底做完，比 5 月就開工早了將近 5 個月，而且只花了 1/13 的工作量。論文說，在這段歷史上沒有任何固定開工日能做得更好。

<strong>同一個檢驗裡的醜話</strong>：規則在 Aider 的程式碼編輯價格史上只多賺 23%，因為那裡的價格掉得比其他來源慢。

## 5. 兩種工作：搬得走的，和搬不走的

<!-- FIG5 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 536" role="img" aria-label="兩種工作：搬得走的，和搬不走的｜可攜帶的成果換模型還能用，所以該現在做；綁定的成果換模型就作廢，所以值得等" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="534.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩種工作：搬得走的，和搬不走的</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">可攜帶的成果換模型還能用，所以該現在做；綁定的成果換模型就作廢，所以值得等</text>
<rect x="48" y="116" width="400" height="200" rx="12" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="68" y="150" font-size="15" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">可攜帶　portable　θ=0</text>
<text x="68" y="174" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">換了模型還能直接用</text>
<text x="68" y="206" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・問題陳述、驗證過的證明</text>
<text x="68" y="228" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・資料、測試、評測</text>
<text x="68" y="250" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・大部分 scaffold（外掛框架）</text>
<text x="68" y="288" font-size="13.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">⇒ 現在就該做</text>
<rect x="460" y="116" width="400" height="200" rx="12" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="480" y="150" font-size="15" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">綁定型　tied　θ=1</text>
<text x="480" y="174" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">換了模型就作廢</text>
<text x="480" y="206" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・自己訓的模型權重</text>
<text x="480" y="228" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・綁在固定硬件上的東西</text>
<text x="480" y="250" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・多數要重跑一次</text>
<text x="480" y="288" font-size="13.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">⇒ 值得等</text>
<rect x="48" y="340" width="804" height="176" rx="12" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="72" y="374" font-size="14.5" fill="#58a6ff" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">專用系統能撐多久？SWE-bench 的實測</text>
<text x="72" y="402" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・91 個系統（76 個 scaffold、15 個微調）自 2024 年 11 月起提交</text>
<text x="72" y="426" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・scaffold 中位保存期 2.8 個月；微調系統對上開源權重模型 1.8 個月</text>
<text x="72" y="450" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・榜首紀錄：一半在 11 天內被別人打破</text>
<text x="72" y="474" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・只靠更好的模型，通用 agent 2.3 個月就追平 → 保存期短是可預期的</text>
<text x="72" y="498" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">・留意：scaffold 的優勢有一部分可能只是對 benchmark 調參</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 5：可攜帶與綁定型工作的分野，以及 SWE-bench 上專用系統的保存期實測——一個 scaffold 大約三個月就被下一個模型追平，但這些成果本身可以搬到新模型上。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG5 -->

θ 是整篇論文的樞紐，它問的其實是一個很日常的問題：<strong>你現在做的東西，換了模型還算不算數？</strong>

論文在 2026 年的案例裡看到的是：問題陳述、驗證過的證明、資料可以整包帶到新模型上；自己訓出來的權重不行。

專用系統能撐多久，論文用 SWE-bench 實測：2024 年 11 月以來提交的 91 個系統裡（76 個 scaffold、15 個微調），scaffold 的中位保存期是 2.8 個月，微調系統對上開源權重模型是 1.8 個月；榜首紀錄一半在 11 天內就被打破。Anthropic 為 Claude 3.7 Sonnet 做的 scaffold 在 2025 年 2 月解掉 63%，到 5 月 Claude 4 Sonnet 用通用 agent 就做到 65%——保存期 2.9 個月。

<strong>但這裡要打個折</strong>：論文自己指出，scaffold 的優勢有一部分可能只是對 benchmark 調參——換別人來跑就消失；Terminal-Bench 2.0 上五個 agent 對 mini-SWE-agent 的中位優勢大約是零，METR 也發現 Claude Code、Codex 打不贏預設 scaffold。所以「scaffold 有價值」的重點不在它的分數，而在它可以<strong>搬到新模型上</strong>。

## 6. 四種人，四種答案

| 情境 | θ | κ | 門檻 | 論文建議 | 為什麼 |
|---|---|---|---|---|---|
| 機器人新創自己訓 policy | 1 | 0 | 7.2 個月 | 先睡，中位約 4 個月後開工；平均 9 個月完成（原本 12） | 睡前先把機器人資料、示範、測試任務準備好——這些搬得走 |
| 博士生把大型計畫搬到新語言 | 0 | 1 | 5.7 個月 | 先做研究，再等（中位 5 個月） | 平均晚 2 個月完成（第 8.5 對第 6.4 個月），但只花 2.2 個月做那件事（原本 6.4） |
| 軟體公司在商用模型上做 agent | 0.25 | 0 | 23 個月 | 現在開工，每個新模型都把 scaffold 搬上去 | scaffold 三個月內就被追平，但搬得走 |

## 7. 競爭：為什麼比賽中的隊伍睡得少

<!-- FIG6 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 480" role="img" aria-label="為什麼比賽中的隊伍睡得少｜獨自工作最好的開工日，在有人搶先時會塌掉" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="478.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">為什麼比賽中的隊伍睡得少</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">獨自工作最好的開工日，在有人搶先時會塌掉</text>
<rect x="48" y="150" width="182" height="104" rx="10" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="139.0" y="200.0" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩隊都想等到門檻</text>
<text x="139.0" y="222.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">獨自工作時最好的開工日</text>
<path d="M 232 202 L 256 202" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="258" y="150" width="182" height="104" rx="10" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="349.0" y="200.0" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">但只要有一隊早醒</text>
<text x="349.0" y="222.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">先做完的人獨贏</text>
<path d="M 442 202 L 466 202" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="468" y="150" width="182" height="104" rx="10" fill="#1c2230" stroke="#f472b666" stroke-width="1.5"/>
<text x="559.0" y="200.0" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以兩隊都提早開工</text>
<text x="559.0" y="222.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">誰也不敢真的睡</text>
<path d="M 652 202 L 676 202" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="678" y="150" width="182" height="104" rx="10" fill="#1c2230" stroke="#f472b666" stroke-width="1.5"/>
<text x="769.0" y="200.0" font-size="13" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">多花的努力</text>
<text x="769.0" y="222.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">可能接近獎金的價值</text>
<rect x="48" y="286" width="400" height="120" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="68" y="320" font-size="13.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">綁定型工作：競爭幾乎不改變答案</text>
<text x="68" y="352" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">反正醒著的人也快不了多少，搶跑沒有意義。</text>
<rect x="460" y="286" width="400" height="120" rx="12" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="480" y="320" font-size="13.5" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">可攜帶工作：競爭改變很大</text>
<text x="480" y="352" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">先做先得，所以兩隊都不敢睡。</text>
<text x="48" y="444" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">分享（論文、開源權重、人跳槽）會緩和搶跑；反過來，如果對手能抄你的成果，兩隊反而都等得太晚。</text>
</svg>
<figcaption class="image-caption" style="opacity:1;margin-bottom:0;font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 6：等待競賽的推理鏈。論文用賽局模型證明：競爭幾乎不改變綁定型工作的答案，但對可攜帶的工作，兩隊都會提早開工，多花的努力可能接近獎金的價值。｜手繪 SVG 圖表</figcaption>
</figure>
<!-- /FIG6 -->

前面都是「一個人做」的世界。加上對手，結論會變，但變得不多而且方向清楚：<strong>競爭幾乎不改變綁定型工作的答案，對可攜帶的工作改變很大</strong>。

論文用賽局模型說明了兩件事。第一，如果兩隊都想睡到獨自最好的開工日，那任何一隊只要早醒一點就獨贏；另一隊再早一點……一路捲到多花的努力接近獎金的價值。第二，如果成果可以分享（論文、開源權重、人跳槽），搶跑會緩和；反過來，如果對手能抄你的成果，兩隊反而都等得太晚。

現實世界的兩個例子：

- 2026 年 8 月，Julia Stadlmann 研究質數間隙約兩年，把紀錄界從 246 降到 240。三天之內，兩個用 AI 的團隊把它降到 212，再降到 186。
- 2024 年，非職業數學家 Wouter van Doorn 請了半年假做數學，理由是他看到 AI 進步的速度：「如果我要把這些專案做完、而且要算我的，現在就是時候。」

## 8. 作者自己承認的限制

這篇論文可貴的地方，是它把自己的弱點寫在第 6.3 節：

- <strong>有人得醒著。</strong>論文把 AI 的進步當成外生條件，但那個進步是醒著的人做出來的：訓練模型、寫測試、收資料。如果所有人都睡，就沒有更強的模型可等。這是給<strong>一個團隊</strong>的建議，不是給整個領域的。
- <strong>工作會教人。</strong>團隊邊做邊學、公司得先建立技能與資料，這些在論文裡是負鎖定——它會縮短睡眠，學得夠多就不用睡。
- <strong>進步可能停滯。</strong>所以論文建議設鬧鐘：按過去的節奏，九個月沒有任何一次降價大約只有十分之一的機會，真的遇到就該認為節奏變慢了、該醒。
- <strong>θ 與 κ 得自己估。</strong>估錯，結論就錯。論文能給的是判準，不是你的數字。
- <strong>資料有截止日。</strong>價格史跟到 2026 年初至年中，之後的變化不在樣本裡。

## 9. 迷因之外：三種人

把論文放回現實，還有一種區分比 θ 更直觀——你在這場遊戲裡是哪一種人。

<strong>出題者</strong>在乎的是問題被解決，不在乎誰解決。模型更強是好消息，搶先做沒有意義。李開復也提醒過，每間企業真正獨特的部分，是不會「大睡」的（[報導](https://news.futunn.com/hk/post/1008031161)）。

<strong>解題者</strong>的處境不同。撞牆期看似浪費，其實是在累積判斷力與手感：沒有這些鋪墊，模型再強也只是模型強，你沒有能力判斷它的答案對不對，也不知道下一個該問什麼。

<strong>正在建造模型的人</strong>最不像會睡的那一種。一位 DeepSeek 研究員在年終總結裡寫道，他現在做的算子庫維護、教 AI 寫算子，幾個月內就會被新模型輕鬆取代；但如果現在不做，「屆時的模型」就不會到來。他把大睡形容成慢性自殺（[報導](https://www.bastillepost.com/hongkong/article/17498867)）。

三種人的答案剛好對上論文的三個參數：出題者看的是 W（專案多大），解題者在累積負鎖定（θ<0），造模型的人在生產別人等待的那個進步。

## 10. 所以，到底睡不睡？

用三個問題自問：

1. 這件事會不會被下一代模型輕鬆取代？如果會，而且成果帶不走，可以放一放。
2. 做這件事會不會讓我長出別人拿不走的判斷力？如果會，就算模型做得到，你也值得自己走一遍。
3. 我做的事是不是模型進步的燃料，例如資料、評測、獨特場景？如果是，現在就該動手。

三題答完，再加一件事：<strong>設鬧鐘</strong>。論文給的鬧鐘不是日期，是條件——例如「下一個更便宜的模型出來就重算一次」，或是「連續九個月沒有新東西，就當節奏變慢了」。

所以大睡理論不是叫人躺平，而是叫人別把力氣花在注定被淘汰的地方。睡一覺可以，但要設好鬧鐘。醒來時，你得還有能力看懂那個「美好新世界」，並且在裡面有一席之地。

## 11. 參考資料

| 項目 | 網址 | 實查結果 |
|---|---|---|
| Liu & Zheng, The Big Sleep Theory（2026-12-23） | [arXiv:2612.38354](https://arxiv.org/abs/2612.38354) | 摘要核對過：2.5 個月減半、71–82% vs 27–47%、七個月門檻、34 條價格史 |
| 同一篇的實證細節 | [HTML 全文](https://arxiv.org/html/2612.38354v1) | 第 3–5 節與附錄 D：119 次降價、91 個 SWE-bench 系統、保存期 2.8／1.8 個月、四個算例的門檻 7.2／5.7／23 |
| 大睡理論的報導 | [bastillepost](https://www.bastillepost.com/hongkong/article/17441877) | 迷因起源與擴散時間（2026 年 10 月起） |
| DeepSeek 研究員的年終總結 | [bastillepost](https://www.bastillepost.com/hongkong/article/17498867) | 「大睡是慢性自殺」一語出自該報導 |
| 李開復的提醒 | [news.futunn](https://news.futunn.com/hk/post/1008031161) | 「企業獨特的部分不會大睡」 |
| 中文讀後感（入門版） | [lukehou](https://lukehou.com/insights/ai-big-sleep-theory-learning) | 早期中文整理，適合入門；數字以論文為準 |

> <strong>查證說明</strong>：本文數據於 2027-01-01 直接讀取 arXiv 摘要與 HTML 全文核對；價格衰減、門檻與保存期都是論文對 2024–2026 資料的估計，會隨新模型改變。<br />
> <strong>封面與圖表</strong>：封面由本機 ComfyUI 的 Qwen-Image 2.1 生成（1344×768、刻意不含文字，seed 7303）；內文六張圖都是手繪內嵌 SVG——含中文標籤的圖表交給 AI 生圖只會爛成方塊。

| 研究團隊做難題 benchmark | — | 0 | — | 現在開工，題目要夠硬 | FrontierMath Tier 4 已被最新模型拿到 100%；68 個 Erdős 問題，最好的模型只解了 37% |
