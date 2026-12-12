---
title: 把「睇圖」搬回本機：metadata、CLIP、人眼的三層分工
date: 2026-12-12 20:00:00
categories:
  - AI 研究札記
tags:
  - CLIP
  - Wikimedia Commons
  - 圖片比對
  - 本地模型
  - OCR 校對
index_img: /img/covers/local-image-verification-zh.png
banner_img: /img/covers/local-image-verification-zh.png
---

> 一句話：AI 助手「看圖」的額度用完，不等於要停手。把「認身份」交給 metadata、把「揀相似」交給本機模型、把「收貨」留給人眼，三層分工就撐得住。

## 問題不是「看不看得到」，是「點樣可靠」

手上有一本 95 頁掃描書，OCR 後有 159 張圖。為了做「新舊對照」，要從 Wikimedia Commons 找同一個地標的彩色照片，配到原書的黑白掃描旁邊。

難處不在找圖：Commons 有幾十萬張香港照片。難處在<strong>判斷哪一張才是同一座建築、同一個角落</strong>。而當時，助手逐張看圖的額度已經用完——73 對候選，一對都無法親眼核對。

停手是最安全的做法，但不是唯一做法。真正要回答的問題是：<strong>「睇圖」這個動作，可不可以拆開，逐件交本地做？</strong>

## 架構：四層，各管一件事

| 層 | 回答什麼 | 用什麼 | 可靠性 |
|---|---|---|---|
| ① 身份 | 係唔係同一景物 | Wikimedia 分類、授權 metadata | 硬保證（100%） |
| ② 相似 | 邊一張最似 | CLIP ViT-B-32，再用 ViT-L-14 覆核 | 排序分（0–1） |
| ③ 成對判斷 | 兩張相係唔係同一座樓 | 本機 VLM（gemma4:12b → qwen4） | 有理由的判斷 |
| ④ 接受 | 用唔用 | 人眼五秒 | 最終判斷 |

關鍵是<strong>不要用第 ② 層去做第 ① 層的事</strong>：相似度再高，都唔等於「同一座建築」。相反，只要分類對，即使相似度低，都唔會認錯樓。

<figure><svg viewBox="0 0 720 200" width="100%" role="img" aria-label="四層架構：身份、相似、成對判斷、接受" xmlns="http://www.w3.org/2000/svg" style="max-width:720px;background:#0b1220;border:1px solid rgba(34,211,238,.28);border-radius:12px;box-shadow:0 1px 0 rgba(34,211,238,.18),0 12px 32px rgba(0,0,0,.45)"><defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22d3ee" stop-opacity=".55"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".12"/></linearGradient></defs><text x="16" y="26" font-size="14" font-weight="700" fill="#e6edf3">四層分工：每層只答一條問題</text><rect x="16" y="46" width="156" height="112" rx="12" fill="#0f1720" stroke="#22d3ee" stroke-width="1.4" stroke-opacity=".75" filter="url(#glow)"/><text x="94.0" y="74" text-anchor="middle" font-size="14" font-weight="700" fill="#22d3ee">① 身份</text><text x="94.0" y="102" text-anchor="middle" font-size="13" fill="#e6edf3">Wikimedia 分類</text><text x="94.0" y="126" text-anchor="middle" font-size="11" fill="#8b949e">同一景物 → 硬保證</text><path d="M179 102 h16" stroke="#22d3ee" stroke-width="1.6" stroke-opacity=".8"/><path d="M195 102 l-6 -4 v8 z" fill="#22d3ee"/><rect x="204" y="46" width="156" height="112" rx="12" fill="#0f1720" stroke="#a78bfa" stroke-width="1.4" stroke-opacity=".75" filter="url(#glow)"/><text x="282.0" y="74" text-anchor="middle" font-size="14" font-weight="700" fill="#a78bfa">② 相似</text><text x="282.0" y="102" text-anchor="middle" font-size="13" fill="#e6edf3">CLIP 排序</text><text x="282.0" y="126" text-anchor="middle" font-size="11" fill="#8b949e">同分類內誰最似</text><path d="M367 102 h16" stroke="#22d3ee" stroke-width="1.6" stroke-opacity=".8"/><path d="M383 102 l-6 -4 v8 z" fill="#22d3ee"/><rect x="392" y="46" width="156" height="112" rx="12" fill="#0f1720" stroke="#f472b6" stroke-width="1.4" stroke-opacity=".75" filter="url(#glow)"/><text x="470.0" y="74" text-anchor="middle" font-size="14" font-weight="700" fill="#f472b6">③ 成對判斷</text><text x="470.0" y="102" text-anchor="middle" font-size="13" fill="#e6edf3">本機 VLM</text><text x="470.0" y="126" text-anchor="middle" font-size="11" fill="#8b949e">兩張係唔係同一座</text><path d="M555 102 h16" stroke="#22d3ee" stroke-width="1.6" stroke-opacity=".8"/><path d="M571 102 l-6 -4 v8 z" fill="#22d3ee"/><rect x="580" y="46" width="156" height="112" rx="12" fill="#0f1720" stroke="#fbbf24" stroke-width="1.4" stroke-opacity=".75" filter="url(#glow)"/><text x="658.0" y="74" text-anchor="middle" font-size="14" font-weight="700" fill="#fbbf24">④ 接受</text><text x="658.0" y="102" text-anchor="middle" font-size="13" fill="#e6edf3">人眼五秒</text><text x="658.0" y="126" text-anchor="middle" font-size="11" fill="#8b949e">最後把關</text><text x="16" y="180" font-size="11" fill="#8b949e">分類錯 → 之後全錯；分數高 ≠ 同一景物；VLM 只做過濾（召回 0.44）；人眼收貨。</text></svg><figcaption>四層分工：每層只答一條問題，錯了就整條鏈歪。</figcaption></figure>

