import os
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:7890'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:7890'
# pip install googlesearch-python
from googlesearch import search


def get_news_from_google(query, num_results=10):
    """获取Google搜索结果并提取标题"""
    try:
        # Step 1: Get all URLs from the search
        search_results = list(search(query, num_results=num_results, advanced=True, region='us', timeout=6))
        print(f"Found {len(search_results)} URLs.")
        
        # Step 2: Extract titles from search results
        news_list = []
        for result in search_results:
            if hasattr(result, 'title') and result.title:
                news_list.append({
                    "title": result.title.strip(),
                    "link": result.url
                })
        
        return news_list
    except Exception as e:
        print(f"Error in get_news_from_google: {e}")
        return []


if __name__ == '__main__':
    query = "Nvidia stock news"
    news = get_news_from_google(query, num_results=5)
    
    print("\n--- News Titles ---")
    for item in news:
        print(f"Title: {item['title']}")
        print(f"Link: {item['link']}\n")
    
   
