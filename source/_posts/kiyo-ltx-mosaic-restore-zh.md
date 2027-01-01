---
title: kiyo-ltx 馬賽克還原：從安裝到批次的 26 條實測（RTX 4090）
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
  - VR
index_img: /img/covers/kiyo-ltx-mosaic-restore-zh.png
banner_img: /img/covers/kiyo-ltx-mosaic-restore-zh.png
---

> 一句話：<strong>馬賽克不是被「還原」，是被「重新畫出來」</strong>。<br />
> 這篇把一條 2 小時的 1080p 影片，從安裝、設定到批次執行的整套路徑寫完：累計實測 26 條片、53.5 小時影片、加權平均 1.02× 片長。<br />
> 最有用的一條定律：<strong>覆蓋率每多 10 個百分點，耗時倍數就多約 0.4×</strong>，以及七個會讓你白跑好幾小時的坑。<br />
> VR180 立體片另開一節：8K 的倍數是<strong>片長 × 5.6</strong>、一個只在 10-bit HEVC 才會中的崩潰，以及怎樣用前置檢查先把片篩過一遍。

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

## 實測：26 條片、53.5 小時

同一個模型、同一張 RTX 4090，26 條片由 98 分鐘到 169 分鐘長；單條實際運算 63 分鐘到 297 分鐘：

