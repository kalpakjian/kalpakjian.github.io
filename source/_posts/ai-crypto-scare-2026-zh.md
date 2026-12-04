---
title: AI 破解密碼了？2026 年 12 月那場虛驚，從頭到尾講一次
date: 2026-12-04 20:00:00
categories:
  - AI 研究札記
tags:
  - 後量子密碼
  - ML-KEM
  - NSA
  - 導讀
index_img: /img/covers/ai-crypto-scare-2026-zh.png
banner_img: /img/covers/ai-crypto-scare-2026-zh.png
---

![一支由發光格點組成的巨大掛鎖，下方站著一個小小的人影](/img/covers/ai-crypto-scare-2026-zh.png)

一句話：<strong>沒有人破解 RSA</strong>。真正發生的事是——AI 幫數學家找到一個「理論上更快」的方法，而它需要的電腦，今天還不存在。

> <strong>30 秒結論</strong>：<br />
> 一、12 月 1 日 Anthropic 發表四篇論文，主題是「格密碼」，也就是新標準 ML-KEM、ML-DSA 背後的數學，<strong>跟 RSA 沒有關係</strong>。<br />
> 二、論文裡的方法要用「量子電腦」，而且要等格子大到沒人在用的尺寸才比舊方法快。Anthropic 自己說：對今天的系統沒有實際影響。<br />
> 三、12 月 2 日一共出現三份文件：政府三機構說「不構成立即且廣泛的威脅」；NSA 另外一份對國安系統說「重大威脅、立即加速」；八家科技公司連署說「盡快搬」。三份語氣不同，不能當成一份讀。<br />
> 四、要搬去的地方叫後量子密碼，期限是四個不同的時鐘：民間 2030 淘汰、2035 禁用；聯邦高價值系統金鑰 2030、簽章 2031；國安系統 2033；聯邦承包商 2030。<br />

## 1. 先搞清楚：密碼不是「一把鎖」

你在網路銀行轉帳、在通訊軟體傳訊息，背後有兩種完全不同的鎖。

第一種叫<strong>金鑰交換</strong>，負責「讓兩個人講悄悄話」。常見的比喻是掛鎖：網站把一把打開的掛鎖寄給你，你把訊息放進箱子、用那把鎖鎖上、寄回去；中途誰都可以看到箱子，但只有網站有鑰匙。鎖在寄送途中被看到沒關係，因為它是開著的——真正保密的是「只有網站打得開」。

第二種叫<strong>數位簽章</strong>，負責「證明這是本人寫的」。它像印章，蓋上去就不能改。

為什麼大家一直說「金鑰交換最急」？因為第一種鎖有一個討厭的特性：攻擊者可以<strong>今天先把加密封包全部抄下來</strong>，什麼都不做，等以後電腦變強再回頭解。這就叫「先錄後解」。它不需要今天打贏你，只需要今天開始存檔。

第二種鎖沒有這個問題——你今天蓋的章，明年被別人偽造也不能改變當時那筆交易。所以簽章可以慢一點，金鑰交換不能。

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 430" role="img" aria-label="通訊加密與先錄後解" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="428.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">現在的通訊靠什麼保密</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">網站把「打開的掛鎖」交給你，你把箱子鎖上寄回去；只有它有鑰匙</text>
<rect x="48" y="112" width="246" height="86" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="171.0" y="153.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① 你的裝置</text>
<text x="171.0" y="175.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">用網站的公開鎖鎖上</text>
<path d="M 302 155 L 344 155" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="352" y="112" width="214" height="86" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="459.0" y="153.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② 網際網路</text>
<text x="459.0" y="175.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">中間人只看到鎖住的箱子</text>
<path d="M 574 155 L 616 155" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="624" y="112" width="228" height="86" rx="10" fill="#161b22" stroke="#3fb95066" stroke-width="1.5"/>
<text x="738.0" y="153.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">③ 網站</text>
<text x="738.0" y="175.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">只有它有鑰匙能打開</text>
<text x="48" y="246" font-size="15" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">但中間人可以先把箱子整箱抄下來，以後再開</text>
<rect x="48" y="272" width="246" height="86" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="171.0" y="313.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">今天先抄一份</text>
<text x="171.0" y="335.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">加密封包照樣能存</text>
<path d="M 302 315 L 344 315" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="352" y="272" width="214" height="86" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="459.0" y="313.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">等 5～15 年</text>
<text x="459.0" y="335.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">硬體變強、演算法變好</text>
<path d="M 574 315 L 616 315" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="624" y="272" width="228" height="86" rx="10" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="738.0" y="313.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">回頭解開</text>
<text x="738.0" y="335.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這叫「先錄後解」</text>
<circle cx="55" cy="396" r="7" fill="#2dd4bf"/>
<text x="70" y="400" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">今天保護你的</text>
<circle cx="305" cy="396" r="7" fill="#fbbf24"/>
<text x="320" y="400" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">攻擊者可以做的</text>
<circle cx="555" cy="396" r="7" fill="#f472b6"/>
<text x="570" y="400" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">所以金鑰交換最急</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：加密通訊是「借掛鎖」——網站給你打開的鎖，你鎖上寄回。風險在下排：中間人今天抄走加密封包，等硬體夠強再解，這就叫<strong>先錄後解</strong>。</figcaption>
</figure>
<!-- /FIGURE -->

