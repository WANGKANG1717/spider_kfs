# -*- coding: utf-8 -*-
# @Date     : 2024-07-11 14:56:44
# @Author   : WANGKANG
# @Blog     : https://wangkang1717.github.io
# @Email    : 1686617586@qq.com
# @Filepath : main.py
# @Brief    : spider for kfs
# Copyright 2024 WANGKANG, All Rights Reserved.

from requests import Session
from WkMysql import WkMysql
from WkMysql.WkMysql import _log
import re
from WkLog import log, INFO
from lxml import etree
from tqdm import tqdm, trange
import time

_log.level = INFO


def run_time(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"函数{func.__name__}运行时间：{end_time - start_time:.2f}秒")
        return result

    return wrapper


HOST = "localhost"
PORT = 3306
USER = "root"
PASSWORD = "123456"
DATABASE = "kfs_dev"
TABLE = "江西省人民政府_spider"
TABLE2 = "江西省人民政府_article_url"
TABLE3 = "江西省人民政府_article_info"

session = Session()
db = WkMysql(HOST, USER, PASSWORD, DATABASE, PORT)
db.set_table(TABLE)
# db.create_table(
#     {
#         "id": "INT PRIMARY KEY AUTO_INCREMENT",
#         "nZtflid": "INT",
#         "vc_bm": "INT",
#         "showsub": "INT",
#         "compaltedate": "INT",
#         "type_name": "VARCHAR(255)",
#         "type_num": "INT",
#     },
#     delete_if_exists=False,
# )

db2 = WkMysql(HOST, USER, PASSWORD, DATABASE, PORT)
db2.set_table(TABLE2)
# db2.create_table(
#     {
#         "id": "INT PRIMARY KEY AUTO_INCREMENT",
#         "url": "VARCHAR(255)",
#         "syh": "VARCHAR(255)",
#         "zt": "VARCHAR(255)",
#         "jg": "VARCHAR(255)",
#         "rq": "VARCHAR(255)",
#         "name": "TEXT",
#         "gjc": "VARCHAR(255)",
#         "pb_time": "VARCHAR(255)",
#     },
#     delete_if_exists=False,
# )

db3 = WkMysql(HOST, USER, PASSWORD, DATABASE, PORT)
db3.set_table(TABLE3)
# db3.create_table(
#     {
#         # result1
#         "id": "INT PRIMARY KEY AUTO_INCREMENT",
#         "title": "TEXT",
#         "Maketime": "VARCHAR(255)",
#         "SiteName": "VARCHAR(255)",
#         "SiteDomain": "VARCHAR(255)",
#         "SiteIDCode": "VARCHAR(255)",
#         "ColumnName": "VARCHAR(255)",
#         "ColumnType": "VARCHAR(255)",
#         "ArticleTitle": "TEXT",
#         "pubdate": "VARCHAR(255)",
#         "pageSize": "VARCHAR(255)",
#         "Author": "VARCHAR(255)",
#         "Description": "TEXT",
#         "Keywords": "VARCHAR(255)",
#         "ContentSource": "VARCHAR(255)",
#         "Url": "VARCHAR(255)",
#         "language": "VARCHAR(255)",
#         #  result2
#         "index_number": "VARCHAR(255)",
#         "department": "VARCHAR(255)",
#         "document_number": "VARCHAR(255)",
#         "category": "VARCHAR(255)",
#         "category2": "VARCHAR(255)",
#         "write_time": "VARCHAR(255)",
#         "effective": "VARCHAR(255)",
#         "content": "LONGTEXT",
#     },
#     delete_if_exists=False,
# )
# exit(0)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0"}

session.headers.update(HEADERS)
# db.create_table()
re_type_info = re.compile(
    pattern=r"onclick=clicknode[(]{1}'(?P<nZtflid>.*?)','(?P<vc_bm>.*?)',(?P<showsub>.*?),'compaltedate:(?P<compaltedate>.*?)'[)]{1};>(?P<type_name>.*?)[(]{1}(?P<type_num>\d+)[)]{1}</a>"
)
re_article_url = re.compile(
    pattern=r"<a href='(?P<url>.*?)' target='_blank'  syh='(?P<syh>.*?)' zt='(?P<zt>.*?)' jg='(?P<jg>.*?)' rq='(?P<rq>.*?)' mc='(?P<name>.*?)'  gjc='(?P<gjc>.*?)' onmouseover.*?</td>\s*?.*?</td>\s*?.*?</td>\s*?.*?color: #333;\">(?P<pb_time>.*?)</td>",
)
re_article_info = re.compile(
    pattern=r"""
        <title>(?P<title>.*?)</title>\s*?
        <meta[ ]name='Maketime'[ ]content='(?P<Maketime>.*?)'>\s*?
        <meta[ ]name="SiteName"[ ]content="(?P<SiteName>.*?)">\s*?
        <meta[ ]name="SiteDomain"[ ]content="(?P<SiteDomain>.*?)">\s*?
        <meta[ ]name="SiteIDCode"[ ]content="(?P<SiteIDCode>.*?)">\s*?
        <meta[ ]name="ColumnName"[ ]content="(?P<ColumnName>.*?)">\s*?
        <meta[ ]name="ColumnType"[ ]content="(?P<ColumnType>.*?)">\s*?
        <meta[ ]name="ArticleTitle"[ ]content="(?P<ArticleTitle>.*?)">\s*?
        <meta[ ]name="pubdate"[ ]content="(?P<pubdate>.*?)"/>\s*?
        <meta[ ]name="pageSize"[ ]content="(?P<pageSize>.*?)"/>\s*?
        <meta[ ]name="Author"[ ]content="(?P<Author>.*?)">\s*?
        <meta[ ]name="Description"[ ]content="(?P<Description>[\w\W]*?)">\s*?
        <meta[ ]name="Keywords"[ ]content="(?P<Keywords>.*?)">\s*?
        <meta[ ]name="ContentSource"[ ]content="(?P<ContentSource>.*?)">\s*?
        <meta[ ]name="Url"[ ]content="(?P<Url>.*?)">\s*?
        <meta[ ]name="language"[ ]content="(?P<language>.*?)">
        """,
    flags=re.X,
)
re_article_info2 = re.compile(pattern=r"<td[\w\W]+?</b>\s*?(.*?)</td>")