<!-- FIGURE -->
<figure style="margin:20px 0;padding:14px 12px;background:#0d1117;border:1px solid #222b36;border-radius:12px;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 610" role="img" aria-label="圖 3：26 條影片的耗時倍數（實際運算時間除以片長），按倍數排序 (fig3)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="608.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">26 條實測：耗時 ÷ 片長（按倍數排序）</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">藍＝預設參數（LtxMinSize 9、同碼率）；青＝LtxMinSize 20、Bitrate 8。粉線是 1.0×</text>
<text x="48" y="122" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-096</text>
<text x="168" y="122" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.6 分</text>
<rect x="236.0" y="110" width="55.1" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="121" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.53×</text>
<text x="48" y="139" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-742</text>
<text x="168" y="139" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">120.0 分</text>
<rect x="236.0" y="127" width="63.9" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="138" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.61×</text>
<text x="48" y="156" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDV-040</text>
<text x="168" y="156" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">119.5 分</text>
<rect x="236.0" y="144" width="72.9" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="155" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.70×</text>
<text x="48" y="173" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-560-C</text>
<text x="168" y="173" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">119.5 分</text>
<rect x="236.0" y="161" width="73.8" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="172" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.71×</text>
<text x="48" y="190" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-730</text>
<text x="168" y="190" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">120.8 分</text>
<rect x="236.0" y="178" width="75.9" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="189" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.73×</text>
<text x="48" y="207" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-670</text>
<text x="168" y="207" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">159.1 分</text>
<rect x="236.0" y="195" width="76.2" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="206" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.73×</text>
<text x="48" y="224" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-645</text>
<text x="168" y="224" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">169.2 分</text>
<rect x="236.0" y="212" width="77.5" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="223" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.74×</text>
<text x="48" y="241" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIMK-055</text>
<text x="168" y="241" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.8 分</text>
<rect x="236.0" y="229" width="77.7" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="240" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.74×</text>
<text x="48" y="258" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-560</text>
<text x="168" y="258" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">119.5 分</text>
<rect x="236.0" y="246" width="79.2" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="257" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.76×</text>
<text x="48" y="275" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-047</text>
<text x="168" y="275" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.0 分</text>
<rect x="236.0" y="263" width="87.3" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="274" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.83×</text>
<text x="48" y="292" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-102</text>
<text x="168" y="292" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.5 分</text>
<rect x="236.0" y="280" width="92.3" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="291" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.88×</text>
<text x="48" y="309" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEK-077</text>
<text x="168" y="309" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.4 分</text>
<rect x="236.0" y="297" width="98.8" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="308" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.94×</text>
<text x="48" y="326" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-064</text>
<text x="168" y="326" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">117.7 分</text>
<rect x="236.0" y="314" width="102.9" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="325" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.98×</text>
<text x="48" y="343" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-369</text>
<text x="168" y="343" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">167.6 分</text>
<rect x="236.0" y="331" width="104.0" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.5" y="342" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.99×</text>
<text x="48" y="360" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-837</text>
<text x="168" y="360" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">121.2 分</text>
<rect x="236.0" y="348" width="104.6" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="346.6" y="359" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.00×</text>
<text x="48" y="377" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">SNIS-956</text>
<text x="168" y="377" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">119.9 分</text>
<rect x="236.0" y="365" width="109.7" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="351.7" y="376" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.05×</text>
<text x="48" y="394" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">MIDE-719</text>
<text x="168" y="394" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.0 分</text>
<rect x="236.0" y="382" width="109.7" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="351.7" y="393" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.05×</text>
<text x="48" y="411" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-062</text>
<text x="168" y="411" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">118.7 分</text>
<rect x="236.0" y="399" width="114.2" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="356.2" y="410" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.09×</text>
<text x="48" y="428" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-3</text>
<text x="168" y="428" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">131.2 分</text>
<rect x="236.0" y="416" width="118.3" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="360.3" y="427" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.13×</text>
<text x="48" y="445" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">SSNI-070</text>
<text x="168" y="445" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">117.8 分</text>
<rect x="236.0" y="433" width="122.6" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="364.6" y="444" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.17×</text>
<text x="48" y="462" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">TEAM-063</text>
<text x="168" y="462" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">116.5 分</text>
<rect x="236.0" y="450" width="126.2" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="368.2" y="461" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.21×</text>
<text x="48" y="479" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">VEMA-126</text>
<text x="168" y="479" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">98.0 分</text>
<rect x="236.0" y="467" width="132.7" height="13" rx="3" fill="#58a6ff" stroke="#58a6ff" stroke-width="0"/>
<text x="374.7" y="478" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.27×</text>
<text x="48" y="496" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">SSNI-093</text>
<text x="168" y="496" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">117.3 分</text>
<rect x="236.0" y="484" width="135.2" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="377.2" y="495" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.29×</text>
<text x="48" y="513" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-2</text>
<text x="168" y="513" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">108.8 分</text>
<rect x="236.0" y="501" width="178.8" height="13" rx="3" fill="#58a6ff" stroke="#58a6ff" stroke-width="0"/>
<text x="420.8" y="512" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.71×</text>
<text x="48" y="530" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-4</text>
<text x="168" y="530" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">106.0 分</text>
<rect x="236.0" y="518" width="182.5" height="13" rx="3" fill="#58a6ff" stroke="#58a6ff" stroke-width="0"/>
<text x="424.5" y="529" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.75×</text>
<text x="48" y="547" font-size="11.5" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">OFJE-174-5</text>
<text x="168" y="547" font-size="10.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">134.0 分</text>
<rect x="236.0" y="535" width="231.9" height="13" rx="3" fill="#2dd4bf" stroke="#2dd4bf" stroke-width="0"/>
<text x="473.9" y="546" font-size="11" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2.22×</text>
<path d="M 340.5454545454545 112 L 340.5454545454545 552" fill="none" stroke="#f472b6" stroke-width="1.4"/>
<text x="345.5454545454545" y="103" font-size="11" fill="#f472b6" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.0×</text>
<circle cx="55" cy="578" r="7" fill="#58a6ff"/>
<text x="70" y="582" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">預設：LtxMinSize 9、同碼率</text>
<circle cx="385" cy="578" r="7" fill="#2dd4bf"/>
<text x="400" y="582" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LtxMinSize 20、Bitrate 8</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 3：26 條片按耗時倍數排序，由 0.53× 到 2.22×；全期加權平均 1.02×、中位數 0.99×。藍點三條是 12/18 的預設參數，其餘是 LtxMinSize 20、Bitrate 8。</figcaption>
</figure>
<!-- /FIGURE -->

