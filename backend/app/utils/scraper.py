import httpx
from bs4 import BeautifulSoup
from app.tasks.logger import logger

async def fetch_web_metadata(url:str,timeout:float=6.0,headers:dict={}):
    try:
        # 模拟浏览器请求头
        if not headers:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                "Accept-Encoding": "gzip, deflate, br",
            }
        async with httpx.AsyncClient(timeout=timeout,headers=headers) as client:
            resp = await client.get(url)
            # 返回错误（4**或者5**）则立即抛出异常
            resp.raise_for_status()
            html = resp.text
        # 使用 Python 内置的 html.parser 解析 HTML 字符串，生成可查询的 DOM 树
        soup = BeautifulSoup(html,"html.parser")

        # 通过find方法查找第一个
        title = ""
        title_tag = soup.find("title")
        if title_tag and title_tag.text:
            # title = title_tag.text.strip()[:200]
            title = title_tag.get_text(strip=True)[:200]

        description = None
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            description = str(meta_desc["content"]).strip()[:500]
        
        if description is None:
            meta_desc = soup.find("meta", attrs={"name": "Description"})
            if meta_desc and meta_desc.get("content"):
                description = str(meta_desc["content"]).strip()[:500]

        favicon = None
        link_icon = soup.select_one('link[rel*="icon"]')
        if link_icon and link_icon.get("href"):
            favicon = link_icon["href"]
        logger.info(f"✅ 抓取网页元数据成功: title={title}, description={description}, favicon={favicon}")
        return {"title": title, "description": description, "favicon": favicon}
    except Exception as e:
        logger.error(f"❌ 抓取网页元数据失败: {e}", exc_info=True)
        return {"title": "", "description": None, "favicon": None}
    

"""
BeautifulSoup 是 Python 最流行的 HTML/XML 解析库，它的核心作用是：从网页源码中提取结构化数据。
简单说：把杂乱的 HTML 变成可查询的 Python 对象，让你轻松找到任何标签、属性或文本。

# 创建解析对象
soup = BeautifulSoup(html, "html.parser")
# 或使用 lxml（更快）
soup = BeautifulSoup(html, "lxml")

🔍 核心查找方法

1. .find() — 查找第一个匹配的标签:
# 查找第一个 h1 标签
h1 = soup.find("h1")
print(h1)  # <h1 class="title">Hello World</h1>
# 查找第一个 p 标签
p = soup.find("p")
print(p.text)  # "这是描述"
# 找不到返回 None
none = soup.find("div")
print(none)  # None

2. .find_all() — 查找所有匹配的标签:
# 查找所有 a 标签
links = soup.find_all("a")
for link in links:
    print(link.get("href"))  # https://example.com
# 查找所有 h1 和 h2
headings = soup.find_all(["h1", "h2"])
# 限制数量
first_three = soup.find_all("a", limit=3)

3. .select() / .select_one() — CSS 选择器:
# CSS 类选择器
title = soup.select_one(".title")
# ID 选择器
desc = soup.select_one("#desc")
# 属性选择器
link = soup.select_one('a[href="https://example.com"]')
# 层级选择器
items = soup.select("ul > li")

🎯 按属性查找

使用 attrs 参数:
# 查找 name="description" 的 meta 标签
meta = soup.find("meta", attrs={"name": "description"})
# 查找 class="title" 的标签（注意 class 是关键字）
h1 = soup.find("h1", attrs={"class": "title"})
# 查找 id="main" 的 div
div = soup.find("div", attrs={"id": "main"})
# 查找 data-* 属性
div = soup.find("div", attrs={"data-user-id": "123"})

简写方式(不推荐):
# class（因为 class 是 Python 关键字，用 class_）
h1 = soup.find("h1", class_="title")
# id
div = soup.find("div", id="main")
# name
meta = soup.find("meta", name="description")

📝 提取数据

1. 获取标签内容:
tag = soup.find("h1")
# 方法1：.text（所有文本，包括子标签）
text = tag.text  # "Hello World"
# 方法2：.get_text()（同上）
text = tag.get_text()
# 方法3：.string（只有直接文本，没有子标签）
text = tag.string
# 方法4：.contents（子标签列表）
children = tag.contents

2. 获取属性值:
a = soup.find("a")
# 方法1：.get()（安全，没有返回 None）
href = a.get("href")
# 方法2：字典访问（不安全，没有会报错）
href = a["href"]
# 获取所有属性
attrs = a.attrs  # {"href": "https://example.com"}

3. 获取标签名:
tag = soup.find("h1")
name = tag.name  # "h1"

🔄 遍历和搜索

父子关系:
html = """
# <div id="parent">
#     <p>第一段</p>
#     <p>第二段</p>
#     <span>span</span>
# </div>
"""
soup = BeautifulSoup(html, "html.parser")
div = soup.find("div")
# 子标签
children = div.find_all()  # 所有直接子标签
first_child = div.find("p")  # 第一个 p
# 父标签
parent = first_child.parent  # 返回 div
# 相邻兄弟
next_sibling = first_child.find_next_sibling()  # 下一个兄弟（第二段）
prev_sibling = first_child.find_previous_sibling()  # 上一个兄弟

高级搜索:
# 1. 使用正则表达式
import re
# 查找所有 class 包含 "title" 的标签
tags = soup.find_all(class_=re.compile("title"))
# 查找所有 href 以 "https" 开头的链接
links = soup.find_all("a", href=re.compile(r"^https"))
# 2. 使用函数（自定义过滤）
def has_id_but_no_class(tag):
    return tag.get("id") and not tag.get("class")
tags = soup.find_all(has_id_but_no_class)
# 3. 使用 lambda 表达式
tags = soup.find_all(lambda tag: tag.name in ["h1", "h2"])

🧹 清理和修改

移除标签:
# 移除 script 标签
for script in soup.find_all("script"):
    script.decompose()
# 移除注释
for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
    comment.extract()

获取纯文本:
# 获取所有文本，自动处理空白
text = soup.get_text()
text = soup.get_text(separator=" ", strip=True)

"""