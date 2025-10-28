from bs4 import BeautifulSoup
import re
import requests
import argparse
import json
import os


headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
}
url = "https://montrealgazette.com/category/news/"

def parse_args():
    parser = argparse.ArgumentParser(description="Scrape trending article links from Montreal Gazette")
    parser.add_argument('-o', '--output', help='Output CSV file (optional, defaults to stdout)')
    return parser.parse_args()

def getTrendingArticleLinks():

    response = requests.get(url, headers=headers)
    html_content = response.content
    soup = BeautifulSoup(html_content, "html.parser")
    
    trending = soup.find("section", class_=re.compile("list-widget-trending"))
    # trending = soup.find("html")

    if not trending:
        return []
    
    articles = trending.find_all("article")
    
    if not articles:
        return []

    links = []

    for article in articles:
        data_evt_val = article.get("data-evt-val")
        if not data_evt_val:
            continue
        data = json.loads(str(data_evt_val))
        target_url = data.get("target_url")
        links.append(target_url)

    return links


def getText(source, element, class_name):
    target = source.find(element, class_=re.compile(class_name))
    if not target:
        return ""
    return target.text.strip()

def getContent(links, output_file=None):
    all_articles = []
    for link in links:
        response = requests.get(link, headers=headers)
        html_content = response.content
        soup = BeautifulSoup(html_content, "html.parser")

        header = soup.find("header", class_=re.compile("article-header"))
        if not header:
            continue

        title = getText(header, "h1", "article-title")
        publication_date = getText(header, "div", "published-date__since")
        author = getText(header, "span", "published-by__author")
        blurb = getText(header, "p", "article-subtitle")
        
        info = {
            "title": title,
            "publication_date": publication_date,
            "author": author,
            "blurb": blurb,
        }
        all_articles.append(info)


    json_output = json.dumps(all_articles, indent=4)
    if output_file is None:
        print(json_output)
    else:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(json_output)
        print(f"Output successfully saved to {output_file}")

def main():
    args = parse_args()
    curr_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(curr_dir, args.output) if args.output else None

    links = getTrendingArticleLinks()    
    getContent(links, output_path)

if __name__ == "__main__":
    main()