| 片 | 片長 | 耗時 | 倍數 | 覆蓋率 | 輸出 | 參數 |
|---|---|---|---|---|---|---|
| VEMA-126 | 98.0 分 | 7,459 s | 1.27× | 53% | 2.99 GB | 預設 |
| OFJE-174-4 | 106.0 分 | 11,106 s | 1.75× | 67% | 3.19 GB | 預設 |
| OFJE-174-2 | 108.8 分 | 11,161 s | 1.71× | 70% | 3.29 GB | 預設 |
| TEAM-062 | 118.7 分 | 7,776 s | 1.09× | 52% | 6.82 GB | 20 / 8 |
| OFJE-174-3 | 131.2 分 | 8,916 s | 1.13× | — | 7.50 GB | 20 / 8 |
| OFJE-174-5 | 134.0 分 | 17,832 s | 2.22× | 73% | 7.66 GB | 20 / 8 |
| TEAM-064 | 117.7 分 | 6,948 s | 0.98× | 55% | 6.68 GB | 20 / 8 |
| SSNI-070 | 117.8 分 | 8,285 s | 1.17× | 59% | 6.73 GB | 20 / 8 |
| TEAM-063 | 116.5 分 | 8,442 s | 1.21× | 52% | 6.72 GB | 20 / 8 |
| SSNI-093 | 117.3 分 | 9,097 s | 1.29× | 54% | 6.76 GB | 20 / 8 |
| SNIS-956 | 119.9 分 | 7,542 s | 1.05× | 48% | 6.85 GB | 20 / 8 |
| TEAM-102 | 118.5 分 | 6,278 s | 0.88× | 47% | 6.81 GB | 20 / 8 |
| TEAM-096 | 118.6 分 | 3,754 s | 0.53× | 52% | 6.80 GB | 20 / 8 |
| TEAM-047 | 118.0 分 | 5,917 s | 0.83× | 48% | 6.81 GB | 20 / 8 |
| MIDE-670 | 159.1 分 | 6,960 s | 0.73× | 52% | 9.08 GB | 20 / 8 |
| MIDE-560-C | 119.5 分 | 5,064 s | 0.71× | 46% | 6.77 GB | 20 / 8 |
| MIDE-742 | 120.0 分 | 4,398 s | 0.61× | 38% | 6.89 GB | 20 / 8 |
| MIDE-719 | 118.0 分 | 7,424 s | 1.05× | 59% | 6.81 GB | 20 / 8 |
| MIMK-055 | 118.8 分 | 5,295 s | 0.74× | 39% | 6.82 GB | 20 / 8 |
| MIDE-369 | 167.6 分 | 10,000 s | 0.99× | 55% | 9.50 GB | 20 / 8 |
| TEK-077 | 118.4 分 | 6,718 s | 0.94× | 47% | 6.82 GB | 20 / 8 |
| MIDE-645 | 169.2 分 | 7,522 s | 0.74× | 41% | 9.69 GB | 20 / 8 |
| MIDV-040 | 119.5 分 | 4,999 s | 0.70× | 50% | 6.89 GB | 20 / 8 |
| MIDE-560 | 119.5 分 | 5,435 s | 0.76× | 46% | 6.89 GB | 20 / 8 |
| MIDE-730 | 120.8 分 | 5,265 s | 0.73× | 41% | 6.96 GB | 20 / 8 |
| MIDE-837 | 121.2 分 | 7,280 s | 1.00× | 54% | 6.99 GB | 20 / 8 |

合計 **26 條片、53.5 小時影片（3,212 分鐘）、實際運算 54.7 小時**（牆鐘 56.0 小時），
加權平均 **1.02×**、中位數 **0.99×**。