## 先試錯：像素比對為何不行

最直觀的做法是特徵點比對：SIFT／ORB 找關鍵點，再用 RANSAC 計「對得上的點」有幾多。用兩對已知正確的圖做標準答案，實測結果如下。

| 方法 | 正確配對 | 錯誤配對 | 判斷 |
|---|---|---|---|
| ORB + RANSAC | 7 內點 | 10 內點 | 分唔開 |
| SIFT + RANSAC | 26 內點 | 40 內點 | 錯配反而高分 |
| SIFT + 雙向互最近鄰 | 0 內點 | 0 內點 | 連正確都清零 |

原因很物理：網點印刷的黑白掃描、與現代數碼彩色照片，光源、鏡頭、裁切、年代全部不同。同一座建築的紋理，在兩張圖上根本不是同一堆像素。

所以這條路只保留一個用途——<strong>自我檢查</strong>：同一張圖配自己，內點 3000，證明流程本身冇壞。

## 第①層：用分類做「身份證」

Wikimedia 的分類體系，等於一個人工審核過的標籤庫：`Category:Cenotaph, Hong Kong` 裡的照片，一定係同一座紀念碑。這一層不靠像素，靠人工分類，所以可以當作硬保證。

實作上要處理三件事：解析分類名（`Bishop's House` 係外國同名教堂，香港那座要另找）、抓授權與作者（CC BY-SA 要署名）、以及節流（Wikimedia 對密集請求很敏感，實測會被 429 封 IP）。

## 第②層：CLIP 只負責排序

CLIP 把圖片與文字映射到同一個向量空間，兩張圖的向量夾角，就是「語意相似度」。

