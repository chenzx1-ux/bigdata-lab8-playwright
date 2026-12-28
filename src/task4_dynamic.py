# -*- coding: utf-8 -*-
"""任务4：动态 JS 渲染页面爬取 + CSV 保存。

（1）滚动加载：百度图片搜索结果页，滚动前后统计有效大图数量；
（2）增量爬取：ssr1.scrape.center 电影列表，点击 Element UI 分页器翻页，
    每次翻页后等待“首条标题变化”，按电影名称去重，共采集 100 条；
（3）保存为 data/movies.csv（utf-8-sig，Excel 打开不乱码）。
"""
import csv
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
SHOT = BASE / "screenshots"
CSV_PATH = DATA / "movies.csv"
HEADER = ["序号", "电影名称", "类型", "地区", "时长", "上映日期", "评分", "详情链接"]


def count_images(page):
    """只统计实际渲染尺寸 >= 200x150 的图片，忽略图标和 logo。"""
    return page.evaluate(
        """() => Array.from(document.querySelectorAll('img'))
            .filter(i => i.naturalWidth >= 200 && i.naturalHeight >= 150).length"""
    )


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    SHOT.mkdir(parents=True, exist_ok=True)
    movies, seen = [], set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(viewport={"width": 1280, "height": 900})

        # ---------- 1. 滚动加载：百度图片 ----------
        page.goto("https://image.baidu.com/search/index?tn=baiduimage&word=风景",
                  wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3000)
        before = count_images(page)
        for _ in range(3):
            page.mouse.wheel(0, 1500)
            page.wait_for_timeout(2000)
        after = count_images(page)
        print(f"滚动前有效大图：{before}，滚动后：{after}，新增：{after - before}")

        # ---------- 2. 增量爬取：电影列表 ----------
        page.goto("https://ssr1.scrape.center/", wait_until="networkidle", timeout=60000)
        page.wait_for_selector(".el-card h2", timeout=20000)
        page.screenshot(path=str(SHOT / "movies_page.png"))

        page_no = 1
        while True:
            cards = page.locator(".el-card")
            for i in range(cards.count()):
                card = cards.nth(i)
                name = card.locator("h2").inner_text().strip()
                if name in seen:
                    continue
                seen.add(name)

                score = card.locator("p.score").inner_text().strip()
                types = "/".join(
                    t.strip() for t in card.locator(".categories button").all_inner_texts()
                )
                infos = [x.strip() for x in card.locator(".info").all_inner_texts()]
                region = infos[0].split("/")[0].strip() if infos else ""
                duration = infos[0].split("/")[1].strip() if infos and "/" in infos[0] else ""
                release = infos[1].strip() if len(infos) > 1 else ""
                link = card.locator("a.name").get_attribute("href") or ""
                if link.startswith("/"):
                    link = "https://ssr1.scrape.center" + link
                movies.append([len(movies) + 1, name, types, region,
                               duration, release, score, link])

            print(f"第 {page_no} 页解析完成，累计 {len(movies)} 条")

            nxt = page.locator(".el-pagination .btn-next")
            if nxt.count() == 0 or not nxt.is_enabled():
                break
            first_title = page.locator(".el-card h2").first.inner_text().strip()
            nxt.click()
            page.wait_for_function(
                """prev => {
                    const el = document.querySelector('.el-card h2');
                    return el && el.innerText.trim() !== prev;
                }""",
                arg=first_title,
                timeout=15000,
            )
            page.wait_for_timeout(500)
            page_no += 1

        browser.close()

    # ---------- 3. 保存 CSV ----------
    with open(CSV_PATH, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(movies)

    print(f"共采集 {len(movies)} 条电影数据")
    print("CSV 保存至：", CSV_PATH)
    print("-" * 90)
    for row in movies[:5]:
        print(f"{row[0]:<4}{row[1][:36]:<38}{row[2]:<14}{row[3]:<14}{row[6]}")
    print("-" * 90)


if __name__ == "__main__":
    main()
