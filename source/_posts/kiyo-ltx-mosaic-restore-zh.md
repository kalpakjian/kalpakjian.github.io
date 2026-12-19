---
title: kiyo-ltx 馬賽克還原：從安裝到批次的 7 條實測（RTX 4090）
date: 2026-12-19 20:00:00
categories:
  - AI 研究札記
tags:
  - kukkiri
  - kiyo-ltx
  - LTX
  - 馬賽克還原
  - 影片修復
  - RTX 4090
  - TensorRT
  - PowerShell
index_img: /img/covers/kiyo-ltx-mosaic-restore-zh.png
banner_img: /img/covers/kiyo-ltx-mosaic-restore-zh.png
---

> 一句話：<strong>馬賽克不是被「還原」，是被「重新畫出來」</strong>。<br />
> 這篇把一條 2 小時的 1080p 影片，從安裝、設定到批次執行的整套路徑寫完：實測 7 條片、814 分鐘、平均 1.44× 片長。<br />
> 最有用的一條定律：<strong>覆蓋率每多 10 個百分點，耗時倍數就多約 0.5×</strong>，以及七個會讓你白跑好幾小時的坑。

## 先講人話：馬賽克抹掉的是「資訊」

一格馬賽克，是很多像素的平均色。它把紋理、邊緣、細節全部丟掉，只留下「這一塊大概是什麼顏色」。
所以任何工具面對馬賽克框，都只有兩條路：