## 2. 那 72 小時：從一句謠言到三份文件

2026 年 11 月 30 日，X 上有人發文說「有前沿 AI 實驗室破解了 2048 位元的 RSA」。馬斯克在下面回了一句：「我聽好幾個人說過。」

就這一句。沒有論文、沒有實驗、沒有細節。但股市先動了：12 月 1 日收盤，Palo Alto Networks 漲 10.1%、Cloudflare 漲 11.8%，被謠言指向的 Anthropic 漲 15.86%。

12 月 1 日深夜，Anthropic 真的發了東西——四篇論文。但不是 RSA。是「格密碼」，也就是 2024 年美國國家標準與技術研究院（NIST）定為新標準的 ML-KEM（負責金鑰交換）與 ML-DSA（負責簽章）背後的數學。

12 月 2 日，三份文件在同一天出現，語氣完全不同：

| 文件 | 對誰說 | 重點與語氣 |
|---|---|---|
| ONCD＋NSA＋CISA 聯合聲明 | 所有人 | 前沿模型已能解出過去未解的數學問題，美國 AI 公司揭露了影響部分現行密碼學的發現；但<strong>不構成立即且廣泛的威脅</strong>（安撫） |
| NSA 另一份聲明 | 國安系統的擁有者與廠商 | 這是「重大威脅」，請<strong>立即</strong>加速遷移到後量子密碼（警告） |
| 八家公司連署 | 所有組織 | 支持政府指引，請「<strong>盡快</strong>加速遷移」（催促） |

那八家是 Amazon、Anthropic、Apple、Cloudflare、Google、Microsoft、OpenAI、Oracle。Cloudflare 執行長 Matthew Prince 在 X 上補了一句：「不要忽略這件事，不要低估它。是的，我們被簡報過。是的，這是大事。不，我們現在還不能講細節。」

同一段時間，Cloudflare 也把自家系統「全面後量子化」的內部期限從 2029 提前到 2027，理由就是這波研究。《金融時報》的報導則給了最簡潔的結論：這些發現<strong>並沒有危及 RSA-2048</strong>，但顯示 AI 可能比預期更快攻擊其他已經部署的方案。