def update_type_info(area="014500815", rightframe="subinfo"):
    log.info("update_type_info")
    url = "https://www.jiangxi.gov.cn/module/xxgk/subject_tree.jsp"
    params = {"area": area, "rightframe": rightframe}
    resp = session.get(url, params=params)

    # print(resp.text)
    #  onclick=clicknode('2','02',1,'compaltedate:0');>国民经济管理、国有资产监管(50)</a>")
    data_list = re_type_info.finditer(resp.text)
    len = 0
    for data in data_list:
        len += 1
        item = data.groupdict()
        if db.exists({"type_name": item["type_name"]}):
            db.update({"type_name": item["type_name"]}, item)
        else:
            db.insert_row(item)
    log.info("update_type_info len: {}".format(len))
    log.info("update_type_info end")


def get_article_url(page: int):
    log.info("get_article_url")
    url = "https://www.jiangxi.gov.cn/module/xxgk/subjectinfo.jsp"
    params = {
        "standardXxgk": "0",
        "isAllList": "1",
        "sortfield": "compaltedate:0",
        "fbtime": "",
        "texttype": "0",
        "vc_all": "",
        "vc_filenumber": "",
        "vc_title": "",
        "vc_number": "",
        "currpage": f"{page}",
        "binlay": "",
        "c_issuetime": "",
    }
    data = {
        "infotypeId": "0",
        "jdid": "3",
        "nZtflid": "0",
        "vc_bm": "",
        "divid": "",
        "area": "014500815",
        "sortfield": "compaltedate:0",
        "strSearchUrl": "/module/xxgk/subjectinfo.jsp",
        "isAllList": "0",
        "standardXxgk": "0",
        "vc_all": "",
        "texttype": "0",
    }
    resp = session.post(url, data=data, params=params)
    # print(resp.text)
    data_list = re_article_url.finditer(resp.text)
    len = 0
    for data in data_list:
        len += 1
        item = data.groupdict()
        # print(item)
        if db2.exists({"url": item["url"]}):
            db2.update({"url": item["url"]}, item)
        else:
            db2.insert_row(item)
    # log.info("get_article_url len: {}".format(len))
    log.info("get_article_url end")
    return len


@run_time
def get_all_article_url(skup_exist=True):
    for i in range(1, 100000):
        len = get_article_url(i)
        print(f"本次获取数据数：{len}")
        if len == 0:
            exit(0)


def get_content(html_):
    html = etree.HTML(html_)
    res = html.xpath('//div[@class="bt-article-02"]//p//text()')
    text = "\n".join(res)
    return text


def spider_article_info(url):
    resp = session.get(url)
    # print(resp.text)
    text = resp.text.encode("latin1").decode("utf-8")
    with open("./html.txt", "w", encoding="utf-8") as f:
        f.write(text)

    result = {}

    res = re_article_info.search(text)
    for key in res.groupdict():
        result.update({key: res.groupdict().get(key)})

    res2 = re_article_info2.findall(text)
    if len(res2) >= 8:
        result.update({"index_number": res2[0].strip()})
        result.update({"department": res2[1].strip()})
        result.update({"document_number": res2[2].strip()})
        result.update({"category": res2[3].strip()})
        result.update({"category2": res2[4].strip()})
        result.update({"write_time": res2[5].strip()})
        result.update({"effective": res2[7].strip().replace("<span>", "").replace("</span>", "")})
        # print(result)

    content = get_content(text)
    result.update({"content": content})

    if db3.exists({"Url": result["Url"]}):
        db3.update({"Url": result["Url"]}, result)
    else:
        db3.insert_row(result)


@run_time
def spider_all_article(skip_exist=True):
    data_list = db2.select_all()
    log.info(f"总的数据数为：{len(data_list)}")
    for i in trange(
        len(data_list),
        desc="下载进度",
        leave=True,
        unit="items",
        ncols=100,
        unit_scale=True,
        colour="#00ff00",
    ):
        url = data_list[i].get("url")
        if db3.exists({"Url": url.split("?")[0]}) and skip_exist:
            log.info(f"数据已存在：{url}")
            continue
        spider_article_info(url)


def test():
    with open("./html.txt", "r", encoding="utf-8") as f:
        text = f.read()
    result = {}

    res = re_article_info.search(text)
    for key in res.groupdict():
        result.update({key: res.groupdict().get(key)})


def test_get_content():
    with open("./html.txt", "r", encoding="utf-8") as f:
        text = f.read()
    html = etree.HTML(text)
    res = html.xpath('//div[@class="bt-article-02"]//p//text()')
    # print(res)
    # for line in res:
    #     print(line)
    res_text = "\n".join(res)
    print(res_text)
    with open("./content.txt", "w", encoding="utf-8") as f:
        f.write(res_text)


if __name__ == "__main__":
    # 用来更新分类
    update_type_info()

    url = "http://www.jiangxi.gov.cn/art/2024/4/23/art_4975_4854166.html?xxgkhide=1"
    # 用于批量爬取文章url
    spider_article_info(url)
    # 用于批量爬取文章内容
    spider_all_article(skip_exist=False)
    # test_get_content()