- <strong>插值</strong>（BasicVSR++ 家族，Jasna / Lada / kiyo-v4）：拿前後幀與旁邊的像素「補」出平滑的過渡 —— 穩定、不會無中生有，但糊。
- <strong>生成</strong>（kiyo-ltx，底層是 LTX-2.5 影片擴散模型）：用學過的視覺先驗「畫」出皮膚、髮絲那類高頻紋理 —— 清楚，但本質上是編的。

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 470" role="img" aria-label="圖 1：框外雙雙原樣通過，真正的差別只在馬賽克框內 (fig1)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">同一格畫面，兩種方法動的地方不同</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">框外兩者都原樣通過；差別只在馬賽克框內：一個插值、一個生成</text>
<rect x="48" y="110" width="286" height="190" rx="10" fill="#08141a" stroke="#222b36" stroke-width="1.5"/>
<text x="60" y="138" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">來源畫面 1920×1080</text>
<rect x="62" y="152" width="116" height="132" rx="10" fill="#161b22" stroke="#2dd4bf88" stroke-width="1.5"/>
<text x="120" y="224" font-size="15" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">框外</text>
<rect x="190" y="152" width="130" height="132" rx="10" fill="#161b22" stroke="#fbbf2488" stroke-width="1.5"/>
<path d="M 206 154 L 206 208" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 206 238 L 206 282" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 228 154 L 228 208" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 228 238 L 228 282" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 250 154 L 250 208" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 250 238 L 250 282" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 272 154 L 272 208" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 272 238 L 272 282" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 294 154 L 294 208" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 294 238 L 294 282" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 192 170 L 318 170" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 192 192 L 318 192" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 192 258 L 318 258" fill="none" stroke="#2c3440" stroke-width="1"/>
<path d="M 192 280 L 318 280" fill="none" stroke="#2c3440" stroke-width="1"/>
<text x="255" y="224" font-size="14" fill="#e6edf3" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">馬賽克框內</text>
<text x="255" y="300" font-size="12" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">（資訊已經不存在）</text>
<rect x="356" y="110" width="176" height="34" rx="8" fill="#1c2230" stroke="#222b36" stroke-width="1.5"/>
<text x="444.0" y="132" font-size="13" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">方法</text>
<rect x="542" y="110" width="128" height="34" rx="8" fill="#1c2230" stroke="#222b36" stroke-width="1.5"/>
<text x="606.0" y="132" font-size="13" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">框外</text>
<rect x="682" y="110" width="250" height="34" rx="8" fill="#1c2230" stroke="#222b36" stroke-width="1.5"/>
<text x="807.0" y="132" font-size="13" fill="#8b949e" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">框內（馬賽克）</text>
<rect x="356" y="154" width="176" height="62" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="370" y="180" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">BasicVSR++</text>
<text x="370" y="200" font-size="11" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">Jasna / kiyo-v4</text>
<rect x="542" y="154" width="128" height="62" rx="10" fill="#161b22" stroke="#222b36" stroke-width="1.5"/>
<text x="606" y="190" font-size="12.5" fill="#3fb950" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原樣通過</text>
<rect x="682" y="154" width="250" height="62" rx="10" fill="#161b22" stroke="#58a6ff44" stroke-width="1.5"/>
<text x="696" y="190" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">時序插值：平滑，但不長新紋理</text>
<rect x="356" y="226" width="176" height="62" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="370" y="252" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">kiyo-ltx</text>
<text x="370" y="272" font-size="11" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LTX-2.5 + IC-LoRA</text>
<rect x="542" y="226" width="128" height="62" rx="10" fill="#161b22" stroke="#222b36" stroke-width="1.5"/>
<text x="606" y="262" font-size="12.5" fill="#3fb950" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原樣通過</text>
<rect x="682" y="226" width="250" height="62" rx="10" fill="#161b22" stroke="#2dd4bf44" stroke-width="1.5"/>
<text x="696" y="262" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">生成紋理：由 LTX 先驗「畫」出來</text>
<rect x="356" y="298" width="176" height="62" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="370" y="324" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">～5 秒一個窗</text>
<text x="370" y="344" font-size="11" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LTX clips</text>
<rect x="542" y="298" width="128" height="62" rx="10" fill="#161b22" stroke="#222b36" stroke-width="1.5"/>
<text x="606" y="334" font-size="12.5" fill="#3fb950" font-weight="700" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">原樣通過</text>
<rect x="682" y="298" width="250" height="62" rx="10" fill="#161b22" stroke="#fbbf2444" stroke-width="1.5"/>
<text x="696" y="334" font-size="12" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">窗內重繪，窗與窗之間靠重疊銜接</text>
<text x="48" y="392" font-size="13" fill="#e6edf3" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">低碼率不會讓兩者拉平：框內是「有沒有資訊」的問題，不是頻寬問題；</text>
<text x="48" y="416" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">低碼率只會把 kiyo-ltx 剛生成的細節再壓糊一次 —— 所以輸出碼率要自己調高。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 1：框外兩者都不動；差別只在馬賽克框內 —— BasicVSR++ 做時序插值，kiyo-ltx 用 LTX 生成紋理。</figcaption>
</figure>
<!-- /FIGURE -->

關鍵是**框外兩者都不動**。低碼率不會讓兩者拉平，因為差別只在框內 ——
框內是「有沒有資訊」的問題，不是頻寬問題。

## 工具與名詞（30 秒版）

| 名詞 | 是什麼 |
|---|---|
| <strong>kukkiri</strong> | 開源工具（GPL-3.0），負責「偵測 → 追蹤 → 只修框內 → 貼回原片」，保留原音與時間軸 |
| <strong>kiyo-ltx-v1.2</strong> | 建在 LTX-2.5 22B 上的 IC-LoRA 權重，約 29 GB，畫質最好、最慢 |
| <strong>kiyo-v4</strong> | 同一套工具的「快路徑」（BasicVSR++ 等級），452 MB，速度差約 10 倍 |
| <strong>LTX-2.5</strong> | Lightricks 的影片生成模型；kiyo-ltx 用它的蒸餾版（int8，12.45 GB） |
| <strong>TensorRT 引擎</strong> | 第一次跑要為這張卡編譯，10–20 分鐘，只做一次（之後檢查會顯示 done） |

## 安裝：三條路，我走的是最硬那條

| 路線 | 適合 | 備註 |
|---|---|---|
| 官方 installer（`kukkiri-setup.exe`，約 3 GB） | 新手、只要 GUI | 裝在使用者目錄，免管理員 |
| <strong>pip / uv</strong>（本篇） | 想跟其他工具隔離、要 CLI 自動化 | 要自己湊 torch + CUDA 13 wheel |
| Docker | Linux / NVIDIA Container Toolkit | `docker run --gpus all ...` |