同一天、同一個政府，一邊說「不構成威脅」、一邊說「重大威脅」，看起來很矛盾。但 Cloudflare 執行長說得很清楚：<strong>那是兩件不同的事</strong>。安撫的是「已經公開的那四篇論文」；警告的是「還沒公開的其他發現」。後者沒有任何公開內容，只有一句「有東西」。

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" role="img" aria-label="2026 年 12 月密碼事件時間軸" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="898.5" height="418.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">那 72 小時到底發生了什麼</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">從一句謠言，到三份語氣完全不同的官方與業界文件</text>
<path d="M 70 232 L 840 232" fill="none" stroke="#30363d" stroke-width="3"/>
<circle cx="140" cy="232" r="8" fill="#2dd4bf"/>
<circle cx="360" cy="232" r="8" fill="#2dd4bf"/>
<circle cx="580" cy="232" r="8" fill="#2dd4bf"/>
<circle cx="790" cy="232" r="8" fill="#2dd4bf"/>
<rect x="30" y="110" width="200" height="84" rx="10" fill="#161b22" stroke="#7d859066" stroke-width="1.5"/>
<text x="130.0" y="150.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">11/30 謠言</text>
<text x="130.0" y="172.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">馬斯克：我聽幾個人說過</text>
<path d="M 140 194 L 140 224" fill="none" stroke="#7d8590" stroke-width="2"/>
<rect x="250" y="110" width="200" height="84" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="350.0" y="150.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">12/1 深夜</text>
<text x="350.0" y="172.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">四篇論文，講的是格密碼</text>
<path d="M 360 194 L 360 224" fill="none" stroke="#7d8590" stroke-width="2"/>
<rect x="470" y="110" width="200" height="84" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="570.0" y="150.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">12/2 三份文件</text>
<text x="570.0" y="172.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">安撫、警告、催進度</text>
<path d="M 580 194 L 580 224" fill="none" stroke="#7d8590" stroke-width="2"/>
<rect x="690" y="110" width="200" height="84" rx="10" fill="#161b22" stroke="#f472b666" stroke-width="1.5"/>
<text x="790.0" y="150.0" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">12/3 全面報導</text>
<text x="790.0" y="172.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">資安股大漲，誤會開始</text>
<path d="M 790 194 L 790 224" fill="none" stroke="#7d8590" stroke-width="2"/>
<text x="48" y="286" font-size="14.5" fill="#8b949e" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一天的三份文件，語氣不一樣：</text>
<text x="48" y="318" font-size="14" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">① ONCD＋NSA＋CISA：不構成立即且廣泛的威脅</text>
<text x="48" y="350" font-size="14" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">② NSA 另發一份：對國安系統是「重大威脅」，立即加速</text>
<text x="48" y="382" font-size="14" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">③ 八家公司連署：支持指引，請「盡快」加速遷移</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：同一天出現三份文件，但對象與語氣不同——把三份當成一份，就會讀成「政府自相矛盾」。</figcaption>
</figure>
<!-- /FIGURE -->


## 3. 論文到底在講什麼（用「格子」理解）

想像一張方格紙，上面密密麻麻的點。給你其中兩個點，問你：「整張紙上，哪兩個點的距離最短？」

點少的時候很簡單。但格密碼裡的格子不是二維，是<strong>好幾百維</strong>；點也不是幾百個，而是一個規律到可以無限延伸的點陣。維度一高，「找最短的那條」就變成連超級電腦也算不完的難題。ML-KEM 的安全性就建在這上面：攻擊者只要算不出那條短向量，就拿不到金鑰。

問題是，純粹的格子太笨重——金鑰會大到沒人想用。所以 NIST 選的是「有結構」的格（module lattice）：在格子裡加一點代數規則，讓它算得快、金鑰又小。有結構就有破口，而這個結構剛好有兩個旋鈕：

- <strong>ring degree</strong>（環的次數）：格子有多複雜。標準把它固定在 256。
- <strong>module rank</strong>（模組秩）：把幾個這樣的格子疊起來。標準要提高安全等級時，只加這個。

過去大家相信這兩個旋鈕差不多好用：轉哪一個，難度都上升得差不多。Anthropic 這四篇的頭一篇說：不對，如果一直加大 ring degree，一個新的<strong>量子</strong>演算法破解起來，成本會長得比原本以為的慢很多。

聽起來很可怕，但有兩個剎車。

第一，這個「快」只在 ring degree 遠大於 256 時才出現；而標準規定 ring degree 就是 256，要提高安全只加 rank。固定 256 的情況下，成本還是指數成長——跟以前一樣貴。

