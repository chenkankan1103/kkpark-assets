# kkpark-assets

KKPark 遊戲素材庫(公開 repo)。用途:

1. **jsDelivr CDN 分發** — 網頁端(2D 地圖 / 3D 遊戲)直接從 jsDelivr 抓素材,不經過 GCP VM
2. **VM 部署拉取** — Discord bot 在 VM 上 clone 此 repo 讀本地檔疊圖(公開 repo 免金鑰)

## 目錄結構

```
paperdoll/     # 角色紙娃娃 sprite(分層部件,男/女分冊)
scenes/        # 場景、地圖、氛圍素材
```

## jsDelivr 取用格式

```
https://cdn.jsdelivr.net/gh/chenkankan1103/kkpark-assets@<版本>/<路徑>
```

- `@<tag>`(例 `@v1.0.0`)— 永久快取,**正式素材一律綁 tag**,tag 之後不可改內容
- `@main` — 追蹤最新,快取約 12 小時,只供開發期預覽

有 CORS headers(`Access-Control-Allow-Origin: *`),可直接餵 WebGL `CanvasTexture` / Canvas 疊圖,不會汙染 canvas。

## 授權

本 repo 內所有圖像素材版權所有,僅供 KKPark 遊戲本身使用,未授權任何轉載、修改或再利用。
