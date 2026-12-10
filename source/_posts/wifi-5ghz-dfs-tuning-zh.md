---
title: Wi-Fi 調校實錄：把 5GHz 移出 DFS 頻道，為什麼反而更慢？
date: 2026-12-10 21:30:00
categories:
  - 技術實測
tags:
  - Wi-Fi
  - AiMesh
  - 無線網路
  - DFS
  - 頻道調校
  - 實測
index_img: /img/covers/wifi-5ghz-dfs-tuning-zh.png
banner_img: /img/covers/wifi-5ghz-dfs-tuning-zh.png
---

## 一句話總結

我把一台 Wi-Fi 7 路由器（三台 AiMesh、有線回程）的 5 GHz 從 DFS 頻道搬到「理論上更安全」的非 DFS 頻道，結果實測干擾指標惡化 <strong>三到四倍</strong>，於是我把它搬了回去。<br />
這件事的價值不在「調好了」，而在<strong>「先量、再改、寫好回滾條件」</strong>——沒有量化標準的調校，只是在換一個自己比較喜歡的錯誤。<br />
如果你只想帶走一句話：<strong>Auto 頻道不是懶，很多時候它比你的直覺更懂你家的電波環境。</strong>

## 1. 緣起：規格很滿，但沒有任何數據

手上的無線環境是這樣的：

| 角色 | 機型 | 頻段 | 回程 |
|---|---|---|---|
| 主節點 | Wi-Fi 7 四無線機種 | 2.4 / 5 / 6 ×2 | — |
| 子節點 A | RT-AX86U | 2.4 / 5 | 有線 |
| 子節點 B | 另一台 Wi-Fi 7 機種 | 2.4 / 5 / 6 | 有線 |

三台都在線、有線回程、延遲 1 ms 以內。聽起來沒什麼好调的。

但我做了一件很多教學文不會叫你做的事：<strong>先把現況全部量一遍</strong>，再決定要不要動手。量完之後發現兩個事實：

1. **主節點的四條無線，關聯用戶端全部是 0**。所有手機、筆電、電視盒都掛在兩個子節點上。
2. **5 GHz 落在一個 DFS 頻道，而且開著 160 MHz**。

第 2 點在所有「Wi-Fi 調校」文章裡都是標準的紅字：DFS 頻道要偵測雷達、要等 CAC、一偵測到就得讓路。所以直覺很自然——把它搬到非 DFS 的頻道就好了。

這篇就是這個直覺被數據打敗的紀錄。

## 2. 核心概念：5 GHz 為什麼非得有 DFS

5 GHz 不是一整段都可以隨便用。它被切成一塊一塊，其中幾塊<strong>原本是氣象雷達、軍用雷達在用</strong>，法規要求 Wi-Fi 裝置「借用但不能妨礙」：

| 區塊 | 頻道 | 是否 DFS | 特性 |
|---|---|---|---|
| UNII-1 | 36–48 | 否 | 室內為主，功率受限，**所有人的首選** |
| UNII-2A | 52–64 | **是** | 要偵測雷達 |
| UNII-2C | 100–144 | **是** | 範圍最大的一段；功率上限通常比 36–48 寬鬆 |
| UNII-3 | 149–165 | 否 | 功率較寬鬆 |

「DFS」的代價具體長這樣：

- **開機或換頻道要先「監聽」**（CAC），60 秒起跳，某些頻道可以到 10 分鐘。這段時間那條 5 GHz 是<strong>完全不能用</strong>的。
- **運行中偵測到雷達**，裝置必須立刻撤離，換到別的頻道——你正在看 4K 影片、正在視訊會議，就是那一瞬間斷。
- **160 MHz 需要連續 8 個 20 MHz 頻道**。非 DFS 的 UNII-1 只有 4 個頻道（36–48），湊不出 160；想開 160，幾乎一定得踩進 DFS。

所以「160 MHz + DFS」是一個套裝：你換來兩倍理論頻寬，代價是隨時可能被雷達趕走。

### 2.1 法規這一層：DFS 不是「風險」，是義務

上面那些代價看起來像設計缺陷，其實是法規要求：