第二，那個成本貴到什麼程度？研究圈用的字是「galactic」（銀河級）。IBM 的研究員 Vadim Lyubashevsky 算給你看：就算給你 <strong>2 的 1000 次方</strong>次量子運算，也遠遠不夠攻破最低安全等級的 ML-KEM。而 2 的 1000 次方大約是 10 的 301 次方，比可觀測宇宙的原子數（10 的 80 次方）還多 10 的 221 次方倍。

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" role="img" aria-label="格密碼與破解成本" style="width:100%;height:auto;display:block">
<defs><marker id="mfbbf24" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#fbbf24"/></marker></defs>
<rect x="0.75" y="0.75" width="898.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">論文在說什麼：一個更快的「找答案」方法</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">「格」是好幾百維的點陣；難題是找出裡面最短的一條向量</text>
<rect x="48" y="108" width="372" height="300" rx="10" fill="#161b22" stroke="#30363d" stroke-width="1.5"/>
<text x="70" y="148" font-size="17" fill="#2dd4bf" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">格（lattice）</text>
<text x="70" y="174" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這裡用二維示意，真實是好幾百維</text>
<circle cx="118" cy="214" r="3.2" fill="#7d8590"/>
<circle cx="118" cy="254" r="3.2" fill="#7d8590"/>
<circle cx="118" cy="294" r="3.2" fill="#7d8590"/>
<circle cx="118" cy="334" r="3.2" fill="#7d8590"/>
<circle cx="118" cy="374" r="3.2" fill="#7d8590"/>
<circle cx="164" cy="214" r="3.2" fill="#7d8590"/>
<circle cx="164" cy="254" r="3.2" fill="#7d8590"/>
<circle cx="164" cy="294" r="3.2" fill="#7d8590"/>
<circle cx="164" cy="334" r="3.2" fill="#7d8590"/>
<circle cx="164" cy="374" r="3.2" fill="#7d8590"/>
<circle cx="210" cy="214" r="3.2" fill="#7d8590"/>
<circle cx="210" cy="254" r="3.2" fill="#7d8590"/>
<circle cx="210" cy="294" r="3.2" fill="#7d8590"/>
<circle cx="210" cy="334" r="3.2" fill="#7d8590"/>
<circle cx="210" cy="374" r="3.2" fill="#7d8590"/>
<circle cx="256" cy="214" r="3.2" fill="#7d8590"/>
<circle cx="256" cy="254" r="3.2" fill="#7d8590"/>
<circle cx="256" cy="294" r="3.2" fill="#7d8590"/>
<circle cx="256" cy="334" r="3.2" fill="#7d8590"/>
<circle cx="256" cy="374" r="3.2" fill="#7d8590"/>
<circle cx="302" cy="214" r="3.2" fill="#7d8590"/>
<circle cx="302" cy="254" r="3.2" fill="#7d8590"/>
<circle cx="302" cy="294" r="3.2" fill="#7d8590"/>
<circle cx="302" cy="334" r="3.2" fill="#7d8590"/>
<circle cx="302" cy="374" r="3.2" fill="#7d8590"/>
<circle cx="348" cy="214" r="3.2" fill="#7d8590"/>
<circle cx="348" cy="254" r="3.2" fill="#7d8590"/>
<circle cx="348" cy="294" r="3.2" fill="#7d8590"/>
<circle cx="348" cy="334" r="3.2" fill="#7d8590"/>
<circle cx="348" cy="374" r="3.2" fill="#7d8590"/>
<path d="M 118 254 L 164 334" fill="none" stroke="#fbbf24" stroke-width="3" marker-end="url(#mfbbf24)"/>
<text x="174" y="340" font-size="13" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">最短向量</text>
<text x="70" y="392" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">點＝候選答案；維度越高，找那條短向量越難</text>
<rect x="450" y="108" width="402" height="300" rx="10" fill="#161b22" stroke="#30363d" stroke-width="1.5"/>
<text x="472" y="148" font-size="17" fill="#c084fc" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">破解要花的力氣</text>
<text x="472" y="174" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">單位：運算次數的位元數（越大越難）</text>
<text x="472" y="214" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">安全目標：2 的 128 次方</text>
<path d="M 472 196 L 472 356" fill="none" stroke="#30363d" stroke-width="2"/>
<rect x="472" y="228" width="38" height="18" rx="3" fill="#3fb95055" stroke="#3fb950" stroke-width="1.5"/>
<text x="522" y="248" font-size="12.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">今天任何電腦都做不到</text>
<text x="472" y="300" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">這篇論文的方法：超過 2 的 1000 次方</text>
<rect x="472" y="314" width="300" height="18" rx="3" fill="#f472b655" stroke="#f472b6" stroke-width="1.5"/>
<text x="472" y="372" font-size="13" fill="#fbbf24" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">差了 872 個位元——不是「快一點」，是另一個宇宙</text>
<text x="48" y="440" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2 的 1000 次方約 10 的 301 次方，比可觀測宇宙的原子數（10 的 80 次方）還多 10 的 221 次方倍</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：左邊是「格」——把難題想成在點陣裡找最短的一條線。右邊是重點：安全目標是 2 的 128 次方，這篇論文要到 2 的 1000 次方以上才有用。</figcaption>
</figure>
<!-- /FIGURE -->

