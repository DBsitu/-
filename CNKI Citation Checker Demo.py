import re
import json
from DrissionPage import WebPage, ChromiumOptions
import time


def parse_reference(content):
    # 正则表达式模式
    author_pattern = r"([\u4e00-\u9fa5,]+)\."  # 匹配作者
    title_pattern = r"\.(.+?)(?=\[J|\[N|\[OL|\])"  # 匹配标题，假设标题后面是 [J] 或 [N] 等
    journal_pattern = r"\[J[\/OL]*\]\.(.+?),(\d{4})"  # 匹配期刊和年份
    issue_pattern = r"\((\d{2}(?:\(.+\))?)\):"  # 匹配期号
    pages_pattern = r":(\d+-\d+)(?:\+\d+-\d+)?"  # 只匹配第一个页码范围

    ref_dict = {}

    # 提取作者
    authors = re.search(author_pattern, content)
    ref_dict["authors"] = authors.group(1) if authors else None

    # 提取标题
    title = re.search(title_pattern, content)
    ref_dict["title"] = title.group(1).strip() if title else None

    # 提取期刊和年份
    journal_year = re.search(journal_pattern, content)
    if journal_year:
        ref_dict["journal"] = journal_year.group(1)
        ref_dict["year"] = journal_year.group(2)

    # 提取期号
    issue = re.search(issue_pattern, content)
    ref_dict["issue"] = issue.group(1) if issue else None

    # 提取页码
    pages = re.search(pages_pattern, content)
    ref_dict["pages"] = pages.group(1) if pages else None

    # 如果没有括号形式的期号，尝试直接提取年份后的数字作为期号
    if not ref_dict["issue"]:
        issue_alt = re.search(r",\d{4},(\d{2}(?:\(.+\))?):", content)
        ref_dict["issue"] = issue_alt.group(1) if issue_alt else None
    
    return ref_dict

paper_info = [
    {
        "first_author": "陆铭",
        "title": "城市规模与包容性就业",
        "journal": "中国社会科学",
        "year": "2012"
    }
    ,{
        "first_author": "夏怡然",
        "title": "跨越世纪的城市人力资本足迹———历史遗产，政策冲击和劳动力流动",
        "journal": "经济研究",
        "year": "2019"
    }
    ,{
        "first_author": "孟美侠",
        "title": "城市工资溢价:群聚，禀赋和集聚经济效应———基于近邻匹配法的估计",
        "journal": "经济学(季刊)",
        "year": "2019"
    }
    ,{
        "first_author": "尚进云",
        "title": "家庭背景，大学文凭与职业阶层地位获得的城乡差异———基于EGP职业阶层分类的新观察",
        "journal": "复旦教育论坛",
        "year": "2020"
    }
    ,{
        "first_author": "张军涛",
        "title": "城市规模与人力资本技能溢价:集聚效应和选择效应",
        "journal": "统计研究",
        "year": "2021"
    }
    ,{
        "first_author": "潘丽群",
        "title": "城市规模工资溢价视角下流动人口工资差异及其影响路径研究",
        "journal": "经济学动态",
        "year": "2020"
    }
    ,{
        "first_author": "封志明",
        "title": "中国分县地形起伏度及其与人口分布和经济发展的相关性",
        "journal": "吉林大学社会科学学报",
        "year": "2011"
    }
]

if __name__ == "__main__":
    path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    co = ChromiumOptions().set_browser_path(path)
    page = WebPage(chromium_options=co)
    for paper in paper_info:
        authors = paper.get("first_author", "未知作者")  # 如果没有作者信息，则默认"未知作者"
        title = paper.get("title", "未知标题")
        journal = paper.get("journal", "未知期刊")
        year = paper.get("year", "未知年份")
        # 打开页面
        
        page.get("https://www.cnki.net/")
        
        search_input = page.ele("#txt_SearchText")
        search_input.input(title)
        search_button = page.ele("css:input.search-btn")
        search_button.click()
        # 使用 CSS 选择器定位到 tbody 中的每一行
        page.wait.ele_displayed('css:#gridTable > div > div > div > table > tbody', timeout=10)
        tbody = page.ele('css:#gridTable > div > div > div > table > tbody')
        page.wait.ele_displayed('tag:tr', timeout=10)
        rows = tbody.eles("tag:tr")
        references = []
        
        for row in rows:
            ref_dict = {}
            
            # 提取标题 
            title_elem = row.ele("css:a.fz14")
            ref_dict["title"] = title_elem.text.strip() if title_elem else None
            
            # 提取第一位作者 
            author_elem = row.ele("css:td.author > a.KnowledgeNetLink")
            ref_dict["authors"] = author_elem.text.strip() if author_elem else None
            
            # 提取期刊 
            journal_elem = row.ele("css:td.source > p > a")
            ref_dict["journal"] = journal_elem.text.strip() if journal_elem else None
            
            # 提取年份 
            date_elem = row.ele("css:td.date")
            if date_elem and date_elem.text:
                year_match = re.search(r"\d{4}", date_elem.text)
                ref_dict["year"] = year_match.group(0) if year_match else None
            else:
                ref_dict["year"] = None
            
            # 打印提取的信息
            print(ref_dict)
            
            # 对比提取的文献与 paper_info 中的文献是否匹配
            for paper in paper_info:
                if (ref_dict["authors"] == paper["first_author"] and
                    ref_dict["journal"] == paper["journal"] and
                    ref_dict["year"] == paper["year"]):
                    
                    # 匹配成功后再提取 URL
                    page.wait.ele_displayed('css:table > tbody > tr > td.name > a', timeout=10)
                    url_elem = row.ele("css:table > tbody > tr > td.name > a")
                    ref_dict["URL"] = url_elem.attr('href').strip() if url_elem else None
                    
                    # 打印匹配的文献信息
                    print("匹配的文献:")
                    print(f"标题: {ref_dict['title']}")
                    print(f"作者: {ref_dict['authors']}")
                    print(f"期刊: {ref_dict['journal']}")
                    print(f"年份: {ref_dict['year']}")
                    print(f"URL: {ref_dict['URL']}")
                    print("-" * 40)


                    # 对URL发起请求，获取页面
                    if ref_dict["URL"]:
                        try:
                            page.get(ref_dict["URL"])
                            page.wait.ele_displayed('css:body > div.wrapper > div.main > div.container > div > div.top-second > div.optsfun > div > ul > li.btn-quote > a', timeout=10)
                            citation_button = page.ele("css:body > div.wrapper > div.main > div.container > div > div.top-second > div.optsfun > div > ul > li.btn-quote > a")
                            citation_button.click()
                            page.wait.ele_displayed("css:#layui-layer1 > div.layui-layer-content > table > tbody > tr:nth-child(1) > td.quote-r > textarea", timeout=10)
                            content = page.ele("css:#layui-layer1 > div.layui-layer-content > table > tbody > tr:nth-child(1) > td.quote-r > textarea").text.replace("[1]", "")
                            ref_dict = parse_reference(content)
                            page.wait.ele_displayed("#authorpart") 
                            author_part = page.ele("#authorpart")   

                            authors = []
                            author_tags = author_part.eles('tag:a')  
                            for tag in author_tags:
                                author_name = tag.text.strip() 
                                author_name = re.sub(r'[\d,]+$', '', author_name)
                                authors.append(author_name)

                            ref_dict["authors"] = ", ".join(authors) if authors else ref_dict["authors"]
                            print(ref_dict)
                        except Exception as e:
                            print(f"其他错误: {e}")  # 捕获其他可能的错误
    page.quit() 
                        















