// HTML を A4 の PDF にする。使い方: node pdf.js <入力.html> <出力.pdf>(Playwright と Chromium が要る)
const path = require("path");
const { chromium } = require("playwright");

async function main() {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + path.resolve(process.argv[2]));
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: process.argv[3], format: "A4", printBackground: true, preferCSSPageSize: true, displayHeaderFooter: true, tagged: true, outline: true,
    margin: { top: "17mm", bottom: "17mm", left: "18mm", right: "18mm" }, headerTemplate: "<span></span>",
    footerTemplate: '<div style="width:100%;font-family:Noto Sans CJK JP;font-size:7.5px;color:#666;padding:0 18mm;display:flex;justify-content:space-between"><span>「信頼の運搬の理論」の検証報告</span><span class="pageNumber"></span></div>',
  });
  await browser.close();
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
