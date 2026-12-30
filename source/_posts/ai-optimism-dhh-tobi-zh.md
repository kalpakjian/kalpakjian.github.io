---
title: 當工程師不再是守門人：DHH 與 Lütke 談 AI 時代的創造權
date: 2026-12-31 20:00:00
categories:
  - AI 研究札記
tags:
  - 人工智慧
  - DHH
  - Tobi Lütke
  - Web 2.0
  - 守門人
  - 導讀
index_img: /img/covers/ai-optimism-dhh-tobi-zh.png
banner_img: /img/covers/ai-optimism-dhh-tobi-zh.png
---

> 一句話：<strong>Ruby on Rails 的創造者 DHH 說，有了 AI，工程師已經不是軟體的守門人；真正懂某個問題的人，不必再先經過工程師這一關。</strong><br />
> 這番話出自 David Senra 的訪談節目，2026 年 12 月 13 日上架。節目官網的標題是〈The Future of Software & The Power Of One Person〉，YouTube 上的標題是〈The Case for AI Optimism〉——同一集，全長約 1 小時 29 分。<br />
> 同場受訪的是 Shopify 創辦人暨執行長 Tobi Lütke。兩人是從早期 Rails 時代就認識的朋友，這一集錄在賽車場，他們當時正在比賽。<br />
> 本文依節目逐字稿與四家獨立整理改寫，沒有整段照搬；引語都回去核過時間碼，核不到的那一句我在第 8 節標了出來。<br />

## 一句話總結

剛過去的那個典範由工程師主宰：想把點子變成軟體，就得有人替你寫程式，而會寫的人只有工程師。<strong>現在稀缺的東西換了</strong>——懂某個領域的人可以自己做出原型，不必先過工程師這一關。

DHH 用了一個很直白的詞形容這件事：詩意的正義。但兩人都不是在說工程師沒用了，而是說工程師的壟斷結束了。

## 1. 守門人是怎麼形成的

DHH 的說法很直接。逐字稿 45:20，他說：

> 工程師主宰了我們剛走過的那個典範，因為他們是通往一切的守門人。他們替所有人中介了通往「創造之神諭」的入口。而現在，他們突然被繞過了。

他補了一句：被繞過的工程師<strong>並沒有失去能力</strong>——「他們也能創造新東西」——只是「一個對某個問題有領域知識的人，已經不再需要他們」。

Lütke 從另一個方向講同一件事。逐字稿 42:54，他說 Web 2.0 比較令人難過的一部分，是「場上的玩家真的只有工程師」，而他刻意補上「我是工程師，這樣說不是抱怨」——「你多少會替那個『有想法的人』難過」。

他用的詞是 pocket veto，暗中否決權：工程師不必公開反對，只要不排進時程、不去動手，點子就會自己消失。出點子的人就算判斷正確也沒有用，因為他做不出東西。

<!-- FIG1 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 470" role="img" aria-label="圖 1：誰能做出軟體：兩個典範的路徑對照 (fig1)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">被繞過的是「一個位置」，不是「一個人」</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">差別不在有沒有工程師，而在程式是「必經關卡」還是「其中一個選項」</text>
<rect x="48" y="108" width="430" height="250" rx="12" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="68" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">上一個典範：只有一條路</text>
<rect x="64" y="168" width="116" height="62" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="122.0" y="197.0" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">懂問題的人</text>
<text x="122.0" y="219.0" font-size="10.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">＋ 20 年領域經驗</text>
<rect x="206" y="160" width="108" height="78" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="260.0" y="197.0" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">工程師</text>
<text x="260.0" y="219.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">守門人</text>
<rect x="340" y="168" width="110" height="62" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="395.0" y="204.04" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">軟體</text>
<path d="M 182 199 L 204 199" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 316 199 L 338 199" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="64" y="288" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">想法要落地，先過這一關</text>
<text x="64" y="316" font-size="12.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">過不過，由工程師決定</text>
<rect x="502" y="108" width="430" height="250" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="522" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這個典範：不必繞路</text>
<rect x="518" y="168" width="190" height="62" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="613.0" y="197.0" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">懂問題的人</text>
<text x="613.0" y="219.0" font-size="10.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">＋ 家族傳下來的洞見</text>
<rect x="736" y="168" width="180" height="62" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="826.0" y="197.0" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">自己做出原型</text>
<text x="826.0" y="219.0" font-size="10.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">不必妥協</text>
<path d="M 712 199 L 734 199" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="518" y="252" width="398" height="46" rx="10" fill="#161b22" stroke="#7d8590" stroke-width="1.4" stroke-dasharray="6 6"/>
<text x="717" y="280" font-size="12.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">工程師：可以找，但不再是必經</text>
<text x="518" y="330" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">不必先說服任何人，也不必排進別人的時程</text>
<text x="48" y="402" font-size="15" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">被繞過的是位置，不是人</text>
<text x="48" y="432" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DHH：以前稀缺的是實作能力，現在稀缺的是點子、領域知識與判斷力。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：左邊是 Web 2.0 的典範——懂問題的人要把想法落地，得先過工程師這一關，過不過由工程師決定；右邊是現在的典範——同一個人可以自己做出原型，工程師變成其中一個選項，而不是必經關卡。</figcaption>
</figure>
<!-- /FIG1 -->

