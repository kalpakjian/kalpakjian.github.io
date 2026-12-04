---
title: 不用拖節點，只要一行指令：一個執行檔就把 54B 影片模型跑起來
date: 2026-12-05 20:00:00
categories:
  - AI 研究札記
tags:
  - MiniMax-H3
  - tela
  - C++20
  - CUDA
  - ComfyUI
  - 量化
  - 稀疏注意力
  - Agent
  - 導讀
index_img: /img/covers/tela-h3-cpp-engine-zh.png
banner_img: /img/covers/tela-h3-cpp-engine-zh.png
---

![一個執行檔就能生成影片](/img/covers/tela-h3-cpp-engine-zh.png)

## 一句話總結

有人把一個「看文字就能生成影片加配音」的巨型 AI 模型，從拖線的圖形介面裡拆出來，
改寫成<strong>一個黑色小視窗就能跑完的程式</strong>。
好處是電腦不必先裝一堆 Python 套件，也不用記幾十個節點怎麼接；
代價是它只認 NVIDIA 顯卡，而且那些「快幾倍」的數字都有前提。
這篇把來龍去脈講一遍，順便把宣傳裡沒寫的部分補上。

## 1. 先搞懂五個名字

| 名詞 | 白話解釋 |
|---|---|
| MiniMax-H3 | 一個會「吃文字、吐影片和聲音」的 AI 模型，裡面有 540 億個可調的參數 |
| ComfyUI | 一個網頁介面，把 AI 的每個步驟畫成方塊，使用者自己拉線把方塊接起來 |
| 顯卡記憶體 | 顯卡上的桌面。模型是書，桌面不夠大就放不下，只能一直換書 |
| 量化 | 把每個參數從「很細的小數」改成「比較粗的刻度」，檔案變小，答案稍微失真 |
| Agent | 會自己讀說明、自己執行指令的 AI 助手，例如 Claude Code、Codex |

## 2. 故事是這樣開始的

MiniMax-H3 這個模型很大：540 億個參數，光是「腦」的部分就要 21 GB 的顯卡記憶體。

大家原本怎麼用它？開 ComfyUI，把「載入模型 → 讀文字 → 去雜訊 25 次 → 解碼成畫面」
排成四個方塊，再用滑鼠把線接起來。人類看得懂，因為畫面很直觀。

問題是<strong>機器人看不懂</strong>。AI 助手不會拖滑鼠接線，它只會執行指令。
這個專案的開頭第一句話就是針對這件事：

> Agents do not connect nodes with wires. They run code.<br />
> （Agent 不用線接節點，Agent 直接跑程式。）

於是作者把整條流程重寫成 C++20 加 CUDA 的原生程式，編譯出一個 `tela.exe`，
用法變成一行字：`tela render --prompt "a cat" --size 736x1312 -o cat.mp4`。

<figure style="margin:24px 0;padding:14px 12px;overflow-x:auto;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 520" role="img" aria-label="ComfyUI 拖線與 tela 一行指令的做事方式對照" style="width:100%;height:auto;display:block">
<defs><marker id="mfbbf24" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#fbbf24"/></marker><marker id="m2dd4bf" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#2dd4bf"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="518.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩種做法：人手接線，還是叫程式跑</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">左邊是畫圖，右邊是寫字；差別在「誰記得步驟」</text>
<rect x="48" y="108" width="384" height="368" rx="12" fill="#141a22" stroke="#30363d" stroke-width="1.5"/>
<text x="66" y="136" font-size="15.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">人類的做法：ComfyUI</text>
<rect x="72" y="158" width="336" height="48" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="240.0" y="187.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">載入模型</text>
<path d="M 240 206 L 240 218" fill="none" stroke="#fbbf24" stroke-width="2" marker-end="url(#mfbbf24)"/>
<rect x="72" y="220" width="336" height="48" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="240.0" y="249.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">把文字變成向量</text>
<path d="M 240 268 L 240 280" fill="none" stroke="#fbbf24" stroke-width="2" marker-end="url(#mfbbf24)"/>
<rect x="72" y="282" width="336" height="48" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="240.0" y="311.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">去雜訊 25 次</text>
<path d="M 240 330 L 240 342" fill="none" stroke="#fbbf24" stroke-width="2" marker-end="url(#mfbbf24)"/>
<rect x="72" y="344" width="336" height="48" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="240.0" y="373.4" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">解碼成畫面</text>
<text x="240" y="430" font-size="12.5" fill="#f472b6" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">少接一條線、順序錯一次，整張圖就不動</text>
<text x="240" y="452" font-size="12.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">想自動跑？還得另外寫 API 程式</text>
<rect x="468" y="108" width="384" height="368" rx="12" fill="#141a22" stroke="#30363d" stroke-width="1.5"/>
<text x="486" y="136" font-size="15.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">程式的做法：tela</text>
<rect x="486" y="156" width="348" height="150" rx="10" fill="#081014" stroke="#2dd4bf88" stroke-width="1.5"/>
<text x="500" y="184" font-size="13" fill="#3fb950" font-weight="700" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">$ tela render \</text>
<text x="512" y="208" font-size="12.5" fill="#8b949e" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">--prompt "a cat" \</text>
<text x="512" y="230" font-size="12.5" fill="#8b949e" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">--size 736x1312 \</text>
<text x="512" y="252" font-size="12.5" fill="#8b949e" font-family="'Cascadia Mono',Consolas,'Courier New',monospace">-o cat.mp4</text>
<text x="500" y="284" font-size="12" fill="#2dd4bf" font-family="'Cascadia Mono',Consolas,'Courier New',monospace"># 沒有節點、沒有連線</text>
<path d="M 660 316 L 660 344" fill="none" stroke="#2dd4bf" stroke-width="2" marker-end="url(#m2dd4bf)"/>
<rect x="520" y="346" width="280" height="56" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="660.0" y="372.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">cat.mp4</text>
<text x="660.0" y="394.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">影片＋聲音，一次做完</text>
<text x="660" y="434" font-size="12.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Agent 讀得懂、跑得動、可以重複</text>
<text x="660" y="456" font-size="12.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">改參數只要改一行字</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：同一件事的兩種寫法。左邊每個方塊都要人手接線，右邊把整條流程收成一行指令——<strong>這才是 tela 存在的理由，不是「比較快」</strong>。</figcaption>
</figure>

