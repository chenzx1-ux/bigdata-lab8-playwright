# -*- coding: utf-8 -*-
"""任务2：内容提取专项练习。

以百度首页为例，练习：
    inner_text()        提取可见文本
    get_attribute()     提取属性
    all_text_contents() 批量提取文本
    evaluate_all()      在页面内用 JS 批量映射
"""
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://www.baidu.com", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("#chat-textarea", timeout=20000)

        # 1. 文本提取
        button = page.get_by_role("button", name="百度一下")
        print("按钮文本（inner_text）：", button.inner_text())

        # 2. 属性提取
        print("搜索框 placeholder：", page.locator("#chat-textarea").get_attribute("placeholder"))

        # 3. 批量文本提取
        nav_texts = page.locator("#s-top-left a").all_text_contents()
        print("导航文本数量：", len(nav_texts))
        print("导航文本：", nav_texts)

        # 4. evaluate_all 批量取属性
        hrefs = page.locator("a[href]").evaluate_all("els => els.map(e => e.href)")
        print("链接数量：", len(hrefs))
        print("前 3 个链接：", hrefs[:3])

        browser.close()


if __name__ == "__main__":
    main()