結論寫在 Anthropic 自己的貼文裡：「這些結果對今天的資訊安全系統<strong>沒有實際上的後果</strong>。」另外三篇論文甚至反過來：它們讓「沒有結構的格」看起來更安全。

## 4. 三個容易誤會的地方

<strong>一、RSA 沒有被破解。</strong>到目前為止，沒有任何公開的 RSA 破解。馬斯克那句話是「聽說」，不是研究結果。如果你在新聞或群組裡看到「RSA 完了」，那句話本身就是誤會。

<strong>二、「AI 破解密碼」也不精確。</strong>AI 不是拿來硬算的機器，它這次的角色是「找方法的工具」——Anthropic 說這些結果來自他們內部一個還沒對外開放的 Claude 模型。真正動手解密的是<strong>量子電腦</strong>，而可以用的量子電腦還沒做出來。所以「跟量子電腦無關」是錯的，「AI 只是找到方法」才對。

<strong>三、最矛盾的一點：要搬去的 ML-KEM，正是被研究的對象。</strong>那為什麼還要搬？因為兩邊的價差太大。用這篇論文的方法打 ML-KEM，要 2 的 1000 次方以上的量子運算；用量子電腦打 RSA 或橢圓曲線，需要的資源少得多。不搬，等於為了躲一個天文數字的攻擊，站在一個便宜得多的攻擊面前。

還有一個沒有答案的問題：官員暗示「還有別的東西沒公開」，方向可能是橢圓曲線（另一種正在用的鎖）。但這件事目前只有匿名消息來源，沒有公開證據——<strong>可以留意，不能當成結論</strong>。

## 5. 搬家時間表：四個時鐘，不是一個

很多人以為「2035 年再說」。實際上同時在跑的有四個期限，對象不一樣：

| 時鐘 | 誰要遵守 | 期限 |
|---|---|---|
| NIST IR 8547（2026/10/27 定稿） | 民間、所有人（沒有法律強制，但市場照這個走） | 2030 年後<strong>淘汰</strong> RSA 與橢圓曲線；2035 年後<strong>禁用</strong> |
| 行政命令 14412 ＋ OMB M-26-15（2026/6） | 聯邦民用機關，優先處理高影響系統與高價值資產 | 金鑰交換 <strong>2030 年底</strong>；數位簽章 2031 年底；其餘 2035 年底 |
| CNSA 2.0（NSA） | 國安系統（多數國防部系統） | 2027 年起新採購須支援；<strong>2033 年底</strong>全面只用後量子 |
| FAR 採購規則 | 聯邦承包商與其供應商 | <strong>2030 年底</strong>前符合 NIST 後量子標準 |

換句話說：如果你家的資料需要保密十年以上（病歷、客戶名單、程式碼、政府標案），2030 不是「開始準備」的年份，是「已經該搬完」的年份。

## 6. 那我可以做什麼

<strong>如果你只是一般使用者</strong>，其實已經在保護網裡：Chrome、Edge、Safari、Firefox 這幾年都陸續預設了混合式後量子金鑰交換，你連上支援的網站時，瀏覽器會自動用上。你要做的是三件無聊但有效的事：讓瀏覽器和系統保持更新、重要帳號開兩步驗證、不要把「有鎖頭圖示」當成安全保證（釣魚網站也有鎖頭）。