## 3. 它變快的三個手法（都用生活比喻）

### 3.1 減肥：把每個旋鈕的刻度變粗

原本每個參數用 16 位元儲存，量化之後只用 4 位元——<strong>同一個東西，用更粗的刻度記錄</strong>。
就像一本四萬頁的百科，改寫成一萬頁：重點都還在，但小字、細圖會先不見。

21 GB 的模型因此變成 11.8 GB。作者還多做了一步「校準」：先拿 18 段不同風格的影片
觀察模型哪裡最敏感，再決定哪些數字可以粗一點、哪些不行。這步是他們最實在的工程。

### 3.2 少看幾眼：不必每個地方都仔細讀

生成影片時，畫面的每個小塊都要「互相看一遍」，這段計算叫注意力，而且畫面越長越貴。
他們的做法是先花很少的力氣算出「哪裡最相關」，然後<strong>只精算 10% 到 20% 的區塊</strong>，
其餘用平均代替。

論文自己寫得很清楚：只看 10% 時快 2.49 倍，但和完整版比只有 24.81 dB 的相似度；
放寬到 20% 是 2.26 倍、26.76 dB。24 dB 不是「一模一樣」，是「同一個場景，但細節不一樣」。

### 3.3 分段拍：長片拆成幾段再黏起來

60 秒的影片塞不進一張顯卡，就切成 20 秒一段，前後重疊幾格，最後融合接起來。
<strong>記憶體不會漲，但時間會照著段數漲</strong>，而且接縫與聲音的連續性要另外處理。