<figure><svg viewBox="0 0 720 300" width="100%" role="img" aria-label="SIFT 內點數與 CLIP 相似度對照" xmlns="http://www.w3.org/2000/svg" style="max-width:720px;background:#0b1220;border:1px solid rgba(34,211,238,.28);border-radius:12px;box-shadow:0 1px 0 rgba(34,211,238,.18),0 12px 32px rgba(0,0,0,.45)"><defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22d3ee" stop-opacity=".55"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".12"/></linearGradient></defs><text x="16" y="26" font-size="14" font-weight="700" fill="#e6edf3">像素特徵 vs CLIP：同一任務，兩種尺度</text><rect x="16" y="44" width="330" height="232" rx="12" fill="#0f1720" stroke="#222b36"/><text x="181" y="70" text-anchor="middle" font-size="12" font-weight="700" fill="#e6edf3">SIFT／ORB 內點數：分唔開</text><text x="28" y="105" font-size="11" fill="#8b949e">ORB</text><rect x="104" y="92" width="18.2" height="18" rx="3" fill="#22d3ee"/><rect x="104" y="113" width="26.0" height="18" rx="3" fill="#f85149"/><text x="126.2" y="105" font-size="10" fill="#22d3ee">7</text><text x="134.0" y="126" font-size="10" fill="#f85149">10</text><text x="28" y="151" font-size="11" fill="#8b949e">SIFT</text><rect x="104" y="138" width="67.60000000000001" height="18" rx="3" fill="#22d3ee"/><rect x="104" y="159" width="104.0" height="18" rx="3" fill="#f85149"/><text x="175.60000000000002" y="151" font-size="10" fill="#22d3ee">26</text><text x="212.0" y="172" font-size="10" fill="#f85149">40</text><text x="28" y="197" font-size="11" fill="#8b949e">SIFT 雙向</text><rect x="104" y="184" width="1" height="18" rx="3" fill="#22d3ee"/><rect x="104" y="205" width="1" height="18" rx="3" fill="#f85149"/><text x="109" y="197" font-size="10" fill="#22d3ee">0</text><text x="109" y="218" font-size="10" fill="#f85149">0</text><text x="104" y="258" font-size="10" fill="#8b949e">青＝正確配對　紅＝錯誤配對（錯配反而高分）</text><rect x="374" y="44" width="330" height="232" rx="12" fill="#0f1720" stroke="#222b36"/><text x="539" y="70" text-anchor="middle" font-size="12" font-weight="700" fill="#e6edf3">CLIP 相似度：分得開</text><text x="388" y="105" font-size="11" fill="#8b949e">同一景物</text><rect x="462" y="92" width="200.4" height="18" rx="3" fill="#3fb950"/><text x="666.4" y="105" font-size="10" fill="#3fb950">0.668</text><text x="388" y="151" font-size="11" fill="#8b949e">錯配 A</text><rect x="462" y="138" width="138.9" height="18" rx="3" fill="#f85149"/><text x="604.9" y="151" font-size="10" fill="#f85149">0.463</text><text x="388" y="197" font-size="11" fill="#8b949e">錯配 B</text><rect x="462" y="184" width="133.5" height="18" rx="3" fill="#f85149"/><text x="599.5" y="197" font-size="10" fill="#f85149">0.445</text><text x="462" y="258" font-size="10" fill="#8b949e">0–1 分；門檻 0.48，差額 &lt; 0.09 視為蒙混</text></svg><figcaption>左：像素內點數分唔開（錯配反而高分）；右：CLIP 分數分得開。</figcaption></figure>

校準方法很簡單：拿一對已知正確的圖，與一對明顯無關的圖，看分數差幾多。

- ViT-B-32：正確 0.668、無關 0.44–0.46 → 分得開，可以用。
- ViT-L-14 覆核時，改成計<strong>差額</strong>：候選圖的分數，減去「隨機一張無關圖」的分數。差額低於 0.09，就當作靠分類蒙混過關，直接刪。

結果：73 對之中刪走 9 對，餘 64 對；每對差額 0.10–0.62。

<figure><svg viewBox="0 0 720 190" width="100%" role="img" aria-label="CLIP 分數門檻與過濾流程" xmlns="http://www.w3.org/2000/svg" style="max-width:720px;background:#0b1220;border:1px solid rgba(34,211,238,.28);border-radius:12px;box-shadow:0 1px 0 rgba(34,211,238,.18),0 12px 32px rgba(0,0,0,.45)"><defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22d3ee" stop-opacity=".55"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".12"/></linearGradient></defs><text x="16" y="26" font-size="14" font-weight="700" fill="#e6edf3">分數尺：邊個範圍用得</text><rect x="40" y="80" width="640" height="22" rx="6" fill="#0f1720" stroke="#222b36"/><rect x="40" y="80" width="298.7" height="22" rx="6" fill="#f85149" opacity="0.22"/><rect x="520.0" y="80" width="160.0" height="22" rx="6" fill="#3fb950" opacity="0.22"/><line x1="317.3" y1="70" x2="317.3" y2="112" stroke="#f85149" stroke-width="1.4" stroke-dasharray="4 3"/><text x="317.3" y="64" text-anchor="middle" font-size="10" fill="#f85149">0.46 錯配上限</text><line x1="466.7" y1="70" x2="466.7" y2="112" stroke="#8b949e" stroke-width="1.4" stroke-dasharray="4 3"/><text x="466.7" y="64" text-anchor="middle" font-size="10" fill="#8b949e">0.60</text><line x1="520.0" y1="70" x2="520.0" y2="112" stroke="#3fb950" stroke-width="1.4" stroke-dasharray="4 3"/><text x="520.0" y="64" text-anchor="middle" font-size="10" fill="#3fb950">0.65 直接採用</text><text x="189.3" y="132" text-anchor="middle" font-size="11" fill="#f85149">丟棄</text><text x="408.0" y="132" text-anchor="middle" font-size="11" fill="#c3ccd8">交 VLM 判斷</text><text x="600.0" y="132" text-anchor="middle" font-size="11" fill="#3fb950">採用</text><text x="40" y="164" font-size="10" fill="#8b949e">本次：73 →（差額刪 9）64 →（VLM 刪 23）41 →（救援 +6）47 對。</text></svg><figcaption>分數尺：0.48 以下丟棄、0.48–0.65 交 VLM、0.65 以上可直接採用。</figcaption></figure>