- 畫給雷達的那幾段（大致是頻道 100–144）<strong>必須具備 DFS 偵測能力才能用</strong>。個人使用的 Wi-Fi 設備在多數地區免領牌，但「免領牌」不等於「免遵守」——技術規範還是得符合。
- 所以在設定裡把雷達偵測關掉，不是「優化」，是把裝置變成違規品，而且會干擾氣象與航空雷達。
- 各地區的頻段切法與<strong>功率上限</strong>差很多，但常見的結構是：<strong>36–48 那段的功率上限最低、DFS 那段反而寬鬆得多、149–165 那段最寬</strong>。也就是說，DFS 段不只是「比較空」，它還被允許用更大的功率——用的人少，干擾自然低。
- 還有一個容易忽略的細節：<strong>80/160 MHz 會跨頻帶</strong>。當 160 MHz 從 36 起跳、跨進 52–64，整條連線就會被<strong>最低的那個功率上限</strong>綁住。

三個實務結論：

1. <strong>不要關雷達偵測</strong>，也不要為了「看起來穩定」去選不該用的頻道。原廠的 Auto 會自己處理這件事。
2. <strong>不要改 country code</strong>。改了可能出現「主機可用、節點不相容」，而且是把合規責任往自己身上攬。
3. <strong>AiMesh 節點的地區版本要相容</strong>。同一套頻道計畫，主節點支援不代表子節點支援；換頻道前先確認節點型號與地區版本，這也是我後面實驗只敢動「三台都支援」的頻道的原因。

如果只讀到這裡，結論應該是「那就避開 DFS 啊」。我也是這樣想的。**然後我去量了。**

## 3. 量測：三個數字就夠判斷一條無線好不好

### 3.0 前置：先把 SSH 入口打開

原廠韌體的管理頁就能開 SSH，不需要刷第三方韌體。順序是這樣：

1. 瀏覽器進管理頁：`http://<路由器 LAN IP>`（有些機型 HTTPS 在 `:8443`）。
2. 左側 <strong>系統管理 → 系統</strong>（Administration → System）。
3. 「啟用 SSH」選 <strong>LAN only</strong>。不要選 LAN &amp; WAN——那等於把管理介面掛到外網。
4. 「SSH 連接埠」預設 22，也可改成 1024–65535。我這台用了非預設埠，所以每次連線都要帶 `-p`。
5. 「允許使用密碼登入」：<strong>先留「是」</strong>。等金鑰驗證成功再考慮關掉；順序反了、公鑰又貼錯一個字，你就只剩 Web UI 這條退路。
6. 「授權金鑰」：貼入下面產生的<strong>公鑰</strong>，必須是<strong>單行</strong>。
7. 按<strong>頁面最下面</strong>那顆「套用」。我第一次只改了欄位沒按套用，埠根本沒開，還以為是防火牆擋的。

本機產金鑰並登入：

```sh
ssh-keygen -t ed25519 -C "router-admin" -f ~/.ssh/router_ed25519
cat ~/.ssh/router_ed25519.pub     # 整行貼進「授權金鑰」欄位
ssh -p <你的埠> -i ~/.ssh/router_ed25519 <你的管理帳號>@<路由器 LAN IP>
```

三個一定會踩到的坑：

- <strong>管理帳號不叫 `admin` 是常態</strong>（同一頁可以改）。改過之後就必須用新名稱登入，否則跳 `Permission denied (publickey,password)`，看起來像金鑰壞了，其實是帳號不存在——dropbear 不會告訴你兩者的差別。
- <strong>改過埠就要帶 `-p`</strong>；用 `scp` 抓檔案時是大寫的 `-P`。
- <strong>不要開 Telnet</strong>，那是明文傳輸，而且官方自己也不建議。

> <strong>隱私提醒</strong>：`nvram` 備份檔裡有 Wi-Fi 密碼（`wpa_psk`）與管理員密碼雜湊，等同你家網路的鑰匙。<br />
> 只用 `ssh ... cat` 抓回自己的電腦，<strong>不要貼進對話、共筆或 issue</strong>；本文所有數字都只取「統計結果」，不取任何識別資訊。<br />
> 同理，私鑰（`router_ed25519`，沒有 `.pub` 那個檔）永遠不外流——要分享只給公鑰。