<figure style="margin:24px 0;padding:14px 12px;overflow-x:auto;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" role="img" aria-label="影片模型加速的三種手法：量化、稀疏注意力、時間分段" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="498.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">快，是怎麼換來的</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">三種省力方式，各自標了代價——不是白送</text>
<rect x="48" y="112" width="260" height="250" rx="12" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="66" y="146" font-size="16" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1  減肥</text>
<text x="66" y="170" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">把每個旋鈕的刻度變粗</text>
<text x="66" y="208" font-size="12" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">好處</text>
<text x="66" y="230" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">權重從 16 位元壓到 4 位元</text>
<text x="66" y="251" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">21 GB 的模型變成 11.8 GB</text>
<text x="66" y="284" font-size="12" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">代價</text>
<text x="66" y="306" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">答案會失真一點點</text>
<text x="66" y="327" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">細節、文字最明顯</text>
<rect x="320" y="112" width="260" height="250" rx="12" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="338" y="146" font-size="16" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2  少看幾眼</text>
<text x="338" y="170" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">不必每個字都仔細讀</text>
<text x="338" y="208" font-size="12" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">好處</text>
<text x="338" y="230" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">只看 10~20% 的關鍵區塊</text>
<text x="338" y="251" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">注意力計算快 2.3~2.5 倍</text>
<text x="338" y="284" font-size="12" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">代價</text>
<text x="338" y="306" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">跟原版相似度 24.8~26.8 dB</text>
<text x="338" y="327" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">頭髮、紋理會先鬆掉</text>
<rect x="592" y="112" width="260" height="250" rx="12" fill="#1c2230" stroke="#c084fc66" stroke-width="1.5"/>
<text x="610" y="146" font-size="16" fill="#c084fc" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">3  分段拍</text>
<text x="610" y="170" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">長片拆成幾段再黏起來</text>
<text x="610" y="208" font-size="12" fill="#3fb950" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">好處</text>
<text x="610" y="230" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">20 秒 5 段、峰值 15.5 GiB</text>
<text x="610" y="251" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">影片再長，記憶體也不漲</text>
<text x="610" y="284" font-size="12" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">代價</text>
<text x="610" y="306" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">接縫、聲音要另外處理</text>
<text x="610" y="327" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">時間也跟著變長</text>
<rect x="48" y="386" width="804" height="66" rx="10" fill="#151a21" stroke="#30363d" stroke-width="1.5"/>
<text x="66" y="414" font-size="14" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">三種可以疊加，代價也會疊加：快 2 倍，不等於看起來一樣。</text>
<text x="66" y="438" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以別只讀分數（24 dB 與 30 dB 的差別，肉眼看得出來）；要驗，就自己看十秒畫面。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：三個省力手法與各自的代價。<strong>加速主要來自「少算」與「少搬」，所以一定要問「少了什麼」</strong>；卡片上的分數都出自官方文件與論文。</figcaption>
</figure>

## 4. 那些數字要怎麼讀

同一個專案，官方首頁與技術文件的說法差很多。把它們並排看，就知道哪些是「真的」，哪些是「有前提」：

| 宣傳說法 | 實際查到的數字 | 怎麼理解 |
|---|---|---|
| 冷啟動快 3.2 倍 | 4.41 秒 縮到 1.13 秒 | 真的，但這是<strong>開機載入</strong>，不是生成變快（省掉 Python 啟動） |
| 最高提速 81% | 論文 2.49 倍（只算 10% 區塊） | 真的，代價是相似度掉到 24.8 dB |
| 砍掉近四成顯卡記憶體 | 21 GB 變成 11.8 GB | 真的，這是這個專案最紮實的一項 |
| 6 GB 小顯卡也能跑 | 靠每秒 26.9 GB 的串流搬資料 | 真的能跑，但速度會掉一大截，別期待即時 |
| 60 秒長片記憶體不漲 | 20 秒 5 段峰值 15.5 GiB | 真的，但靠分段，接縫要自己驗 |
| 4090 比 ComfyUI 快 | 34.6 秒 對 27.9 秒（INT8）、33.4 秒（主推的 11.8 GB 權重） | 主推的那組<strong>只快 4%</strong>，快的其實是另一組 |

還有一句是他們技術文件裡自己寫的：在 4090 上，他們自己寫的注意力計算要 66.3 毫秒，
而現成的 SageAttention 只要 61.3 毫秒。<strong>所以它不是「每個零件都比別人快」，而是「整條流程排得比較順」</strong>——
省掉 Python 的來回搬資料、省掉重複計算、把該跳過的跳過。

## 5. 該不該用：先看你是哪一種人

<figure style="margin:24px 0;padding:14px 12px;overflow-x:auto;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" role="img" aria-label="三種讀者該不該用 tela 的判斷" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">該不該用：先看你是哪一種人</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">三種情況、三種答案；每一種都是實話</text>
<rect x="48" y="108" width="260" height="196" rx="12" fill="#1c2230" stroke="#7d859066" stroke-width="1.5"/>
<text x="66" y="142" font-size="14.5" fill="#7d8590" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">A  沒有 NVIDIA 顯卡</text>
<text x="66" y="176" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Mac、AMD、內顯都不行</text>
<text x="66" y="198" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">只支援 30／40／50 系</text>
<path d="M 66 224 L 290 224" fill="none" stroke="#2a323c" stroke-width="1.2"/>
<text x="66" y="254" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 先去用網頁服務</text>
<text x="66" y="278" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">　 或租雲端機器</text>
<rect x="320" y="108" width="260" height="196" rx="12" fill="#1c2230" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="338" y="142" font-size="14.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">B  有 4090，只想快點出片</text>
<text x="338" y="176" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">單條 3 秒短片：快 4%</text>
<text x="338" y="198" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">要快，外掛加速就夠</text>
<path d="M 338 224 L 562 224" fill="none" stroke="#2a323c" stroke-width="1.2"/>
<text x="338" y="254" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ ComfyUI 繼續用</text>
<text x="338" y="278" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">　 tela 沒必要換</text>
<rect x="592" y="108" width="260" height="196" rx="12" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="610" y="142" font-size="14.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">C  要批量、要接程式</text>
<text x="610" y="176" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">一行指令、常駐服務</text>
<text x="610" y="198" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">半秒收回 12.7 GB 記憶體</text>
<path d="M 610 224 L 834 224" fill="none" stroke="#2a323c" stroke-width="1.2"/>
<text x="610" y="254" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ 換的理由是這個</text>
<text x="610" y="278" font-size="13.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">　 不是速度</text>
<rect x="48" y="330" width="804" height="104" rx="10" fill="#151a21" stroke="#f472b655" stroke-width="1.5"/>
<text x="66" y="358" font-size="13.5" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">動心之前，先看清楚三件事</text>
<text x="66" y="384" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 授權：個人免費；公司要「年營收與外部投資都低於 100 萬美元」才算免費。</text>
<text x="66" y="406" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② Windows 能跑（有預編譯版），但要 CUDA 12.8、CMake 3.28、VS 2022 與 ffmpeg。</text>
<text x="66" y="428" font-size="12.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">③ 目前 v0.4.1、一百多次提交，主要靠一個人維護——別當成不能斷的生產線。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：三種讀者三種答案。<strong>如果你只是想把一條短片生出來，tela 不會讓你快多少；它的價值在「可以塞進程式裡」</strong>。</figcaption>
</figure>

