# 教學網頁產生器

`docs/tutorial/*.html` 是由這裡的 Python 腳本產生的，**不要直接修改 HTML**。

- 每一章的程式碼取自該章完成時的 git commit（`gitsrc.py` 的 `Snap`，用 commit 訊息開頭找 commit），所以教材與 repo 歷史一致。
- 前端 repo `copy-compliance-web` 必須放在本 repo 的旁邊（同一個上層資料夾）。
- `shots/` 是教材用的畫面截圖。

```bash
pip install pillow
python3 tools/tutorial/build.py   # 產生 docs/tutorial/*.html
# Windows：PYTHONUTF8=1 py tools/tutorial/build.py（不設 UTF-8 模式，讀 git 輸出會出現 cp950 解碼錯誤）
```

截圖用 1280×800 視窗拍，`shot()` 會縮成 1100 寬的 JPEG 內嵌。

檔案說明：`course.py` 課程路線、`chapters.py` 第 0～2 章、`ch_api.py` 後端章節、`ch_web.py` 前端章節、`ch_ext.py` 延伸第 20、21 章、`home.py` 課程首頁、`tutsite.py`／`common.py` 版型與樣式。