```powershell
uv venv --python 3.12
uv pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu132
uv pip install -e ".[ltx]" --extra-index-url https://pypi.nvidia.com
uv pip install --no-deps "ltx-core @ git+https://github.com/Lightricks/LTX-2.git#subdirectory=packages/ltx-core"
uv pip install --no-deps "ltx-pipelines @ git+https://github.com/Lightricks/LTX-2.git#subdirectory=packages/ltx-pipelines"
uv pip install --no-deps torchaudio==2.11.1
uv pip install av==18.1.1
setx KUKKIRI_WEIGHTS D:\AI\kukkiri\weights
kukkiri check
```

走這條路踩到三個坑，先講給你省時間：

1. <strong>Python 3.11 不行</strong>：`scipy==1.18.1` 要 ≥3.12，uv 解析直接失敗。
2. <strong>`ltx-core` / `ltx-pipelines` 不在 `[ltx]` extra 裡</strong>：少了它們，kiyo-ltx 會 `ModuleNotFoundError: ltx_core`。用法是把 Lightricks/LTX-2 的兩個子套件 `--no-deps` 裝進來。
3. <strong>`av==18.1.0` 已被上游撤回</strong>（音訊解碼 double free），升到 18.1.1。

`kukkiri check` 全綠之後，第一次 `restore` 會自動下載權重（kiyo-ltx 約 29 GB）並編譯 TensorRT 引擎。

## 單條命令列：一個指令就夠

```powershell
kukkiri restore in.mp4 -o out.mp4 --model kiyo-ltx-v1.2 --sensitivity high --ltx-min-size 9 --bitrate 8
```

| 旗標 | 作用 | 建議 |
|---|---|---|
| `--model` | `kiyo-ltx-v1.2`（畫質）或 `kiyo-v4`（快 10 倍） | 要品質就 v1.2 |
| `--sensitivity` | 偵測靈敏度 `normal / high / low` | `high`（漏檢比誤檢貴） |
| `--ltx-min-size` | 小於畫面高度 X% 的框走 BasicVSR，大的才用 LTX | 預設 9；想快可 20 |
| `--ltx-strength` | LTX 的「膽子」 | 1.0 原樣；覺得會變形就 0.7–0.85 |
| `--bitrate` | 輸出碼率（Mbps） | 來源只有 4 Mbps 時，8–12 才保得住細節 |
| `--skip-check` | 連前置檢查說「已無碼」也照跑 | 平常不要 |
| `--start` / `--duration` | 只做一小段 | 試參數用 |
| `--full-frame` | 整幀重繪（會重畫臉） | 只給精選片段 |

## 批次腳本：七步、兩個名單