## 加上第三層：叫本地 VLM 看兩張圖

CLIP 只給你一個分數，它不會告訴你「這兩張其實是新舊兩座不同的郵政總局」。所以再請一個本機視覺語言模型做<strong>成對判斷</strong>：左邊舊掃描、右邊網上照片，問一句「是否同一座建築物」，要求它答 JSON 兼寫理由。

實測 `gemma4:12b`（7.6 GB，4090 跑得動）：

| 項目 | 數值 |
|---|---|
| 正確配對被判「同一座」 | 28 / 64 |
| 錯誤配對被判「不同」 | 62 / 64 |
| 精確率 / 召回率 | 0.93 / 0.44 |

負樣本剔走 97%，證明它真的在看圖；但召回只有 0.44——它對「同一建築、不同角度」偏嚴，會誤殺。所以只拿它做<strong>過濾器</strong>：VLM 判「不同」<strong>而且</strong> CLIP 分數低於 0.60 才刪，其餘保留。

三個必踩的坑，全部試過：

| 現象 | 原因 | 解法 |
|---|---|---|
| 一次傳兩張圖，回應空白 | Ollama 一條訊息只吃一張圖 | 兩張<strong>拼成一張</strong>（左舊右新） |
| 回應永遠空白 | 模型的「思考」吃光 token | 明確設 `think: false` |
| 全部答 True、理由亂編 | 縮圖 300px 太細，模型把拼圖當成一個場景 | 放大到 <strong>700px</strong> 才分得開 |

## 救援：被否決的配對，再找一張

刪走 23 對之後，再用更強的 `qwen4`（36 GB，多模態）回頭救：每對從同一分類再取 CLIP 前 3 名候選（排除已用過的），逐個問「是否同一座」，第一個通過就採用。

結果：22 對之中救回 6 對，其餘 16 對的否決理由非常具體——「石碑 vs 現代建築」「柱狀郵筒 vs 壁掛郵箱」「九龍 vs 中環（天星碼頭）」。這些不是模型挑剔，而是原書那張圖在 Commons 根本沒有同款。

## 四個工程坑（都係本地解決）

| 坑 | 現象 | 做法 |
|---|---|---|
| 工具 30 秒超時 | 長任務一跑就斷 | 全部改背景 `Start-Process`，寫 log 再輪詢 |
| OneDrive 寫入慢 | 下載快取拖垮速度 | 快取搬去 `%TEMP%`，快兩三倍 |
| 縮圖尺寸白名單 | 900px 直接回 400 | 用 API 給的 640px；要原檔用 `Special:FilePath` |
| 429 限流 | 連續請求被封 | 1 秒間隔＋指數退避，失敗自動重試 |

## 成果

