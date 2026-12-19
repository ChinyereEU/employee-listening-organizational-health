import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { pagesBase } from "../scripts/pages-base.mjs";
const base = process.env.MERIDIAN_PAGES_TEST === "1" ? pagesBase : "/";
const root = "http://127.0.0.1:" + (process.env.MERIDIAN_TEST_PORT ?? "4173");
const data = JSON.parse(readFileSync("src/generated/overview.json"));
const browser = await chromium.launch({ channel: "chrome" });
try {
  for (const width of [1440, 390, 1024, 768, 320]) {
    const page = await browser.newPage({
      viewport: { width, height: width === 1440 ? 960 : 844 },
      reducedMotion: "reduce",
    });
    page.setDefaultTimeout(3500);
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      const url = new URL(r.url());
      if (
        url.origin !== root ||
        !url.pathname.startsWith(base) ||
        !/^(assets\/[^/]+\.(js|css|woff2|png))?$/.test(
          url.pathname.slice(base.length),
        )
      )
        errors.push(url.href);
    });
    page.on("response", (r) => {
      if (r.status() >= 400) errors.push(r.status() + " " + r.url());
    });
    await page.goto(root + base, { waitUntil: "networkidle" });
    const button = (name) => page.getByRole("button", { name, exact: true });
    const close = async () => {
      await button("Close").click();
      await page.locator("dialog").waitFor({ state: "detached" });
    };
    const assertFits = async () =>
      assert(
        await page.evaluate(
          () =>
            document.documentElement.scrollWidth <= innerWidth &&
            [...document.querySelectorAll("dialog,.panel,.summary")].every(
              (el) => el.scrollWidth <= el.clientWidth + 1,
            ),
        ),
        "overflow at " + width,
      );
    if (base === "/" && (width === 1440 || width === 390))
      await page.screenshot({
        path: "screenshots/" + (width === 1440 ? "desktop" : "mobile") + ".png",
        fullPage: true,
      });
    assert.deepEqual(errors, []);
    const picker = page.locator(width < 768 ? ".mobileMenu" : ".pagePicker");
    await picker.press("Enter");
    assert.equal(await picker.getAttribute("aria-expanded"), "true");
    await page.keyboard.press("Escape");
    assert.equal(await picker.getAttribute("aria-expanded"), "false");
    assert(await picker.evaluate((el) => document.activeElement === el));
    await assertFits();
    assert.equal(await page.locator(".dept").count(), 9);
    assert.equal(await page.locator(".recharts-bar-rectangle").count(), 9);
    for (const i of [0, 1]) {
      const w = data[i];
      await page.locator(".period button").nth(i).click();
      for (const [index, value] of [
        w.total.rate.toFixed(2) + "%",
        w.total.usable.toLocaleString("en-US"),
        w.intent.mean.value.toFixed(2),
        w.intent.favorable.value.toFixed(1) + "%",
      ].entries()) {
        const card = page.locator(".summary button").nth(index);
        assert((await card.innerText()).includes(value));
        await card.click();
        await assertFits();
        await close();
      }
      for (const [mode, key] of [
        ["Mean", "mean"],
        ["Favorable", "favorable"],
      ]) {
        await button(mode).click();
        for (const [j, r] of w.dimensions.entries()) {
          const row = page.locator(".measure").nth(j);
          assert.equal(
            await row.locator("strong").textContent(),
            r[key].value.toFixed(key === "mean" ? 2 : 1) +
              (key === "mean" ? "" : "%"),
          );
          await row.focus();
          assert(await row.locator(".tip").isVisible());
        }
        await button("Show full scale").click();
        await assertFits();
        await button("Zoom to results").click();
        await page.locator(".measure").first().click();
        await assertFits();
        await page.keyboard.press("Escape");
      }
      if (i === 1) {
        await button("Change").click();
        assert.equal(await page.locator(".changes").count(), 6);
        await assertFits();
        for (const [j, r] of w.dimensions.entries()) {
          const v = r.change.mean.value;
          assert.equal(
            await page.locator(".measure strong").nth(j).textContent(),
            (v > 0 ? "+" : "−") + Math.abs(v).toFixed(3),
          );
        }
        if (base === "/" && width === 1440) {
          await page.mouse.move(0, 0);
          await page.evaluate(() => window.scrollTo(0, 0));
          await page.screenshot({
            path: "screenshots/change.png",
            fullPage: true,
          });
        }
      } else assert.equal(await button("Change").count(), 0);
      for (const sort of ["Lowest rate", "Department A–Z", "Highest rate"]) {
        await page.locator("select").selectOption({ label: sort });
        const expected = [...w.departments].sort((a, b) =>
          sort === "Lowest rate"
            ? a.rate - b.rate
            : sort === "Highest rate"
              ? b.rate - a.rate
              : a.label.localeCompare(b.label),
        );
        for (const [j, r] of expected.entries()) {
          const row = page.locator(".dept").nth(j);
          assert.equal(
            await row.locator("span").first().textContent(),
            r.label,
          );
          assert.equal(
            await row.locator("strong").textContent(),
            r.rate.toFixed(1) + "%",
          );
        }
      }
      await page.locator(".dept").first().click();
      await assertFits();
      await close();
      await button("View counts").click();
      assert.equal(await page.locator("tbody tr").count(), 10);
      await assertFits();
      await close();
    }
    for (const title of ["About", "Methodology"]) {
      if (width < 768) await button("Toggle menu").click();
      await button(title).click();
      await assertFits();
      if (title === "About")
        assert(
          (await page.locator("dialog").innerText()).includes(
            "Chinyere E. Ugwuanyi",
          ),
        );
      await close();
    }
    assert.deepEqual(errors, []);
    await page.addScriptTag({ path: "node_modules/axe-core/axe.min.js" });
    for (const key of [
      "overview",
      "experience",
      "trends",
      "retention",
      "feedback",
      "measurement",
      "governance",
    ]) {
      if (key !== "overview") {
        await page
          .locator(width < 768 ? ".mobileMenu" : ".pagePicker")
          .press("Enter");
        await page.locator('nav a[href="#' + key + '"]').press("Enter");
        await page.waitForSelector("main .report");
        await page.waitForTimeout(100);
      }
      assert(
        await page.getByAltText("Meridian Workforce Solutions").isVisible(),
      );
      assert.match(
        await page.locator("main h1 + .context").innerText(),
        /Synthetic survey data/,
      );
      assert.match(
        await page.locator("footer").innerText(),
        /Chinyere E. Ugwuanyi/,
      );
      await page.mouse.move(0, 0);
      await page.evaluate(() => scrollTo(0, 0));
      await assertFits();
      if ([1440, 390].includes(width)) {
        if (base === "/" && key !== "overview")
          await page.screenshot({
            path:
              "screenshots/" + key + (width === 390 ? "-mobile" : "") + ".png",
            fullPage: true,
          });
        const issues = await page.evaluate(async () =>
          (
            await window.axe.run({
              runOnly: {
                type: "tag",
                values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"],
              },
            })
          ).violations.map((x) => [
            x.id,
            x.nodes[0].target,
            x.nodes[0].failureSummary,
          ]),
        );
        assert.deepEqual(issues, []);
      }
      if (key === "experience") {
        await button("Department").click();
        await page.locator(".dimensions button").last().click();
        assert.equal(await page.locator(".rangeData").count(), 9);
        await page.locator(".period button").first().click();
        await page.locator(".period button").last().click();
      }
      if (key === "trends") {
        await button("Favorable").click();
        await button("Show full scale").click();
        assert.equal(await page.locator(".rangeData").count(), 7);
      }
      if (key === "retention") {
        await button("Details").click();
        assert.equal(await page.locator("tbody tr").count(), 14);
      }
      if (key === "feedback") {
        await button("Sentiment").click();
        await button("Challenge").click();
        await page.locator("summary").click();
        await button("Word vectors").click();
        assert.equal(await page.locator("tbody tr").count(), 21);
      }
      if (key === "measurement") {
        await page.locator("select").selectOption({ label: "Belonging" });
        assert.equal(await page.locator(".heat").count(), 24);
        await page.locator(".period button").first().click();
      }
      if (key === "governance") await page.locator("summary").last().click();
      await assertFits();
      console.log(width, key, "checked");
    }

    assert.deepEqual(errors, []);
    if (base !== "/") {
      await page.reload({ waitUntil: "networkidle" });
      await page
        .getByRole("heading", {
          name: "Data privacy & governance",
          exact: true,
        })
        .waitFor();
      assert.deepEqual(errors, []);
    }
    console.log(width, "OK");
    await page.close();
  }
} finally {
  await browser.close();
}
