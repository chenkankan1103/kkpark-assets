# kkpark-assets

KKPark 遊戲素材庫(公開 repo)。用途:

1. **jsDelivr CDN 分發** — 網頁端(2D 地圖 / 3D 遊戲)直接從 jsDelivr 抓素材,不經過 GCP VM
2. **VM 部署拉取** — Discord bot 在 VM 上 clone 此 repo 讀本地檔疊圖(公開 repo 免金鑰)

## 目錄結構

```
paperdoll/     # 角色紙娃娃部件(分層)
scenes/        # 場景、地圖、氛圍素材
```

## 部件規格(paperdoll/)

- 檔案:`paperdoll/{部件}/{id}.png`,一部件一檔
- **Sprite sheet**:2 幀橫排 — `stand | walk1`,每幀 **96×96**,全圖 **192×96**,RGBA 透明底
- 錨點:所有部件共用同一坐標系 — 頭心 (48,26)、軀幹 y39-65、腿 y64-93、腳底 y94;疊圖 = 各幀直接 `drawImage(0,0)` 疊上,位移全免
- 圖層順序(下→上):`body → shoes → bottom → top → face → hair → hat → accessory → weapon`
- `body` 為裸身基底(含膚色),必填;其餘可缺,缺層自動跳過
- 檔名沿用楓之谷 ID(佔位素材同),前端 look 物件零改動即可切換渲染器
- 前端疊圖器:`web/kkpark-3d/paperdoll.js`(kkgroup repo)

## 部件清單(現有佔位)

body 12000|face 20005,20023|hair 30120,30133,30162|top 1040014,1040067,1050478,1041115,1040030|bottom 1060096,1060103,1060001,1060075|shoes 1072005,1071015,1073002,1072228|hat 1004964,1002300,1002319|accessory 1022037|weapon 1492000

## jsDelivr 取用格式

```
https://cdn.jsdelivr.net/gh/chenkankan1103/kkpark-assets@<版本>/<路徑>
```

- `@<tag>`(例 `@v1.0.0`)— 永久快取,**正式素材一律綁 tag**,tag 之後不可改內容
- `@main` — 追蹤最新,快取約 12 小時,只供開發期預覽

有 CORS headers(`Access-Control-Allow-Origin: *`),可直接餵 WebGL `CanvasTexture` / Canvas 疊圖,不會汙染 canvas。

## 授權

本 repo 內所有圖像素材版權所有,僅供 KKPark 遊戲本身使用,未授權任何轉載、修改或再利用。