首批 7 條（12/18–12/19）加權 **1.46×**、中位數 **1.27×**；12/20 之後的 19 條降到加權 **0.87×**、中位數 **0.83×**。
同期間共跑了 52 次（含 12/18 的 40 秒 smoke test）：27 次成功、12 次 failed、9 次 precheck-skip、2 次 no-mosaic、2 次 corrupt-source。
（2026-12-22 更新：補入 12/20–12/22 再跑的 19 條。）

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
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 470" role="img" aria-label="圖 4：馬賽克覆蓋率與耗時倍數的關係（25 條有覆蓋率紀錄） (fig4)" style="width:100%;height:auto;display:block">
<rect x="0.75" y="0.75" width="978.5" height="468.5" rx="16" fill="#0d1117" stroke="#222b36" stroke-width="1.5"/>
<text x="48" y="52" font-size="25" fill="#e6edf3" font-weight="700" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">覆蓋率決定時間（25 條；灰線＝線性擬合）</text>
<text x="48" y="82" font-size="14.5" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">橫軸：還原幀數 ÷ 總幀數；縱軸：實際耗時 ÷ 片長</text>
<path d="M 110.0 400.0 L 110.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="110.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">35%</text>
<path d="M 200.0 400.0 L 200.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="200.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">40%</text>
<path d="M 290.0 400.0 L 290.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="290.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">45%</text>
<path d="M 380.0 400.0 L 380.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="380.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">50%</text>
<path d="M 470.0 400.0 L 470.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="470.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">55%</text>
<path d="M 560.0 400.0 L 560.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="560.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">60%</text>
<path d="M 650.0 400.0 L 650.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="650.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">65%</text>
<path d="M 740.0 400.0 L 740.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="740.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">70%</text>
<path d="M 830.0 400.0 L 830.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="830.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">75%</text>
<path d="M 920.0 400.0 L 920.0 130.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="920.0" y="420.0" font-size="11.5" fill="#8b949e" text-anchor="middle" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">80%</text>
<path d="M 110.0 386.5 L 920.0 386.5" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="98.0" y="390.5" font-size="11.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">0.5×</text>
<path d="M 110.0 319.0 L 920.0 319.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="98.0" y="323.0" font-size="11.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1×</text>
<path d="M 110.0 251.5 L 920.0 251.5" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="98.0" y="255.5" font-size="11.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.5×</text>
<path d="M 110.0 184.0 L 920.0 184.0" fill="none" stroke="#1e2530" stroke-width="1"/>
<text x="98.0" y="188.0" font-size="11.5" fill="#8b949e" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">2×</text>
<path d="M 110.0 400.0 L 920.0 400.0" fill="none" stroke="#30363d" stroke-width="1.5"/>
<path d="M 110.0 400.0 L 110.0 130.0" fill="none" stroke="#30363d" stroke-width="1.5"/>
<path d="M 110.0 319.0 L 920.0 319.0" fill="none" stroke="#f472b6" stroke-width="1.2"/>
<text x="916.0" y="313.0" font-size="11" fill="#f472b6" font-weight="700" text-anchor="end" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">1.0×</text>
<path d="M 164.0 386.90500000000003 L 830.0 197.09499999999997" fill="none" stroke="#7d8590" stroke-width="1.4"/>
<circle cx="740.0" cy="223.2" r="6.5" fill="#58a6ff" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="740.0" y="242.2" font-size="11.5" fill="#e6edf3" text-anchor="middle" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" paint-order="stroke" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-2</text>
<circle cx="686.0" cy="218.3" r="6.5" fill="#58a6ff" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="675.0" y="222.3" font-size="11.5" fill="#e6edf3" text-anchor="end" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" paint-order="stroke" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-4</text>
<circle cx="434.0" cy="282.7" r="6.5" fill="#58a6ff" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="420.0" y="274.7" font-size="11.5" fill="#e6edf3" text-anchor="end" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" paint-order="stroke" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">VEMA-126</text>
<circle cx="794.0" cy="154.6" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="783.0" y="158.6" font-size="11.5" fill="#e6edf3" text-anchor="end" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" paint-order="stroke" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">OFJE-174-5</text>
<circle cx="416.0" cy="306.6" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="470.0" cy="321.2" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="338.6" cy="312.4" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="545.6" cy="295.6" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="461.0" cy="279.4" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="347.6" cy="341.3" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="410.6" cy="291.1" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="412.4" cy="382.9" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<text x="401.4" y="386.9" font-size="11.5" fill="#e6edf3" text-anchor="end" stroke="#0d1117" stroke-width="4" stroke-linejoin="round" paint-order="stroke" font-family="'Segoe UI','Microsoft JhengHei',sans-serif">TEAM-096</text>
<circle cx="329.6" cy="334.8" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="470.0" cy="319.7" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="309.8" cy="358.7" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="219.8" cy="354.0" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="423.2" cy="355.6" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="545.6" cy="312.4" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="160.4" cy="371.5" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="183.8" cy="353.7" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="318.8" cy="326.4" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="311.6" cy="351.7" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="218.0" cy="356.0" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="450.2" cy="318.9" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="374.6" cy="359.9" r="6.5" fill="#2dd4bf" fill-opacity="0.9" stroke="#0d1117" stroke-width="1.5"/>
<circle cx="117" cy="448" r="7" fill="#58a6ff"/>
<text x="132" y="452" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">預設：LtxMinSize 9、同碼率</text>
<circle cx="447" cy="448" r="7" fill="#2dd4bf"/>
<text x="462" y="452" font-size="13" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">LtxMinSize 20、Bitrate 8</text>
<text x="640" y="106" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">最高：覆蓋率 73% → 2.22×</text>
<text x="640" y="122" font-size="12" fill="#8b949e" font-family="'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif">最低：覆蓋率 51.8% → 0.53×</text>
</svg>
<figcaption style="font-size:13.5px;color:#9aa7b4;margin-top:10px;line-height:1.65;text-align:left">圖 4：橫軸是馬賽克覆蓋率（還原幀 ÷ 總幀數），縱軸是耗時倍數（25 條有覆蓋率紀錄）。覆蓋率愈高、倍數愈大；三條藍點是 12/18 的預設參數，其餘是 LtxMinSize 20、Bitrate 8。</figcaption>
</figure>
<!-- /FIGURE -->