## 2. 「下禮拜再看看」：守門人的自白

DHH 沒有把自己排除在外。逐字稿 45:52，他先講了一句不留情面的話——守門人裡有<strong>一大部分</strong>值得體會一下「你不再是這裡的守門人了」，「你不再能當那個刺蝟一樣的人，決定世上有什麼軟體存在」。

然後他馬上補上自白：

> 我這樣說，是因為我自己有時也有這種本能。我的商業夥伴 Jason 拿著想在 Basecamp 或 HEY 做的事來找我，我會說「好啊，我們下禮拜再看看」。意思是我就是個守門人：我不喜歡這個點子，我不打算做。那你能怎麼辦？點子就不會發生。

同一個時間點，他還說了一句更值得記住的話：這樣做「不像把最大的能動性給所有人」，而且「我確實覺得那有點不公平」。

這個例子說明，守門不一定是惡意，也可以只是個人偏好。<strong>連共同經營者都擋不過工程師的一句客套話</strong>，何況外面那些沒有技術背景的人。

<!-- FIG2 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 420" role="img" aria-label="圖 2：「下禮拜再看看」：pocket veto 怎麼運作 (fig2)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="418.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">pocket veto：不必說不，只要不排進時程</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DHH 自己承認，他對合夥人 Jason Fried 的點子就用過這一招</text>
<rect x="48" y="120" width="200" height="86" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="148.0" y="161.0" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 點子進來</text>
<text x="148.0" y="183.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Jason 想在 Basecamp 做的東西</text>
<rect x="280" y="120" width="200" height="86" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="380.0" y="161.0" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② 標準回覆</text>
<text x="380.0" y="183.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">「我們下禮拜再看看」</text>
<rect x="512" y="120" width="200" height="86" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="612.0" y="161.0" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">③ 沒有反對</text>
<text x="612.0" y="183.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">但也沒有人排程</text>
<rect x="744" y="120" width="200" height="86" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="844.0" y="161.0" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">④ 點子消失</text>
<text x="844.0" y="183.0" font-size="11" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒有下一步</text>
<path d="M 250 163 L 276 163" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 482 163 L 508 163" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 714 163 L 740 163" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<text x="48" y="258" font-size="13.5" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DHH 說這句客套話的意思是：我不喜歡這個點子，我也不打算動手。</text>
<text x="48" y="292" font-size="13.5" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">沒有惡意、沒有公開說不，只是沒有人排進時程 —— 這正是 veto 的形狀。</text>
<text x="48" y="342" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">pocket veto（暗中否決權）：Lütke 用來形容工程師的位置 —— 不必公開反對，只要不排進時程、不去動手。</text>
<text x="48" y="370" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Lütke：Web 2.0 年代，出點子的人就算判斷正確也沒有用，因為做不出東西。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：點子不是被否決的，是被「拖掉」的。DHH 說他對共同經營者 Jason Fried 的點子常回一句「我們下禮拜再看看」，意思是「我不喜歡，也不打算做」；沒有反對記錄，點子就沒有下一步。</figcaption>
</figure>
<!-- /FIG2 -->

## 3. Lütke 的反例：不懂零售的工程師

Lütke 用自己的經歷談這件事。逐字稿 43:55：

> 我為什麼能把 Snowdevil 做起來？因為我是工程師，而我對零售一無所知。我認識的一些人出身零售家族，是第四代的小生意人——家裡關於怎麼經營百貨公司、怎麼讓一間服飾店撐過幾百年，有那麼多的傳承。這些我一樣也帶不進來。但我成功了，而他們連在網路上賣東西都做不到。