### 3.1 三個數字就夠了

連上之後只跑唯讀指令，真正有用的只有三組：


**① 目前的頻道與頻寬**

```sh
wl -i wl0 chanspec     # 例：100/160 (0xe872)
```

`100/160` 表示主頻道 100、頻寬 160 MHz。同時看 nvram 裡的設定來源：

```sh
nvram get wl0_chanspec   # 0 = Auto（自動選頻）
nvram get wl0_sel_bw     # 160
```

**② 這條頻道有多吵：`chanim_stats`**

```sh
wl -i wl0 chanim_stats
```

這張表是整篇文章的核心，值得逐欄看：

| 欄位 | 意思 | 怎麼讀 |
|---|---|---|
| `idle` / `busy` | 取樣期間閒置／忙碌的比例 | 兩者相加是總樣本，**看比例不看絕對值** |
| `obss` | 別人的基地台在講話 | 越高代表鄰居越多 |
| `inbss` | 自己的用戶端在講話 | 你這台自己在用 |
| `glitch` | 實體層雜訊／CRC 錯誤 | 干擾的粗略指標 |
| `badplcp` | **前導碼解不出來** | 最硬的干擾證據：真的有別人在同頻道打 |
| `knoise` | 底噪 | -90 以下算乾淨 |

**③ 鄰居到底在哪：`escanresults`**

```sh
wl -i wl3 escanresults        # scanresults 在這台會回 "wl: Not Found"，要用 escanresults
```

每一筆有 SSID、頻道、RSSI。這一步讓我發現 2.4 GHz 的關鍵事實（後面會講）。

順手再確認一件事：**AiMesh 回程到底是有線還是無線**。方法很土但很準——直接 ping 兩台節點：

```
0% packet loss，平均 0.93 ms / 0.94 ms
```


## 4. 基準線：一條乾淨到讓人不想動的頻道

改任何東西前先存證。第一次量到的數字是：

| 頻道 | idle | busy | obss | glitch | badplcp | 底噪 |
|---|---|---|---|---|---|---|
| **100 / 160（DFS）** | **92** | **11** | 7 | 5 | **0** | -91 dBm |

翻譯成白話：<strong>這一整條 160 MHz，92% 的時間是空的；隔壁基地台幾乎沒在講話；前導碼錯誤 0 次。</strong>

這不是「還過得去」，這是「教科書等級的乾淨」。而它偏偏是我打算搬走的那條 DFS 頻道。

同時 2.4 GHz 長這樣：

| 頻道 | idle | busy | obss | glitch | 底噪 |
|---|---|---|---|---|---|
| 6 / 20（非 DFS） | 53 | **67** | 28 | **539** | -81 dBm |

2.4 GHz 忙了 56%、雜訊事件 539 次。這是典型的「大樓住宅區 2.4 GHz 戰場」。

於是問題變成：該動的到底是 5 GHz，還是別的？

## 5. 假設與實驗設計

我把假設寫成一條可以被否證的句子：

> <strong>把 5 GHz 從 DFS 頻道 100 搬到非 DFS 的 36 或 149，並把頻寬降到 80 MHz，可以消除雷達中斷風險，且不顯著增加干擾。</strong>

為了不讓自己事後找藉口，我先訂好判定標準：

1. 改完後 `idle` **不得低於基準的 92%**（容許量測誤差，取「不明顯變差」為準）。
2. 兩台節點 3 分鐘內必須回到線上，0% 掉包。
3. **一次只改一個變數**：先頻道，再頻寬；沒改善就立刻還原，不做「順便一起調」。

而且我先準備好還原指令，才動手：

```sh
nvram set wl0_chanspec=0 ; nvram set wl0_sel_bw=160
nvram commit ; service restart_wireless
```

（`chanspec=0` 就是 Auto。這是原廠出廠值，也是我這篇文章最後停的地方。）

## 6. 實驗結果：三條頻道，兩種死法