把 25 條有覆蓋率紀錄的片畫出來，關係仍然清楚（線性擬合 r ≈ 0.86）：

- 覆蓋率 38–47% → **0.61–0.94×**（中位 0.74×）
- 覆蓋率 47–57% → **0.53–1.29×**（中位 0.99×）
- 覆蓋率 57–63% → **1.05–1.17×**
- 覆蓋率 67–73% → **1.71–2.22×**（三條都是 12/18 預設參數的片）

粗估公式：`倍數 ≈ 1 + 4 ×（覆蓋率 − 0.5）` —— 覆蓋率 50% 約 1.0×、70% 約 1.8×。
排程時直接用 **片長 × 1.2** 當中位估計（全期加權 1.02×、後期 19 條 0.87×），高覆蓋率的片抓到 2.2×；一晚 8 小時大約 3–4 條。

三個實際調得動的旋鈕：

1. <strong>`--ltx-min-size 20`</strong>：20% 以下的框退回 BasicVSR。三條預設參數的片（覆蓋率 53–70%）是 1.27–1.75×；
   之後 19 條（覆蓋率 38–59%）落在 0.53–1.29×，但覆蓋率一高（73%）仍然慢（2.22×）—— 大塊本來就還是交給 LTX。代價是小面積的品質退成「還可以」。
2. <strong>`--bitrate 8`</strong>：來源只有 4 Mbps，預設輸出跟來源同碼率 → 剛生成的細節再被壓糊一次。
   拉高碼率檔案約 2×；不追求就保持 `--quality same`。
3. <strong>`--ltx-strength 0.7–0.85`</strong>：大區塊會「發明」細節或變形時往下調，但太低會殘留塊狀。

## VR180 立體片：倍數 5.6×、一個 10-bit 崩潰、一個篩片辦法

VR 片是另一條路：畫面是左右兩個方形眼（180° side-by-side，一定 2:1），每隻眼各自打格、各自偵測。kukkiri 用 `--vr sbs`：

```powershell
kukkiri restore SIVR-505-1.mp4 -o SIVR-505-1.LTX.mp4 --model kiyo-ltx-v1.2 ^
  --sensitivity high --vr sbs --ltx-strength 1.0 --ltx-min-size 9
```

| VR 專屬 | 內容 |
|---|---|
| 版面 | 2:1 左右眼：4096×2048（4K）、8192×4096（8K）、7680×3840 |
| 偵測 | 另用一個 VR detector（`kiyo-vr-v1`，首次下載約 210 MB 到 `weights\vr`），兩隻眼分開搜、還原框不跨眼 |
| 魚眼打格 | 有些片商先在魚眼影像上打格（格仔向每隻眼底部彎成扇形）→ 加 `--vr-lens fisheye`；其餘用預設 `equirect` |
| 硬件 | `--vr` 的 kiyo-ltx 要 <strong>16 GB VRAM</strong>（v0.19.9 之前是 32 GB）；4K 以上畫面改放系統 RAM：6K 多約 7 GB、8K 多約 14 GB |
| 幀率 | 來源 59.94 fps → 預設輸出 29.97 fps（`--keep-fps` 保留，耗時約 2×） |
| 輸出 | 任一邊大於 4096 會自動轉 HEVC；VR 忽略 `--max-1080p`，碼率上限 80 Mbit/s |
| 臉 | 一樣不還原：SIVR-505 兩段各留 4 個、5 個 face mosaic |