再補三件宣傳沒強調的事：

1. <strong>顯卡限定</strong>：只支援 NVIDIA 30／40／50 系。30、40 系要下 11.8 GB 的 INT4 權重，
   50 系與 Blackwell 要下 12.8 GB 的 NVFP4 版，兩者不能混用。
2. <strong>授權不是 open source</strong>：它是「原始碼可看」的授權，個人、學術免費；
   公司要「年營收與外部投資都低於 100 萬美元」才免費，超過要先談商業授權。
   模型本身的權重另外受 MiniMax 的社群授權約束。
3. <strong>它很年輕</strong>：版本 v0.4.1、一百多次提交、主要靠一個人維護。
   好處是程式碼乾淨、測試做到位元級比對；風險是別把不能斷的生產線押在它身上。

## 6. 我的實務結論

一句話：<strong>把它當成「能塞進程式裡的轉接頭」，不要當成「加速神器」</strong>。

- 只想把一條短片生出來、只想要快 → 繼續用 ComfyUI，掛上加速外掛就夠了。
- 要讓 Agent 半夜自動出一百條片、要能一行指令重跑、要一個介面就把 12.7 GB 記憶體收回來 →
  這才是它真正值錢的地方，同類工具目前很少。
- 要商用 → 先看授權門檻，再決定要不要投人力。

## 7. 原文與延伸

| 項目 | 網址 | 查到的狀況 |
|---|---|---|
| 引擎倉庫 | [sfumato-ai/tela](https://github.com/sfumato-ai/tela) | 289 星、101 次提交、v0.4.1 |
| INT4 權重（30／40 系） | [MiniMax-H3-INT4](https://huggingface.co/sfumato-ai/MiniMax-H3-INT4) | 三檔各約 11.8 GB，7.9k 次下載 |
| NVFP4 權重（50 系） | [MiniMax-H3-NVFP4](https://huggingface.co/sfumato-ai/MiniMax-H3-NVFP4) | 三檔各約 12.8 GB |
| 基底模型 | [MiniMaxAI/MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 545 萬次下載，2026-11 更新 |
| 稀疏注意力論文 | [arXiv:2611.24256](https://arxiv.org/abs/2611.24256) | 10% 密度 2.49 倍、24.81 dB |
| 免解碼器方法 | [arXiv:2611.22287](https://arxiv.org/abs/2611.22287) | 直接預測像素，省掉 2.4B 的解碼器 |
| 使用條款 | [LICENSE](https://github.com/sfumato-ai/tela/blob/main/LICENSE) | 年營收與外部投資皆低於 100 萬美元才免費 |

> <strong>查證說明</strong>：本文數據於 2026-12-05 直接讀取一手來源（倉庫 README、技術文件、論文摘要、Hugging Face API），
> 不是轉抄二手貼文。<br />
> 星數、版本、下載量這些會變；「單條短片只快 4%」「24.8 dB 的相似度」這兩件事我沒有在自己機器上重跑，
> 數字取自官方同一張表與論文自述。<br />
> <strong>封面與圖表</strong>：封面由本機 ComfyUI 的 Qwen-Image 生成，刻意不含文字；
> 三張圖表是手繪內嵌 SVG——有中文標籤的圖交給 AI 生圖會爛成方塊。