那個年代的位置是中間人。工程師進入一個領域，學會做軟體，再回頭服務那些從業者——「我是工程師，進了這個領域，學會怎麼做軟體，然後回頭服務你們」。

再往後一點（44:36），他把轉折講完：Web 2.0 的任務就是讓大家都有好軟體，而這個任務達成了；接下來是「零售家族不必再妥協，可以把家族真正特有的洞見和願景帶進來」。領域知識的持有者可以自己動手，不必為了遷就技術而打折。

## 4. 詩意的正義，與一句不留情面的話

DHH 把這個轉變標成「詩意的正義」：工程師曾經居中擋住別人，現在輪到他們被繞過。他沒有把話說得溫和。

但他也承認這對過去的人並不完全公平——有些曾當守門人的工程師，可能得辛苦一陣子才能重新找到位置。他的結論仍然樂觀：往後能自己做出東西的人會多很多。

## 5. 稀缺的東西換了

守門人地位消失的背後，是稀缺資源的轉移。以前稀缺的是實作能力，現在稀缺的是點子、領域知識和判斷力。

<!-- FIG3 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 430" role="img" aria-label="圖 3：稀缺的東西換了，位置也跟著換 (fig3)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="428.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">稀缺的東西換了，位置也跟著換</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一個問題，兩個典範問的是不同資源：不是「誰會寫」，而是「誰知道該寫什麼」</text>
<rect x="170" y="112" width="380" height="44" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="360.0" y="138.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">上一個典範（Web 2.0）</text>
<rect x="566" y="112" width="380" height="44" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="756.0" y="138.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這個典範（AI）</text>
<text x="48" y="200.68" font-size="13" fill="#8b949e" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">稀缺的是</text>
<rect x="170" y="164" width="380" height="64" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="360.0" y="200.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">會實作的人</text>
<rect x="566" y="164" width="380" height="64" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="756.0" y="200.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">點子、領域知識、判斷力</text>
<text x="48" y="272.68" font-size="13" fill="#8b949e" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">權力在</text>
<rect x="170" y="236" width="380" height="64" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="360.0" y="272.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">工程師 —— 近乎壟斷</text>
<rect x="566" y="236" width="380" height="64" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="756.0" y="272.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">懂問題的人 —— 不必請示</text>
<text x="48" y="344.68" font-size="13" fill="#8b949e" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">卡在</text>
<rect x="170" y="308" width="380" height="64" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="360.0" y="344.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">要過工程師這一關</text>
<rect x="566" y="308" width="380" height="64" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="756.0" y="344.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">自己做出原型就能驗證</text>
<text x="48" y="406" font-size="14" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DHH：這不是說工程師沒用了，而是工程師的壟斷結束了。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：稀缺的東西從「會實作」換成「知道該做什麼」，權力就跟著換手。三列分別是稀缺的資源、權力在誰手上、以及事情卡在哪裡。</figcaption>
</figure>
<!-- /FIG3 -->

Lütke 補了一個重要的提醒。他認為「選擇方向、引導過程」仍然是核心：AI 可以做出東西，但方向是你給的。這一點對要轉型的工程師同樣成立——你的價值不在你會不會某個工具。

## 6. 更大的背景：Web 2.0 已經結束

兩人都主張 Web 2.0 已經走到終點，而且它成了 AI 的開機程式：那二十年累積下來的資本、工具與工程人才，就是 AI 現在跑在上面的一層。這一集節目的第一章標題就是「Web 2.0 was the bootloader for AI」。

DHH 順手糾正了一段浪漫的歷史：Web 2.0 不是順順地接上來的。從 2001 年起，至少三年的廢墟，2003–04 才開始甦醒；他知道有程式設計師得改行去做別的事。他的對照是：現在還沒看到那種場面。