| 頻道 | idle | busy | obss | glitch | badplcp | 判定 |
|---|---|---|---|---|---|---|
| 100 / 160（基準，DFS） | 92 | 11 | 7 | 5 | 0 | ✅ 最乾淨 |
| 44 / 80（UNII-1） | 62 | **39** | 29 | 31 | 7 | ❌ 忙 3.5 倍 |
| 149 / 80（UNII-3） | 54 | **47** | 22 | 70 | **46** | ❌ 最差 |

<figure>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 360" role="img" aria-label="5GHz 頻段地圖與三組實測 busy 比例">
<rect width="900" height="360" fill="#ffffff"/>
<rect x="40" y="14" width="14" height="14" rx="3" fill="#dcfce7" stroke="#15803d"/>
<text x="60" y="26" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#1f2937">非 DFS</text>
<rect x="126" y="14" width="14" height="14" rx="3" fill="#fef3c7" stroke="#b45309"/>
<text x="146" y="26" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#1f2937">DFS（要讓路給雷達）</text>
<rect x="40.0" y="56" width="126.1" height="64" rx="6" fill="#dcfce7" stroke="#15803d" stroke-width="1.5"/>
<text x="103.0" y="84" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="15" font-weight="600" fill="#1f2937">UNII-1</text>
<text x="103.0" y="106" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#6b7280">ch 36–48</text>
<rect x="178.1" y="56" width="126.1" height="64" rx="6" fill="#fef3c7" stroke="#b45309" stroke-width="1.5"/>
<text x="241.1" y="84" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="15" font-weight="600" fill="#1f2937">UNII-2A</text>
<text x="241.1" y="106" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#6b7280">ch 52–64</text>
<rect x="316.2" y="56" width="378.2" height="64" rx="6" fill="#fef3c7" stroke="#b45309" stroke-width="1.5"/>
<text x="505.3" y="84" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="15" font-weight="600" fill="#1f2937">UNII-2C</text>
<text x="505.3" y="106" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#6b7280">ch 100–144</text>
<rect x="706.4" y="56" width="157.6" height="64" rx="6" fill="#dcfce7" stroke="#15803d" stroke-width="1.5"/>
<text x="785.2" y="84" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="15" font-weight="600" fill="#1f2937">UNII-3</text>
<text x="785.2" y="106" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#6b7280">ch 149–165</text>
<line x1="30" y1="300" x2="870" y2="300" stroke="#cbd5e1" stroke-width="1"/>
<rect x="58.0" y="206.4" width="90" height="93.6" rx="4" fill="#334155" opacity="0.85"/>
<text x="103.0" y="196.4" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="16" font-weight="700" fill="#1f2937">39%</text>
<text x="103.0" y="318" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="12" fill="#6b7280">80 MHz</text>
<text x="241.1" y="250" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#6b7280">未測</text>
<rect x="460.3" y="273.6" width="90" height="26.4" rx="4" fill="#334155" opacity="0.85"/>
<text x="505.3" y="263.6" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="16" font-weight="700" fill="#1f2937">11%</text>
<text x="505.3" y="318" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="12" fill="#6b7280">160 MHz</text>
<rect x="740.2" y="187.2" width="90" height="112.8" rx="4" fill="#334155" opacity="0.85"/>
<text x="785.2" y="177.2" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="16" font-weight="700" fill="#1f2937">47%</text>
<text x="785.2" y="318" text-anchor="middle" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="12" fill="#6b7280">80 MHz</text>
<text x="30" y="340" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" fill="#6b7280">busy 佔用率（%，實測取樣）</text>
<text x="530" y="250" font-family="Microsoft JhengHei, Segoe UI, sans-serif" font-size="13" font-weight="600" fill="#15803d">← 最終留在這裡</text>
</svg>

<figcaption>圖 1：5 GHz 頻段地圖與三組實測。橘色是 DFS 區塊（要讓路給雷達），綠色是非 DFS；柱狀是各組的實測 busy 佔用率。</figcaption>
</figure>

三件事值得注意：

**① busy 從 11% 跳到 39% 與 47%。** 這不是誤差，是三到四倍。

**② `badplcp` 從 0 變成 7 與 46。** 這個欄位是「前導碼解不出來」——意思是<strong>有別人在同一頻道同時講話，而且吵到連開頭都聽不清楚</strong>。這是最難造假、也最難用「可能是量測誤差」帶過的證據。