<strong>如果你管網站或系統</strong>，順序是：先換金鑰交換（TLS 的混合群組名稱是 X25519MLKEM768），再處理簽章。要注意三件事——兩端都支援才生效、舊的用戶端會讓你默默退回傳統模式、以及一定<strong>從外部實測</strong>（例如 `openssl s_client -groups X25519MLKEM768` 看協商結果），不要只看設定檔。

SSH 這邊的版本號很容易記錯：OpenSSH <strong>9.0</strong>（2022）起預設就有後量子金鑰交換，但那是 sntrup761x25519-sha512；ML-KEM 版本 <strong>9.9</strong> 才加入，<strong>10.0</strong> 才成為預設，10.1 開始會對非後量子的連線跳警告。

簽章也有進展：OpenSSH <strong>10.6</strong>（2026 年 10 月）開始提供混合式後量子簽章 `ssh-mldsa44-ed25519`（ML-DSA-44 加 Ed25519），10.6p2 進一步允許用在憑證上。要注意它實作的是 IETF 草案、還沒成為正式標準，金鑰格式可能再變——先拿來測試，不要急著把整批既有金鑰換掉。

<strong>不要做的事</strong>：不要恐慌（政府自己的評估是不構成立即威脅）、不要自己發明密碼學、也不要因為這四篇論文就把 ML-KEM 換掉——那正是 CIRG（一個新成立、專門審查這類事件的密碼學家小組）、IBM 與 Cloudflare 一致反對的做法。

## 7. 資料來源

| 項目 | 連結 | 實查結果 |
|---|---|---|
| 三機構聯合聲明（2026/12/2） | [cisa.gov](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities) | 原文用 “do not present an immediate and widespread threat”；全文未提 Anthropic、未提任何演算法 |
| NSA 另一份聲明 | [thehackernews.com](https://thehackernews.com/2026/12/nsa-urges-immediate-post-quantum.html) | 對國安系統用 “a significant threat”，要求立即加速 |
| 八家公司連署 | [cnbc.com](https://www.cnbc.com/2026/12/03/tech-microsoft-anthropic-quantum-crypto-nsa-warning.html) | 連署名單正好八家；用語 “accelerate the migration as soon as possible” |
| 四篇論文與「與 RSA 無關」 | [securityweek.com](https://www.securityweek.com/amid-encryption-rumors-anthropic-reveals-ai-found-attack-on-pqc/) | 主題為 module lattice；攻擊為量子演算法；僅在特定縮放下更快 |
| 2 的 1000 次方仍不夠 | [research.ibm.com](https://research.ibm.com/blog/anthropic-pqc-security) | 含 ring degree 與 rank 的說明 |
| 時間表 | [postquantum.com](https://postquantum.com/security-pqc/nist-ir-8547-final/) | NIST IR 8547 定稿日 2026/10/27；2030 淘汰、2035 禁用；2031 起含 P-256 |
| OpenSSH 版本 | [openssh.org](https://www.openssh.org/pq.html) | 9.0 預設 sntrup761x25519-sha512；9.9 加入 mlkem768x25519-sha256；10.0 預設；官方這頁還沒更新 10.6 的簽章 |
| Cloudflare 提前到 2027 | [blog.cloudflare.com](https://blog.cloudflare.com/project-quantum-leap/) | 標題即「fully post-quantum in 2027」；比原規劃早兩年 |
| OpenSSH 10.6 混合簽章 | [pqchandbook.com](https://pqchandbook.com/news/2026/openssh-hybrid-ml-dsa-signatures/) | 10.6 啟用 ssh-mldsa44-ed25519；10.6p2 允許用於 CA；IETF 尚無正式標準 |

> <strong>查證說明</strong>：本文的日期、數字與引文在 2026-12-04 對照一手來源（政府新聞稿、IBM 研究部落格、OpenSSH 官方頁面）與媒體報導；「還有未公開的發現」一節只有匿名消息來源，文中已標明為未證實。
>
> <strong>封面與圖表</strong>：封面由本機 ComfyUI 的 Qwen-Image 2.1 生成，刻意不含文字；三張圖表都是手繪內嵌 SVG——含中文標籤的圖表交給 AI 生圖會爛成方塊。
