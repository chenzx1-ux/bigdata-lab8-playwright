# -*- coding: utf-8 -*-
"""任务1：Locator 定位器专项练习。

以百度首页为例，分别用 CSS 选择器、XPath、语义化定位、多元素批量定位
四种方式定位页面元素，并用 count() 验证命中数量。
"""
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://www.baidu.com", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("#chat-textarea", timeout=20000)

        # 1. CSS 选择器
        kw_css = page.locator("#chat-textarea")
        print("CSS 命中（#chat-textarea）：", kw_css.count())

        # 2. XPath
        kw_xpath = page.locator("xpath=//*[@id='chat-textarea']")
        print("XPath 命中（//*[@id='chat-textarea']）：", kw_xpath.count())

        # 3. 语义化定位：按角色 + 可访问名称
        btn = page.get_by_role("button", name="百度一下")
        print("语义化命中（role=button, name=百度一下）：", btn.count())

        # 4. 多元素批量定位
        links = page.locator("a")
        print("批量命中（a）：", links.count())
        print("前 5 个链接文本：", links.all_text_contents()[:5])

        browser.close()


if __name__ == "__main__":
    main()