**③ 149 那條特別慘。** 我原本以為高頻段（UNII-3）鄰居最少，結果 `badplcp` 46 是全場最高。

### 中間還踩到一個坑：ACS 會把你的設定改回去

第一次我把頻道設成 36/80，重啟無線服務後讀回來卻是 **44/80**。第二次設 149/80，回來變成 **48/80**——直接被拉回 UNII-1。

原因是這台機器的自動選頻程序（ACS）在無線服務重啟時會重新評估，把我寫進 nvram 的固定頻道覆寫掉。要真正繞過它，得在驅動層操作：

```sh
wl -i wl0 down
wl -i wl0 chanspec 149/80
wl -i wl0 up
```

這樣才會停在 149/80。（但這也意味著：<strong>用 nvram 固定頻道，不一定能撐過一次服務重啟</strong>，除非同時處理 ACS。這是很多教學文沒講的部分。）

## 7. 為什麼「非 DFS」反而更吵：一個很人性的解釋

把 DFS 想成一條「保留給救護車的車道」。法規說：你可以開，但聽到鳴笛要立刻讓開。

結果就是——<strong>所有不想讓開的人，全擠到另外兩條車道上。</strong>

UNII-1（36–48）只有 4 個頻道，UNII-3（149–165）只有 5 個，而且 80 MHz 一次要吃 4 個。全社區的路由器都「聽話地避開 DFS」時，這兩段就變成公共廣場；而 DFS 那 12 個頻道反而空著，因為大部分人不敢用。

我量到的就是這個結構性結果：<strong>「合規又安全」的選擇，在擁擠的住宅區裡等於「跟所有人擠在一起」。</strong>

這也是為什麼 Auto 頻道常常是對的——它會即時評分（這台機器甚至維護一份排除清單，見下節），而人的直覺只會記得「DFS 不安全」這個標籤。

## 8. 意外發現：路由器自己有一份黑名單

在準備第二輪實驗時，我在 nvram 裡找到這串：

```
wl0_acs_excl_chans=0xd0a5,0xd8a7,0xe0ab,0xeca3,0xe09b,0xe19b,0xe29b,0xe39b,...
```

這是 ACS 的「排除頻道」清單（chanspec 的 16 進位編碼）。而 `0xe09b`……正是我剛剛手動設定的 **149/80**。

<strong>也就是說：路由器在我動手之前，就已經知道 149/80 那一段不值得用，並把它列進黑名單了。</strong> 我的實驗只是把它的判斷重新驗證了一次，順便證明了人（我）比它笨。

這件事的實務意義：當你看到某個頻道「理論上很乾淨」卻被系統自動排除時，先別急著罵韌體笨——它可能有你沒量到的資料（歷史干擾、雷達事件、鄰近 AP 的密度）。

## 9. 結論：這次最好的修改，是不改

把三條頻道並排之後，決策變得毫無懸念。我執行了還原，然後重新量一次確認回到基準：

| 項目 | 現況 | 決定 | 理由 |
|---|---|---|---|
| 5 GHz 頻道 | Auto（落在 DFS 100） | <strong>不動</strong> | 實測 idle 92–94%，非 DFS 選項全部更差 |
| 5 GHz 頻寬 | 160 MHz | <strong>不動</strong> | 同上；降 80 MHz 沒有換到乾淨頻道，等於白損失頻寬 |
| 2.4 GHz | ch 6 / 20 MHz | <strong>不動</strong> | 已知最佳（見下節） |
| 6 GHz ×2 | 320 MHz，Auto | <strong>不動</strong> | 6 GHz 沒有 DFS 問題，320 MHz 是正當用法 |
| 漫遊助手 | -70 dBm（預設） | <strong>不動</strong> | 沒有「強訊號被踢」的證據；調鬆只會讓裝置黏在爛訊號上 |

還原後重測：`100/160`、idle **94%**、`badplcp` **0**、兩台節點 0.90 / 0.94 ms、0% 掉包。

順帶把法規講清楚：留在 100/160 <strong>完全合法</strong>。DFS 是「必須具備並持續運作」的義務，不是「禁止使用」；真正的違規情境是有人為了「穩定」把雷達偵測關掉——那既不合法，也會蓋掉真正的雷達訊號。

