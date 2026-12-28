# -*- coding: utf-8 -*-
"""任务3：页面交互操作练习。

先用 Playwright 打开本地 form_demo.html，完成：
    输入文本 → 选择下拉项 → 勾选复选框 → 悬停按钮 → 点击提交。
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent.parent
FORM_URL = (BASE / "form_demo.html").as_uri()
SHOT = BASE / "screenshots" / "form_result.png"


def main():
    SHOT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(viewport={"width": 900, "height": 760})
        page.goto(FORM_URL)

        # 输入文本
        page.locator("#username").fill("zhangsan")
        print("输入框值：", page.locator("#username").input_value())

        # 下拉选择（按 label 选择“上海”，页面显示中文，value 是 shanghai）
        page.locator("#city").select_option(label="上海")
        print("下拉选中值：", page.locator("#city").input_value())

        # 复选框
        page.locator("#agreement").check()
        print("复选框状态：", page.locator("#agreement").is_checked())

        # 悬停：比较悬停前后的按钮背景色
        button = page.locator("#submit")
        before = button.evaluate("el => getComputedStyle(el).backgroundColor")
        button.hover()
        page.wait_for_timeout(300)
        after = button.evaluate("el => getComputedStyle(el).backgroundColor")
        print("悬停前按钮背景：", before, "悬停后：", after)

        # 点击提交，并等待结果显示
        button.click()
        page.wait_for_function(
            "() => document.querySelector('#result').innerText.includes('提交成功')",
            timeout=5000,
        )
        print("提交结果：", page.locator("#result").inner_text())

        page.screenshot(path=str(SHOT), full_page=True)
        print("页面截图：", SHOT)
        browser.close()


if __name__ == "__main__":
    main()