<figure><svg viewBox="0 0 720 150" width="100%" role="img" aria-label="配對流程與數量：73 到 47" xmlns="http://www.w3.org/2000/svg" style="max-width:720px;background:#0b1220;border:1px solid rgba(34,211,238,.28);border-radius:12px;box-shadow:0 1px 0 rgba(34,211,238,.18),0 12px 32px rgba(0,0,0,.45)"><defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22d3ee" stop-opacity=".55"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".12"/></linearGradient></defs><text x="16" y="24" font-size="14" font-weight="700" fill="#e6edf3">實際跑一次的數量變化</text><rect x="18" y="44" width="150" height="66" rx="12" fill="#0f1720" stroke="#22d3ee" stroke-width="1.3" stroke-opacity=".7"/><text x="93.0" y="72" text-anchor="middle" font-size="11" fill="#8b949e">分類＋CLIP</text><text x="93.0" y="100" text-anchor="middle" font-size="19" font-weight="700" fill="#22d3ee">73 對</text><path d="M172 77 h14" stroke="#8b949e" stroke-width="1.5"/><path d="M186 77 l-6 -4 v8 z" fill="#8b949e"/><rect x="192" y="44" width="150" height="66" rx="12" fill="#0f1720" stroke="#a78bfa" stroke-width="1.3" stroke-opacity=".7"/><text x="267.0" y="72" text-anchor="middle" font-size="11" fill="#8b949e">ViT-L-14 覆核</text><text x="267.0" y="100" text-anchor="middle" font-size="19" font-weight="700" fill="#a78bfa">64</text><path d="M346 77 h14" stroke="#8b949e" stroke-width="1.5"/><path d="M360 77 l-6 -4 v8 z" fill="#8b949e"/><rect x="366" y="44" width="150" height="66" rx="12" fill="#0f1720" stroke="#f472b6" stroke-width="1.3" stroke-opacity=".7"/><text x="441.0" y="72" text-anchor="middle" font-size="11" fill="#8b949e">VLM 過濾</text><text x="441.0" y="100" text-anchor="middle" font-size="19" font-weight="700" fill="#f472b6">41</text><path d="M520 77 h14" stroke="#8b949e" stroke-width="1.5"/><path d="M534 77 l-6 -4 v8 z" fill="#8b949e"/><rect x="540" y="44" width="150" height="66" rx="12" fill="#0f1720" stroke="#3fb950" stroke-width="1.3" stroke-opacity=".7"/><text x="615.0" y="72" text-anchor="middle" font-size="11" fill="#8b949e">救援 qwen4</text><text x="615.0" y="100" text-anchor="middle" font-size="19" font-weight="700" fill="#3fb950">47</text></svg><figcaption>實跑一次：73 →（差額刪 9）64 →（VLM 刪 23）41 →（救援 +6）47。</figcaption></figure>

47 組對照全部下載、以 base64 內嵌（完全離線可讀），黑白照片加橙色外框，一眼分得出邊張係外加。單檔 HTML 24.7 MB，159 張原書圖加 47 張對照，206 個圖檔零遺漏。

剩下 70 張配唔到，全部係窗櫺、石牆、螺旋梯、銘文這類局部特寫——Commons 只有整棟建築的照片。勉強配，只會製造錯誤。

## 同一招用喺文字：接駁規則

圖片之外，另一個「跨頁」問題同樣可以用規則處理：句子被頁碼、照片、牌匾切開。

做法是反覆掃描：上一段沒有句末標點，就跳過中間的圖片與圖說，接去下一段真正的正文；遇到標題或註腳就停手。同時清走黏在段落內的書眉頁碼（例如 `殖民地美學067`）。

未接好的段落由 40 多處降到 7 處，其餘屬版權頁欄位與註腳，本身不是句子。

## 限制

- 分數高，只代表「語意接近」，同一建築不同角落仍然高分。
- 分類缺失的題材（例如只有幾張可用照片的紀念銅像），這套方法幫不上。
- VLM 的召回率只有 0.44，它會誤殺正確配對，所以只可以做「過濾」，不可以做「採納」。
- 人眼仍然是最後一關：機器負責縮窄範圍，人負責收貨。

## 結語

「AI 睇唔到圖」是一個資源限制，不是能力上限。把問題拆成身份、相似、成對判斷、接受四層，每層用最適合的工具——人工分類、CLIP、本機 VLM、人眼——就算一張圖都看不到，仍然可以交付一份可覆核的成果。

延伸：這套四層架構同樣適用於「找同一件文物」「配對同一場景的新舊照片」，以及任何需要大規模圖片比對、但無法逐張人工審核的場合。