<!-- FIG4 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 410" role="img" aria-label="圖 4：Web 2.0 是 AI 的開機程式 (fig4)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="408.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Web 2.0 是 AI 的開機程式</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">兩人都把 AI 看成 Web 2.0 累積二十年的結果，而不是天外飛來的一代</text>
<rect x="330" y="104" width="556" height="40" rx="10" fill="#1c2230" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="608" y="129" font-size="13" fill="#2dd4bf" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這整段累積：資本、工具、工程人才</text>
<path d="M 90 220 L 906 220" fill="none" stroke="#30363d" stroke-width="2"/>
<circle cx="190" cy="220" r="9" fill="#2dd4bf"/>
<text x="190" y="196" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2001　dot-com 崩盤</text>
<text x="190" y="254" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">至少三年的廢墟</text>
<circle cx="400" cy="220" r="9" fill="#2dd4bf"/>
<text x="400" y="196" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2003–04　開始甦醒</text>
<text x="400" y="254" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">工具與人才重新聚集</text>
<circle cx="620" cy="220" r="9" fill="#2dd4bf"/>
<text x="620" y="196" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2000s–2010s　Web 2.0</text>
<text x="620" y="254" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">資本、算力、工程人才</text>
<circle cx="846" cy="220" r="9" fill="#2dd4bf"/>
<text x="846" y="196" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2020s　AI 上場</text>
<text x="846" y="254" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DHH：這次連廢墟都沒有</text>
<text x="48" y="322" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">DHH 糾正了一段浪漫的歷史：Web 2.0 不是「順順地接上來的」，是從 dot-com 的廢墟裡長出來的。</text>
<text x="48" y="352" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">他的對照很直接：2001 年他知道有程式設計師得改行去做別的事；現在還沒有。</text>
<text x="48" y="386" font-size="13.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以「Web 2.0 結束了」在他們口中不是壞消息，是交接。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：DHH 說 Web 2.0 不是平滑接上來的，是從 2001 年起至少三年的廢墟裡長出來的；而那一整段累積下來的資本、工具與工程人才，就是 AI 的開機程式。</figcaption>
</figure>
<!-- /FIG4 -->

同一段談話裡還有幾件事值得記下來：

- <strong>大部分軟體還是很糟</strong>：兩人都把原因指向幾十年疊起來的舊系統，以及願意為每一毫秒斤斤計較的工程師太少。他們拿機場自助報到、旅遊訂票網站，去比哥本哈根超市的自助結帳和 Shopify 的結帳流程。
- <strong>中國、日本的軟體落後於當地出色的硬體</strong>：DHH 的解釋是美國吸引了世界上大部分最好的開發者；他認為 AI 會把這種能力擴散出去，並拉高全球 GDP。這是推論，不是數據。
- <strong>純軟體生意可能在 18 個月內被抹掉</strong>：DHH 說 37signals 可能破產，但他覺得重來很刺激；Lütke 則說，如果 Shopify 認為他不再是加分項，他會「很樂意」。
- <strong>開放原始碼與開放權重</strong>：兩人都說預設結果是少數兩家公司主宰一切，因為他們已經看過兩次——Google 與 Meta 鎖住網路、Google 與 Apple 鎖住行動。DHH 的原話是「預設情況是那兩家公司會主宰一切」。
- <strong>對預測的謙卑</strong>：DHH 提到 Web 2.0 的軟體估值 2021 年高峰約 30 倍，現在約 2.5 倍；他收尾的那句是「你比一萬年的歷史還聰明嗎？不，你沒有」。

## 7. 你的本事是哪一種

Lütke 認為很多人把自己的本事認錯了。他的原話是：「很多人以為自己的本事，是在某個窄工具上累積的知識。」他認為真正的本事，是把一種有價值的工具練到精通的能力——這種能力既然成功過一次，就能再來一次。

<!-- FIG5 -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 400" role="img" aria-label="圖 5：兩種本事：窄工具上的知識，還是把工具練到精通的能力 (fig5)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="398.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Tobi Lütke：你的本事，不是某個窄工具上的知識</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">他說的第二種能力是「把一種有價值的工具練到精通」—— 練成過一次，就能再來一次</text>
<rect x="48" y="108" width="430" height="200" rx="12" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="68" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">容易被誤認的本事</text>
<rect x="68" y="160" width="390" height="56" rx="10" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="263.0" y="192.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">「我懂某個框架、某個工具」</text>
<text x="68" y="246" font-size="12.5" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">工具一換，就得從頭累積</text>
<text x="68" y="274" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這種知識綁在一個位置上</text>
<rect x="502" y="108" width="430" height="200" rx="12" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="522" y="144" font-size="17" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">真正的本事</text>
<rect x="522" y="160" width="390" height="56" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="717.0" y="192.86" font-size="13.5" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">「把有價值的工具練到精通」</text>
<text x="522" y="246" font-size="12.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">選方向、引導過程、定標準</text>
<text x="522" y="274" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">換了工具，這個能力還在</text>
<text x="48" y="348" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Lütke 的原話：很多人以為自己的本事，是在某個窄工具上累積的知識。</text>
<text x="48" y="382" font-size="13.5" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這個說法同時適用於要轉型的工程師 —— 你不是只有一種工具可以練。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 5：Lütke 認為很多人把自己的本事認錯了：以為是某個窄工具上累積的知識，其實是「把一種有價值的工具練到精通」的能力，練成過一次就能再來一次。</figcaption>
</figure>
<!-- /FIG5 -->