要特別強調一件事：<strong>我從頭到尾沒有執行 `nvram commit`。</strong> 上面所有實驗都只存在於記憶體，重開機就消失；而還原後我逐字比對了改動前的備份，確認 `wl0_chanspec=0`、`wl0_sel_bw=160` 與原值完全相同——<strong>淨變更 0，所以連 commit 都不需要。</strong>

## 10. 補記：真正糟的是 2.4 GHz，但它已經無解

5 GHz 很乾淨，2.4 GHz 卻 busy 56%、雜訊事件 539 次。我把附近的基地台全掃了一遍：

| 頻道 | 最強鄰居訊號 | 備註 |
|---|---|---|
| 1 | **-49 dBm** | 另有 -60 dBm 的 40 MHz 基地台 |
| 2 | -56 dBm | 40 MHz，涵蓋 1–5 |
| 4 | -60 dBm | |
| **6（我在這）** | **-72 dBm** | 只有一個弱鄰居 |
| 8 | -68 dBm | |
| 9 | -58 dBm | |
| 11 | -65 dBm | |

結論很清楚：<strong>我已經在最乾淨的那個頻道上了。</strong> 1 有 -49 dBm 的強鄰居、11 有 -65 dBm，而 6 只有 -72 dBm。

那 539 次雜訊事件哪來的？鄰居在 ch1 跑 **40 MHz**，頻寬一半溢到 3–5，離 6 只差一格。<strong>這是「別人的設定」造成的，我這裡無解</strong>——除非搬家，或把 AP 換個位置／換天線角度去改變接收幾何。這也是為什麼「2.4 GHz 很吵」常常不是你的錯。

## 11. 可複製的調校順序

如果你也想調自己的路由器，順序大概是這樣（每一步都可以停）：

1. **先確認回程**：ping 子節點。無線回程的 RTT 是 2–10 ms 且抖動大；有線是 1 ms 上下且穩。這決定你換頻道時節點會不會掉。
2. **存證**：記下 `chanspec` 與 `chanim_stats` 的 idle/busy/obss/badplcp。沒有基準線，後面所有比較都是幻覺。
3. **先寫判定標準與還原指令**，再動手。我的標準是「idle 不得低於基準」，還原指令只有一行。
4. **一次只改一個變數**，改完等 60–90 秒讓鄰居與節點穩定，再量。
5. **沒改善就還原，不要留戀。** 這一步最難，因為人會想替自己的決定辯護。

如果只能帶走一條：<strong>先量，再改。</strong> 你可能會發現，那個「看起來很危險」的設定，其實是全場最乾淨的。

> <strong>說明</strong>：本文所有數字都來自一次實際的量測（單一時間點、單一環境），
> 干擾會隨時間與鄰居變化，數值不保證可複製到你家。<br />
> 圖表為手繪內嵌 SVG——含中文標籤的圖表交給 AI 生圖會爛成方塊。<br />
> 封面為本機 ComfyUI 的 Qwen-Image 生成，刻意不含文字。

## 附錄：這次用到的唯讀指令

```sh
# 環境與頻段
nvram get productid ; nvram get buildno
for i in 0 1 2 3; do echo "wl$i=$(nvram get wl${i}_ifname) nband=$(nvram get wl${i}_nband)"; done

# 目前頻道與頻寬
wl -i wl0 chanspec ; nvram get wl0_chanspec ; nvram get wl0_sel_bw

# 干擾與忙碌度
wl -i wl0 chanim_stats

# 鄰居（這台機型 scanresults 會回 "wl: Not Found"，要用 escanresults）
wl -i wl3 escanresults

# 已連線裝置與速率
wl -i wl0 assoclist
wl -i wl0 sta_info <MAC> | grep -e rssi -e rate

# AiMesh 節點與回程品質
nvram get cfg_device_list
ping -c 6 <節點 IP>
```


無線回程不可能這麼低又這麼穩。所以兩台都是走線，這件事讓後面的實驗風險小很多（換頻道不會把節點踢下線，只會讓它同步換頻道）。
