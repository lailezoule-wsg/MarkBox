import httpx
import asyncio
from bs4 import BeautifulSoup

url = "https://www.cnblogs.com/"


async def fetch_async(url:str):
    try:
        # 模拟浏览器请求头
        # headers = {
        #     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        #     "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        #     "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        #     "Accept-Encoding": "gzip, deflate, br, zstd",
        # }
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36 Edg/149.0.0.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
            "Accept-Encoding": "gzip, deflate, br, zstd",
        }
        async with httpx.AsyncClient(timeout=10.0,headers=headers) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            html = resp.text

        soup = BeautifulSoup(html,"html.parser")

        title = ""
        title_tag = soup.find("title")
        if title_tag and title_tag.text:
            title = title_tag.get_text(strip=True)[:200]
        description = None
        desc_tag = soup.find("meta",attrs={"name":"description"})
        if desc_tag and desc_tag.get("content"):
            description = str(desc_tag.get("content")).strip("")[:200]

        print({"title":title,"description":description}) 
    except Exception as e:
        print(f"错误：{str(e)}")

asyncio.run(fetch_async(url))

# dt = {"name":"wangsg","age":18}

# def tt(**kwargs):
#     print(kwargs)

# # tt(**dt)
# from pathlib import Path
# t = "/a/b/c/d.exe"
# t = Path(t)
# print(t.name.split(".",1)[-1])

# print(str(None))