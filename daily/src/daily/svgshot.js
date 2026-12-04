const { chromium } = require("playwright");

async function main() {
  const jobs = JSON.parse(require("fs").readFileSync(0, "utf8"));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2 });
  let current = "";
  for (const job of jobs) {
    if (current !== job.page) {
      await page.goto(job.page, { waitUntil: "networkidle", timeout: 90000 });
      current = job.page;
    }
    const element = await page.$(`[id="${job.id}"]`);
    if (!element) {
      console.error(`missing ${job.id} on ${job.page}`);
      continue;
    }
    await element.scrollIntoViewIfNeeded();
    await element.screenshot({ path: job.out });
  }
  await browser.close();
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
