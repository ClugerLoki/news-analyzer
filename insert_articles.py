import requests
from db.mongo_setup import get_db
from analysis.sentiment import get_sentiment
from datetime import datetime

API_KEY = "93265340bb8b46bd93f5cb6f5d6cffdf"
# Changed URL to US news with pagination and category
URL = ('https://newsapi.org/v2/top-headlines?'
       'country=us&'
       'pageSize=100&'
       'category=general&'
       f'apiKey={API_KEY}')

def fetch_articles():
    try:
        print(f"Fetching news from: {URL}")
        response = requests.get(URL)
        
        # Print complete response for debugging
        data = response.json()
        print(f"API Status: {data.get('status')}")
        print(f"Total Results: {data.get('totalResults', 0)}")
        
        if response.status_code != 200:
            print(f"Error: {data.get('message', 'Unknown error')}")
            return []
            
        if 'articles' not in data:
            print("No articles found in response")
            return []
            
        articles = data['articles']
        print(f"Successfully fetched {len(articles)} articles")
        return articles
        
    except Exception as e:
        print(f"Error fetching articles: {str(e)}")
        return []

def insert_articles():
    try:
        db = get_db()
        print(f"Connected to database: {db.name}")  # Verify database name
        col = db["articles"]
        
        # Clear existing collection
        col.delete_many({})
        print("Cleared existing articles")
        
        articles = fetch_articles()
        count = 0
        
        for article in articles:
            if not article.get('title'):  # Skip articles without title
                continue
                
            document = {
                "title": article["title"],
                "author": article.get("author", "Unknown"),
                "source": article["source"]["name"],
                "publishedAt": article["publishedAt"],
                "content": article.get("content", ""),
                "url": article.get("url", ""),
                "category": "General",
                "created_at": datetime.utcnow(),
                "comments": [
                    {"user": "Ravi", "comment": "Interesting article!", 
                     "sentiment": get_sentiment("Interesting article!")},
                    {"user": "Neha", "comment": "Great reporting.", 
                     "sentiment": get_sentiment("Great reporting.")}
                ]
            }
            col.insert_one(document)
            count += 1
            
        print(f"✅ {count} articles inserted successfully!")
        print(f"Total documents in collection: {col.count_documents({})}")
        
    except Exception as e:
        print(f"Database error: {str(e)}")

if __name__ == "__main__":
    insert_articles()