## 8. 原文沒說、但我覺得更該記住的五件事

這一段是導讀的價值所在：我把節目與整理稿並排讀過一次，找到幾處容易被講歪的地方。

1. <strong>「18 個月歸零」講的是生意，不是軟體</strong>。整理稿寫的是 DHH 說「純軟體生意」可能在 18 個月內被抹掉，並接著說 37signals 可能破產。那是他的猜測，而且他馬上補了一句：他覺得重來很刺激。
2. <strong>「uniquely mine」這句我核不到</strong>。逐字稿前段與四家獨立整理都沒有出現這句，所以我把它換成上面那句可核實的原話（第 7 節）。
3. <strong>「美國吸引了世界上大部分最好的開發者」是觀察，不是數據</strong>。節目裡沒有數字支撐，也沒有講「多少」。要引用它，最好講清楚這是 DHH 的推論。
4. <strong>節目裡有一個小錯</strong>：DHH 說國會「通過」了 2042 年前禁止中國車的禁令。實際情況是眾議院通過、參議院還沒動作（PJFP 的整理有更正）。
5. <strong>兩人的樂觀有前提</strong>：他們已經有資本。DHH 一年半前還在想「也許種馬鈴薯也不錯」，現在一天工作 16 到 20 小時——這是剛愛上 AI 的人的熱度，不是長期觀察。這兩件事不衝突，但值得放在一起讀。

## 9. 我的實務結論

- <strong>不要把「會寫程式」當成位置，把它當能力。</strong>位置會消失，能力不會。
- <strong>如果你是懂問題的人</strong>：先做一個能跑的原型，再提案。一個已經存在的東西，比一份簡報難拒絕得多。
- <strong>如果你是工程師</strong>：把「練成過一次」的東西講清楚——選方向、定標準、驗收。這三件事不會隨工具換掉。
- <strong>不要拿「18 個月歸零」去做決定。</strong>它是猜測，而且出自一個說「重來很刺激」的人。

## 10. 原文與延伸

| 項目 | 網址 | 我拿它核了什麼 |
|---|---|---|
| 節目官網（逐字稿、章節） | [david-heinemeier-hansson-tobi-lutke](https://www.davidsenra.com/episode/david-heinemeier-hansson-tobi-lutke) | 上架日期 2026-12-13、章節、兩家公司人數（37signals 約 60、Shopify 約 7,000） |
| 逐字稿 | [usetranscribe.io](https://www.usetranscribe.io/yt/AabK-NTWK5s/future-of-software) | 全長 1 小時 29 分；42:54 / 43:55 / 45:20 / 45:52 的引語原文 |
| Dealroom 整理 | [dealroom.co](https://dealroom.co/news/talk-AabK-NTWK5s-dhh-and-tobi-l-tke-web-2-0-is-finished-and-why-they-are-ai-optimists/) | 「18 個月」「300 人」「Snowdevil」等段落 |
| PJFP 整理 | [pjfp.com](https://pjfp.com/dhh-tobi-lutke-case-for-ai-optimism-open-weights/) | 名言清單、中國車禁令的更正 |
| jamesm.blog 整理 | [jamesm.blog](https://www.jamesm.blog/ai/dhh-tobi-lutke-future-of-software/) | 2026-12-16 發佈，章節與時間對照 |

> <strong>查證說明</strong>：引語以 2026-12-31 直接讀取的節目逐字稿與節目官網為準，時間碼取自逐字稿；四家獨立整理用於交叉比對，落差列在第 8 節。<br />
> 節目官網把 37signals 寫成約 60 人、Shopify 約 7,000 人——這些數字會變，引用時請註明日期。<br />
> <strong>封面與圖表</strong>：封面由本機 ComfyUI 的 Qwen-Image 2.1 生成（刻意不含文字）；五張圖表是手繪內嵌 SVG——含中文標籤的圖表交給 AI 生圖會爛成方塊。
