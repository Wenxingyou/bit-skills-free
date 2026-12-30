const puppeteer = require('puppeteer-core');
const fs = require('fs');

const CHROME = process.env.CHROME_PATH || process.env.WECHAT_CHROME || '';
if (!CHROME) { console.error('Chrome path not set. Set CHROME_PATH or WECHAT_CHROME env var.'); process.exit(2); }
const queries = process.argv.slice(2);

(async () => {
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-blink-features=AutomationControlled',
      '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36'
    ]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1366, height: 900 });

  for (const q of queries) {
    try {
      const url = 'https://weixin.sogou.com/weixin?type=2&query=' + encodeURIComponent(q);
      await page.goto(url, { waitUntil: 'networkidle2', timeout: 45000 });
      const body = await page.evaluate(() => document.body.innerText.slice(0, 400));
      if (/验证|antispider|请输入验证码/.test(body)) {
        console.log('[BLOCKED] ' + q);
        continue;
      }
      const items = await page.evaluate(() => {
        const out = [];
        document.querySelectorAll('.news-list li').forEach(li => {
          const a = li.querySelector('h3 a');
          const s = li.querySelector('.txt-info');
          const sp = li.querySelector('.s-p .account');
          const t = li.querySelector('.s-p .s2');
          if (a) {
            out.push({
              title: a.innerText.trim(),
              url: a.href,
              summary: s ? s.innerText.trim().replace(/\s+/g, ' ') : '',
              source: sp ? sp.innerText.trim() : '',
              date: t ? t.innerText.trim() : ''
            });
          }
        });
        return out;
      });
      console.log('');
      console.log('===== [' + q + '] ' + items.length + ' 条 =====');
      items.slice(0, 12).forEach((it, i) => {
        console.log((i + 1) + '. [' + it.source + '] ' + it.date);
        console.log('   ' + it.title);
        console.log('   ' + it.summary.slice(0, 190));
        console.log('   ' + it.url);
        console.log('');
      });
      const fn = 'wx_' + q.replace(/[^\w\u4e00-\u9fff]/g, '_').slice(0, 30) + '.json';
      fs.writeFileSync(fn, JSON.stringify(items, null, 1), 'utf-8');
      await new Promise(r => setTimeout(r, 2500));
    } catch (e) {
      console.log('[ERR] ' + q + ': ' + e.message.slice(0, 120));
    }
  }
  await browser.close();
})();