把上面那行包成 `batch-ltx.ps1`，每次處理 N 條，跑完把成品放進 `LTX\` 資料夾：

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 400" role="img" aria-label="圖 2：batch-ltx.ps1 的七個步驟與兩個名單檔 (fig2)" style="width:100%;height:auto;display:block">
<defs><marker id="m7d8590" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d8590"/></marker></defs>
<rect x="0.75" y="0.75" width="978.5" height="398.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">批次腳本在做什麼：七步、兩個名單</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">掃描 → 篩選 → 複製 → 容器健檢 → kukkiri 解碼 → 驗證 → 上傳＋清暫存</text>
<rect x="48" y="126" width="196" height="82" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="64" y="164.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">掃描</text>
<text x="64" y="185.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">遞迴找 mp4/mkv</text>
<rect x="264" y="126" width="196" height="82" rx="10" fill="#161b22" stroke="#2dd4bf66" stroke-width="1.5"/>
<text x="280" y="164.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">篩選</text>
<text x="280" y="185.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LTX / jasna / 重複</text>
<rect x="480" y="126" width="196" height="82" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="496" y="164.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">複製到本機</text>
<text x="496" y="185.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">驗大小</text>
<rect x="696" y="126" width="236" height="82" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="712" y="164.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">容器健檢</text>
<text x="712" y="185.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">ffmpeg -c copy 掃一遍</text>
<path d="M 246 167 L 260 167" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 462 167 L 476 167" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 678 167 L 692 167" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="48" y="268" width="226" height="82" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="64" y="306.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">kukkiri 解碼</text>
<text x="64" y="327.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">restore --model kiyo-ltx-v1.2</text>
<rect x="294" y="268" width="206" height="82" rx="10" fill="#161b22" stroke="#58a6ff66" stroke-width="1.5"/>
<text x="310" y="306.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">驗證</text>
<text x="310" y="327.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">時長、還原幀數</text>
<rect x="520" y="268" width="240" height="82" rx="10" fill="#161b22" stroke="#3fb95066" stroke-width="1.5"/>
<text x="536" y="306.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">上傳＋清暫存</text>
<text x="536" y="327.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">→ &lt;來源&gt;\LTX\&lt;片名&gt;.LTX.mp4</text>
<path d="M 276 309 L 290 309" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 502 309 L 516 309" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<path d="M 814 208 L 814 236" fill="none" stroke="#7d8590" stroke-width="2"/>
<path d="M 814 236 L 161 236" fill="none" stroke="#7d8590" stroke-width="2"/>
<path d="M 161 236 L 161 266" fill="none" stroke="#7d8590" stroke-width="2" marker-end="url(#m7d8590)"/>
<rect x="790" y="268" width="150" height="82" rx="10" fill="#161b22" stroke="#fbbf2466" stroke-width="1.5"/>
<text x="806" y="306.0" font-size="15.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">名單檔</text>
<text x="806" y="327.0" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">no-mosaic / corrupt</text>
<text x="48" y="380" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">失敗或跳過的三種結局：precheck-skip（判定無碼）→ no-mosaic.txt、corrupt-source（壞檔）→ corrupt.txt、0 幀 → 不上傳。</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 2：批次腳本七步；precheck-skip 與 corrupt-source 會寫進名單檔，之後掃描直接跳過，不重複浪費時間。</figcaption>
</figure>
<!-- /FIGURE -->

- <strong>`no-mosaic.txt`</strong>：前置檢查判定「已是無碼」或跑完 0 幀 → 記一行，之後掃描直接跳過。
- <strong>`corrupt.txt`</strong>：來源檔在容器層就壞了（EBML 截斷）→ 記一行，不再白複製 3 GB。
- <strong>容器健檢</strong>：複製完先跑 `ffmpeg -v error -i 檔 -c copy -f null -`。只掃容器不解碼，3 GB 約 **2–19 秒**，
  卻能抓到那種「跑到 64% 才炸」的壞檔。

三個實用開關：`-Count 1`（一次一條）、`-Only 'TEAM-062*'`（指定片）、`-DryRun`（只列清單不動檔）。

### 兩個小腳本救過場
- `finish-ltx.ps1`：外層 PowerShell 被關掉／睡著時，kukkiri 還在跑；這支會等它結束、驗時長、上傳、記帳、清暫存。
- `ltx-progress.ps1`：另開視窗看即時進度（`.part` 時長 ÷ 片長）。

腳本內建 `SetThreadExecutionState` 阻止系統睡眠 —— 這一條是被真實事故逼出來的（見下面的坑）。

## 實測：七條片、814 分鐘

同一個模型、同一張 RTX 4090，七條片從 98 分鐘到 134 分鐘：

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 520" role="img" aria-label="圖 3：七條影片的耗時倍數（實際耗時除以片長） (fig3)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="518.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">七條實測：耗時 ÷ 片長</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">藍＝預設參數（LtxMinSize 9、同碼率）；青＝LtxMinSize 20、Bitrate 8。粉線是 1.0×</text>
<text x="48" y="147" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">VEMA-126</text>
<text x="168" y="147" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">98 分</text>
<rect x="292.0" y="128" width="134.7304347826087" height="26" rx="5" fill="#58a6ff" stroke="#58a6ff" stroke-width="0"/>
<text x="434.7304347826087" y="146" font-size="12.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.27×</text>
<text x="48" y="193" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-4</text>
<text x="168" y="193" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">106 分</text>
<rect x="292.0" y="174" width="185.6521739130435" height="26" rx="5" fill="#58a6ff" stroke="#58a6ff" stroke-width="0"/>
<text x="485.6521739130435" y="192" font-size="12.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.75×</text>
<text x="48" y="239" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-2</text>
<text x="168" y="239" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">108.8 分</text>
<rect x="292.0" y="220" width="181.40869565217392" height="26" rx="5" fill="#58a6ff" stroke="#58a6ff" stroke-width="0"/>
<text x="481.40869565217395" y="238" font-size="12.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.71×</text>
<text x="48" y="285" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-062</text>
<text x="168" y="285" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.6 分</text>
<rect x="292.0" y="266" width="116.69565217391306" height="26" rx="5" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="416.69565217391306" y="284" font-size="12.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.10×</text>
<text x="48" y="331" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-3</text>
<text x="168" y="331" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">131.2 分</text>
<rect x="292.0" y="312" width="106.08695652173914" height="26" rx="5" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="406.0869565217391" y="330" font-size="12.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.00×</text>
<text x="48" y="377" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-5</text>
<text x="168" y="377" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">134 分</text>
<rect x="292.0" y="358" width="236.57391304347829" height="26" rx="5" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="536.5739130434783" y="376" font-size="12.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2.23×</text>
<text x="48" y="423" font-size="13.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-064</text>
<text x="168" y="423" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">117.7 分</text>
<rect x="292.0" y="404" width="105.02608695652175" height="26" rx="5" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="405.02608695652174" y="422" font-size="12.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.99×</text>
<path d="M 398.0869565217391 112 L 398.0869565217391 448" fill="none" stroke="#f472b6" stroke-width="1.6"/>
<text x="404.0869565217391" y="110" font-size="12" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.0×</text>
<circle cx="55" cy="476" r="7" fill="#58a6ff"/>
<text x="70" y="480" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">預設：LtxMinSize 9、同碼率</text>
<circle cx="355" cy="476" r="7" fill="#2dd4bf"/>
<text x="370" y="480" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LtxMinSize 20、Bitrate 8</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：同一批片，倍數從 0.99× 到 2.23×，差別主要來自馬賽克覆蓋率；LtxMinSize 20 把低覆蓋率的片壓到約 1.0×。</figcaption>
</figure>
<!-- /FIGURE -->

| 片 | 片長 | 耗時 | 倍數 | 覆蓋率 | 輸出 | 參數 |
|---|---|---|---|---|---|---|
| VEMA-126 | 98.0 分 | 7,459 s | 1.27× | 53% | 2.99 GB | 預設 |
| OFJE-174-4 | 106.0 分 | 11,106 s | 1.75× | 67% | 3.19 GB | 預設 |
| OFJE-174-2 | 108.8 分 | 11,161 s | 1.71× | 70% | 3.29 GB | 預設 |
| TEAM-062 | 118.6 分 | 7,842 s | 1.10× | 52% | 6.82 GB | 20 / 8 |
| OFJE-174-3 | 131.2 分 | 7,874 s | 1.00× | — | 7.50 GB | 20 / 8 |
| OFJE-174-5 | 134.0 分 | 17,918 s | 2.23× | 73% | 7.66 GB | 20 / 8 |
| TEAM-064 | 117.7 分 | 7,007 s | 0.99× | 55% | 6.68 GB | 20 / 8 |

合計 **814 分鐘影片、實際運算 19 小時 33 分**（牆鐘 20 小時 12 分，含一次 39 分鐘的系統睡眠），
加權平均 **1.44×**、中位數 **1.27×**。

另外做了一次「合成馬賽克 + 有真值」的量化驗證（121 幀 720p、只比對被塗的區域）：

| | PSNR | SSIM |
|---|---|---|
| 馬賽克版 | 20.49 dB | 0.525 |
| kiyo-ltx 還原 | **28.95 dB** | **0.868** |
| 增益 | **+8.47 dB** | **+0.34** |

（這次用的是 `--full-frame`，整幀重繪才做得到对照；正常模式只動框內，框外是像素級保留。）

## 效能定律：覆蓋率決定時間

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 470" role="img" aria-label="圖 4：馬賽克覆蓋率與耗時倍數的關係（兩組參數） (fig4)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">覆蓋率決定時間，參數決定斜率</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">橫軸：還原幀數 ÷ 總幀數；縱軸：實際耗時 ÷ 片長</text>
<path d="M 110.0 400.0 L 110.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="110.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">45%</text>
<path d="M 225.71428571428572 400.0 L 225.71428571428572 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="225.71428571428572" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">50%</text>
<path d="M 341.42857142857144 400.0 L 341.42857142857144 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="341.42857142857144" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">55%</text>
<path d="M 457.1428571428571 400.0 L 457.1428571428571 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="457.1428571428571" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">60%</text>
<path d="M 572.8571428571429 400.0 L 572.8571428571429 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="572.8571428571429" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">65%</text>
<path d="M 688.5714285714286 400.0 L 688.5714285714286 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="688.5714285714286" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">70%</text>
<path d="M 804.2857142857142 400.0 L 804.2857142857142 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="804.2857142857142" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">75%</text>
<path d="M 920.0 400.0 L 920.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="920.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">80%</text>
<path d="M 110.0 366.25 L 920.0 366.25" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="98.0" y="370.25" font-size="11.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1×</text>
<path d="M 110.0 281.875 L 920.0 281.875" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="98.0" y="285.875" font-size="11.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.5×</text>
<path d="M 110.0 197.5 L 920.0 197.5" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="98.0" y="201.5" font-size="11.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2×</text>
<path d="M 110.0 400.0 L 920.0 400.0" fill="none" stroke="#30363d" stroke-width="1.5"/>
<path d="M 110.0 400.0 L 110.0 130.0" fill="none" stroke="#30363d" stroke-width="1.5"/>
<circle cx="304.4" cy="320.7" r="7.5" fill="#58a6ff" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="316.4" y="324.7" font-size="11.5" fill="#e6edf3" text-anchor="start" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">VEMA-126</text>
<text x="316.4" y="324.7" font-size="11.5" fill="#e6edf3" text-anchor="start" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">VEMA-126</text>
<circle cx="621.5" cy="239.7" r="7.5" fill="#58a6ff" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="609.5" y="243.7" font-size="11.5" fill="#e6edf3" text-anchor="end" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-4</text>
<text x="609.5" y="243.7" font-size="11.5" fill="#e6edf3" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-4</text>
<circle cx="686.3" cy="246.4" r="7.5" fill="#58a6ff" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="698.3" y="250.4" font-size="11.5" fill="#e6edf3" text-anchor="start" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-2</text>
<text x="698.3" y="250.4" font-size="11.5" fill="#e6edf3" text-anchor="start" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-2</text>
<circle cx="269.7" cy="349.4" r="7.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="281.7" y="353.4" font-size="11.5" fill="#e6edf3" text-anchor="start" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">TEAM-062</text>
<text x="281.7" y="353.4" font-size="11.5" fill="#e6edf3" text-anchor="start" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">TEAM-062</text>
<circle cx="339.1" cy="367.9" r="7.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="351.1" y="371.9" font-size="11.5" fill="#e6edf3" text-anchor="start" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">TEAM-064</text>
<text x="351.1" y="371.9" font-size="11.5" fill="#e6edf3" text-anchor="start" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">TEAM-064</text>
<circle cx="760.3" cy="158.7" r="7.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="772.3" y="162.7" font-size="11.5" fill="#e6edf3" text-anchor="start" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-5</text>
<text x="772.3" y="162.7" font-size="11.5" fill="#e6edf3" text-anchor="start" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-5</text>
<circle cx="117" cy="448" r="7" fill="#58a6ff"/>
<text x="132" y="452" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">預設：LtxMinSize 9、同碼率</text>
<circle cx="447" cy="448" r="7" fill="#2dd4bf"/>
<text x="462" y="452" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LtxMinSize 20、Bitrate 8</text>
<text x="600" y="106" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">覆蓋率 73% 那一條：2.23×</text>
<text x="600" y="122" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">大面積馬賽克 ＝ 最慢也最難修</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：橫軸是馬賽克覆蓋率（還原幀 ÷ 總幀數），縱軸是耗時倍數。覆蓋率愈高、倍數愈大；LtxMinSize 20 主要省在低覆蓋率那端（約 1.0×），大區塊仍然要走 LTX。</figcaption>
</figure>
<!-- /FIGURE -->

把七條片畫出來，結論很乾淨：

- 覆蓋率 52–55% → **0.99–1.27×**
- 覆蓋率 67–70% → **1.71–1.75×**
- 覆蓋率 73% → **2.23×**

粗估公式：`倍數 ≈ 1 + 5 ×（覆蓋率 − 0.5）` —— 覆蓋率 50% 約 1.0×、70% 約 2.0×。
排程時直接用 **片長 × 1.5** 當中位估計，高覆蓋率的片抓到 2.3×；一晚 8 小時大約 2–3 條。

三個實際調得動的旋鈕：

1. <strong>`--ltx-min-size 20`</strong>：20% 以下的框退回 BasicVSR。低覆蓋率的片實測約省 30%（1.71× → 1.0×）；
   但覆蓋率一高（73%）仍然慢（2.23×）—— 大塊本來就還是交給 LTX。代價是小面積的品質退成「還可以」。
2. <strong>`--bitrate 8`</strong>：來源只有 4 Mbps，預設輸出跟來源同碼率 → 剛生成的細節再被壓糊一次。
   拉高碼率檔案約 2×；不追求就保持 `--quality same`。
3. <strong>`--ltx-strength 0.7–0.85`</strong>：大區塊會「發明」細節或變形時往下調，但太低會殘留塊狀。

## 七個真的踩過的坑

| 現象 | 原因 | 修法 |
|---|---|---|
| 跑了 39 分鐘後進度停住、外層腳本消失 | Windows 進睡眠，把 PowerShell 砍了（kukkiri 還在孤兒進程裡跑） | 腳本內建 `SetThreadExecutionState` 防睡眠；`powercfg /change standby-timeout-ac 0`；`finish-ltx.ps1` 接手 |
| 關掉 console 後，跑完沒有上傳 | 關視窗終止了分批腳本，kukkiri 是子進程活了下來 | 同上用 `finish-ltx.ps1`；或改用 `Start-Process -WindowStyle Hidden` 分離啟動 |
| 跑到 64% 才爆 `End of stream reached while seeking to frame 135966` | 來源 MKV 在 2.25 GB / 2.75 GB 兩處 EBML 損壞（`ffprobe` 連 `nb_frames` 都沒有） | 複製後先跑 `ffmpeg -c copy -f null -` 容器健檢（1.7 秒抓到），寫進 `corrupt.txt` |
| 秒退、沒產出 | 前置檢查判定「已是無碼」（mosaic 0.0–0.4%） | 記 `precheck-skip` + `no-mosaic.txt`；真要跑就加 `--skip-check` |
| 跑完 0 幀 | 馬賽克太少、或只有「臉」被偵測到（臉永不還原） | 腳本預設不上傳，避免塞一堆重編碼假成品 |
| 成品看起來糊 | 輸出碼率跟來源（約 4 Mbps），把生成的細節壓掉 | `--bitrate 8`（檔案 2×）或 `--quality higher` |
| 首頁看到 `**文字**` 字面 | CommonMark 的 flanking 規則在中文旁邊不成立 | 改寫 `<strong>…</strong>`，並跑 `node tools/notes-qa/check_cjk_bold.js` |

## 誠實話：它的天花板在哪

1. <strong>臉永遠不還原</strong>（工具的設計），日誌會寫 `N face ... left as it is` —— 不要繞。
2. <strong>框內是生成的，不是找回的</strong>。區塊越大越靠運氣；「近乎全畫面」那種區塊最慢也最差。
3. <strong>邊界是最常見的瑕疵</strong>：框剛好切在皮膚紋理上，會有色差或紋理斷裂；調 `--sensitivity` 與 `--threshold` 比調模型有用。
4. <strong>只拿來處理你有權處理的內容</strong> —— 這篇只討論技術與效能，不提供素材。

## 題外話：tensor 解鎖（nv-uefi-unlocker）對這條流水線有用嗎？

RTX 40 系的 tensor 半速鎖被 UEFI 開機前解掉之後，直覺會問：LTX 那七成時間是不是會一起變快？把 kukkiri 的路徑拆開看，答案是<strong>幾乎不會</strong>。

解鎖動的是 <strong>FP16 / BF16 / TF32（搭 FP32 累加）</strong> 的 tensor 指令發射率。同一張 RTX 4090 上 cuBLAS 的配對實測（nv-uefi-unlocker issue #80）：

| 精度路徑 | 解鎖後實際 GEMM 增益 |
|---|---|
| TF32 | 約 2× |
| FP8 / FP16 | 約 1.1–1.3×（BF16 幾乎持平） |
| <strong>INT8 / dp4a / FFMA / FP16 累加</strong> | <strong>完全沒變</strong> |

而 kukkiri 的 LTX 主路徑剛好是 INT8：

- `kukkiri/ltx.py` 的 `Int8Linear.forward`：rows > 16 就走 `torch._int_mm(q, self.weight.t())`，即 INT8→INT32 的 tensor core GEMM；attention 也用 comfy-kitchen 的 int8 kernel。
- 權重檔 `kiyo-ltx-v1-transformer.safetensors` 是 12.45 GB ÷ 48 塊 ≈ 0.26 GB／塊，換算 22B 模型約 0.5 byte／參數 —— 就是 int8。
- 進度條的時間配額（`remaster.py` 的 `STAGED_SPANS`）：detect 0–15%、<strong>ltx 15–85%</strong>、remaster 85–100% → 七成時間在 INT8 上，解鎖對它是 0。

剩下三成是 RF-DETR 偵測與 kiyo BasicVSR++（fp16 TensorRT、卷積為主、吃記憶體頻寬）。就算照最好的 +30% 算，總時間也只少<strong>約 3–7%</strong>，實際大概 2–3%。而且 LTX 每一步還要把 25 塊沒常駐的權重從 RAM 經 PCIe 串流（日誌自己寫 `23 of 48 model blocks on the GPU, the rest streamed from RAM`）—— 那是 PCIe 頻寬，不是 tensor 發射率。

代價倒是很實在：UEFI DXE driver、要關 Secure Boot、USB 開機、<strong>斷電就失效</strong>（每次冷開機要重來一次），無人值守的夜跑沒辦法這樣玩。結論：想更快，先動真實的旋鈕而不是韌體 —— 例如 `KUKKIRI_LTX_RESIDENT_BLOCKS`（預設 23／48，卡片實際只用 16／24 GB，還有約 7 GB 可以多塞幾塊、少串流幾塊）。

（tensor 解鎖本身的完整查核：<a href="/2026/10/25/rtx40-tensor-unlock-fact-check/">RTX 40 系 Tensor 解鎖事實查核</a>。）

## 延伸

- kukkiri（原始碼與說明）：<https://github.com/treehog2/kukkiri>
- 權重：<https://huggingface.co/treehog/kukkiri>（kiyo-v4 452 MB、kiyo-ltx-v1.2 約 29 GB）
- LTX-2（Lightricks）：<https://github.com/Lightricks/LTX-2>
- 官方 IC-LoRA In/Outpainting（mask-conditioned 的局部生成）：`Lightricks/LTX-2.3-22b-IC-LoRA-In-Outpainting`
