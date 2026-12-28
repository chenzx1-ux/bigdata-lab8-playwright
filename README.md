# 大数据采集与处理 · 实验8 Playwright 综合实践二

Playwright 同步 API 完成元素定位、内容提取、页面交互与动态页面爬取 + CSV 保存。

- 课程：大数据采集与处理
- 班级：软件1242　姓名：陈钟翔
- 环境：Windows 11 + Python 3.14 + Playwright 1.66.1 + Chromium 161.0.8219.4

## 目录结构

```
bigdata-lab8-playwright/
├── README.md
├── requirements.txt
├── form_demo.html              # 任务三：本地表单测试页
├── data/
│   └── movies.csv              # 任务四：100 条电影数据
├── screenshots/                # 运行与页面截图
└── src/
    ├── task1_locator.py        # 任务一：四种定位方式
    ├── task2_extract.py        # 任务二：内容提取
    ├── task3_interaction.py    # 任务三：页面交互
    └── task4_dynamic.py        # 任务四：滚动加载 + 增量爬取 + CSV
```

## 环境准备

```powershell
python -m pip install playwright
python -m playwright install chromium
```

国内下载 Chromium 较慢时，可先设置镜像：

```powershell
$env:PLAYWRIGHT_DOWNLOAD_HOST = "https://npmmirror.com/mirrors/playwright/"
python -m playwright install chromium
```

## 运行

```powershell
cd src
python task1_locator.py
python task2_extract.py
python task3_interaction.py
python task4_dynamic.py
```

## 四个任务与结果

### 任务一：Locator 定位器

以百度首页为例，CSS、XPath、语义化、批量四种方式定位并 count() 验证：

```
CSS 命中（#chat-textarea）： 1
XPath 命中（//*[@id='chat-textarea']）： 1
语义化命中（role=button, name=百度一下）： 1
批量命中（a）： 71
```

> 百度首页已改版：旧 `#kw` 输入框变成 0×0 的隐藏元素，当前可见搜索框是
> `textarea#chat-textarea`，因此 CSS/XPath 都用它；语义化定位仍可用
> `get_by_role("button", name="百度一下")`。

### 任务二：内容提取

```
按钮文本（inner_text）： 百度一下
搜索框 placeholder： <当前热搜词，会变化>
导航文本数量： 21
链接数量： 69
```

`placeholder` 取到的是百度当前热搜词，每次打开可能不同，属于页面动态内容；
`evaluate_all("els => els.map(e => e.href)")` 可一次取出全部链接属性。

### 任务三：页面交互

`form_demo.html` 包含文本框、下拉框、复选框、提交按钮和结果区。脚本执行
`fill → select_option → check → hover → click`，并等待结果出现：

```
输入框值： zhangsan
下拉选中值： shanghai
复选框状态： True
悬停前按钮背景： rgb(59, 130, 246) 悬停后： rgb(37, 99, 235)
提交结果： 提交成功：用户名=zhangsan，城市=上海，已同意协议
```

注意：下拉框显示“上海”，但 `value` 是 `shanghai`，取回的值与看到的文字不同。

### 任务四：动态页面爬取 + CSV

1. 百度图片滚动加载：按图片实际渲染尺寸（`naturalWidth >= 200`、
   `naturalHeight >= 150`）统计有效大图，滚动 3 次后数量明显增加（每次运行略有不同）；
2. 电影列表 `https://ssr1.scrape.center/`：Element UI 分页，每页 10 条，共 10 页；
   以 `.el-card` 为卡片单位（`.el-col-md-4` 只是半列），按标题去重；
3. 点击 `.el-pagination .btn-next` 后等待“首条标题变化”，再解析下一页；
4. 结果保存为 `data/movies.csv`（utf-8-sig），共 **100 条**，字段：
   序号、电影名称、类型、地区、时长、上映日期、评分、详情链接。

## 关键点

- 定位优先用语义化/结构稳定的方式，`count()` 先验证选择器是否命中；
- 元素一直存在但内容是旧的：翻页后要等“首条内容变化”，不能只等元素出现；
- 滚动加载不能依赖会变的 class，用图片尺寸等稳定特征判断；
- 自动等待只覆盖操作前的可操作性，异步更新仍需 `wait_for_function`；
- CSV 用 `utf-8-sig`，Excel 打开中文不乱码。

## 说明

本项目仅用于大数据采集与处理课程实验，请勿用于高频抓取或商业用途。
