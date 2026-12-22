# 出勤系統網頁原始碼

- `index.src.html`：網頁原始碼，要改功能改這個檔。
- `build.py`：把原始碼打包成舊 iPhone 也能開的 `index.html`（需要 Node.js，會用 npx 下載 esbuild）：

  ```
  python3 src/build.py src/index.src.html index.html
  ```

- 上一層的 `config.js` 放 LIFF ID 和 Apps Script 網址，平常不用動。
- 改版時，`index.src.html` 裡的 `VERSION`、`NEED_API` 要跟 Apps Script 的 `VERSION` 一起改成新日期。
