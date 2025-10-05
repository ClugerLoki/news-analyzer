import streamlit as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from db.mongo_setup import get_db
from analysis.analytics import get_sentiment_distribution, get_top_commented_articles

# Custom styling
st.set_page_config(
    page_title="News Analyzer Dashboard",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
        .main {
            padding: 20px;
        }
        .stButton>button {
            width: 100%;
        }
        .reportview-container {
            background: #f0f2f6;
        }
        .css-1d391kg {
            padding-top: 3rem;
        }
        h1 {
            color: #1E88E5;
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        }
        h2 {
            color: #0D47A1;
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        }
        .stAlert {
            background-color: #E3F2FD;
            padding: 20px;
            border-radius: 5px;
        }
    </style>
""", unsafe_allow_html=True)

# Initialize database connection
db = get_db()

def generate_wordcloud():
    try:
        # Get all comments from articles
        comments = list(db["articles"].aggregate([
            {"$unwind": "$comments"},
            {"$project": {"comment": "$comments.comment"}}
        ]))
        
        if not comments:
            st.warning("No comments found in the database")
            return
            
        # Join all comments into a single string
        wc_text = " ".join([doc["comment"] for doc in comments])
        
        if not wc_text.strip():
            st.warning("No valid text found in comments")
            return
            
        # Clear any existing plots
        plt.clf()
            
        # Generate word cloud
        wc = WordCloud(width=800, height=400, 
                      background_color="white",
                      min_font_size=10,
                      colormap='viridis').generate(wc_text)
        
        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(wc, interpolation='bilinear')
        ax.axis('off')
        plt.close()
        
        # Display in Streamlit
        st.pyplot(fig)
        
    except Exception as e:
        st.error(f"Error generating word cloud: {e}")

def main():
    # Sidebar
    st.sidebar.image("https://img.icons8.com/clouds/200/000000/news.png", width=100)
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Dashboard", "About"])
    
    if page == "Dashboard":
        # Main content
        col1, col2, col3 = st.columns([1, 3, 1])
        with col2:
            st.title("📰 News Analyzer Dashboard")
            st.markdown("---")
        
        # Metrics row
        total_articles = db["articles"].count_documents({})
        total_comments = len(list(db["articles"].aggregate([
            {"$unwind": "$comments"},
            {"$group": {"_id": None, "count": {"$sum": 1}}}
        ])))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Articles", total_articles)
        with col2:
            st.metric("Total Comments", total_comments)
        with col3:
            st.metric("Active Users", len(set(c["user"] for a in db["articles"].find() for c in a["comments"])))
        
        st.markdown("---")
        
        # Two column layout
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("💭 Sentiment Distribution")
            sentiments = get_sentiment_distribution()
            if sentiments:
                plt.clf()
                fig, ax = plt.subplots(figsize=(8, 8))
                labels = [s['_id'].capitalize() for s in sentiments]
                values = [s['count'] for s in sentiments]
                colors = ['#2196F3', '#4CAF50', '#F44336']
                ax.pie(values, labels=labels, autopct='%1.1f%%', colors=colors)
                plt.close()
                st.pyplot(fig)
            else:
                st.info("No sentiment data available")
        
        with col2:
            st.subheader("☁️ Word Cloud")
            generate_wordcloud()
        
        st.markdown("---")
        
        # Top articles section
        st.subheader("📊 Most Discussed Articles")
        top_articles = get_top_commented_articles()
        if top_articles:
            for idx, article in enumerate(top_articles, 1):
                with st.expander(f"#{idx} {article['title'][:100]}..."):
                    st.write(f"**Comments:** {article['comment_count']}")
                    st.progress(article['comment_count'] / max(a['comment_count'] for a in top_articles))
        else:
            st.info("No articles with comments found")
            
    else:  # About page
        st.title("About News Analyzer")
        st.write("""
        This dashboard provides real-time analysis of news articles and their comments.
        Features include:
        - Sentiment analysis of comments
        - Word cloud visualization
        - Top discussed articles tracking
        """)
        
        st.sidebar.markdown("---")
        st.sidebar.info("Created with ❤️ using Streamlit")

if __name__ == "__main__":
    main()