### 實測：8K VR 兩段、4,192 秒片長 → 23,536 秒

| | SIVR-505-1 | SIVR-505-2 |
|---|---|---|
| 規格 | 8192×4096、hevc 10-bit、1,195 s | 8192×4096、hevc 10-bit、2,997 s |
| 前置檢查 | mosaic 53.4%、uncensored 0.0% | mosaic 65.0%、uncensored 0.2% |
| 還原幀 | 19,870 / 35,819（55%） | 68,719 / 89,831（76%） |
| 耗時 | 5,992 s（1.7×） | 17,544 s（5.9×） |
| 成品 | 5.54 GB、39.8 Mbps | 13.56 GB、38.9 Mbps |

- 8K VR 的倍數是 <strong>片長 × 5.6</strong>（23,536 ÷ 4,192）——同一張卡做 1080p 是 1.02×，慢五倍多。
- 還原速率：8K VR 約 <strong>3.9 還原幀/秒</strong>；4K VR 樣本（4096×2048、715 幀 / 152 s）4.7 幀/秒 → 解析度只差約兩成，真正決定時間的是覆蓋率（跟一般片同一條定律）。
- 排程上：一條 8K VR 一小時片大約要一晚（5.6× 片長），4K VR 17 分鐘一段約 15 分鐘；一晚一條就好。

### 三個 VR 才遇到的坑

| 現象 | 原因 | 修法 |
|---|---|---|
| 8K 片一開跑就 `ValueError: given array strides not a multiple of the element byte size` | 來源是 <strong>hevc yuv420p10le</strong>；NVDEC 對 10-bit 回傳 uint16（typestr `u2`）RGB，strides 是「元素」單位（`[24576, 3, 1]`），`torch.as_tensor` 當成 byte → 每維 ×3 對 uint16 不合法。4K h264 yuv420p 沒這問題 | `video_io_gpu.py::_frame_to_tensor` 加 6 行：typestr 是 `u2` 時 stride×2、再取高位 byte（16 位值 = 8 位值 × 257；實測 max 22371 ≈ 87×257，對 ffmpeg 8-bit 平均差 2.63）。注意 torch 不支援 uint16 的 `>>`（`"rshift_cuda" not implemented for 'UInt16'`），所以用 view 成 uint8 取高位，不要移位 |
| VR kiyo-ltx 開不起來或一跑就 OOM | 同一張卡的 ComfyUI 常駐模型吃 22.8 GB VRAM（只剩 1.8 GB，而 VR 要 16 GB） | 不用殺 server：`POST http://127.0.0.1:8188/free`，body `{"unload_models":true,"free_memory":true}`，即時卸載（used 由 22.3 GB 掉回 1.9 GB） |
| 想整批跑，但 953 小時跑不完 | 646 個標題、8,948 GB，全跑要幾千 GPU 小時；而且不是每個都有東西可還原 | 先用 kukkiri 自己的 keyframe gate 篩：`kukkiri.gate.scan_keyframes(path, detector_checkpoint(weights))` 一條 8K 約 73–94 秒（還原同一條要 4.9 小時），回傳 `mosaic_frac` / `restorable`。實測四條：72.3%、68.4%、26.0%、23.3% 可還原，16.6% 被判 already remastered 直接跳過 |

順手記一下這個 VR 庫的體檢結果（`ffprobe` 掃 1,755 個檔）：8K 佔 698 小時（73%）、4K 183 小時、其餘零碎；
48 個檔是 <strong>vp9</strong>（18 個標題，未驗能不能走 NVDEC 這條）、8 個標題（18 個檔）根本不是 2:1（包括 1920×1080、2160×2160、直式 2160×3840）——
先剔除再跑，否則 `--vr sbs` 只會白等。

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
