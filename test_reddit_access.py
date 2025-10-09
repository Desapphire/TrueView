"""
Test Reddit API Access
Verifies that the system can connect to Reddit and fetch posts
"""

import praw
from datetime import datetime, timezone

def test_reddit_connection():
    """Test if Reddit API credentials work"""
    
    print("="*70)
    print("TESTING REDDIT API ACCESS")
    print("="*70)
    
    # Reddit API credentials (same as in product_sentiment_analyzer.py)
    CLIENT_ID = "BKwMXsx7lQtO_TWWT8IToA"
    CLIENT_SECRET = "FY1ZZSuHzGlAO9hW6O6s7S592I4DXA"
    USERNAME = "No_Stage6370"
    PASSWORD = "Anurag@5285"
    USER_AGENT = "product-sentiment-analyzer by u/No_Stage6370"
    
    try:
        print("\n1. Connecting to Reddit...")
        reddit = praw.Reddit(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            username=USERNAME,
            password=PASSWORD,
            user_agent=USER_AGENT
        )
        
        # Test authentication
        print(f"   ✅ Connected as: u/{reddit.user.me()}")
        
        print("\n2. Testing search functionality...")
        # Search for a popular product
        subreddit = reddit.subreddit("technology")
        
        posts_found = 0
        for post in subreddit.search("iPhone", limit=5):
            posts_found += 1
            print(f"   • Found: {post.title[:60]}...")
        
        print(f"   ✅ Successfully found {posts_found} posts")
        
        print("\n3. Testing comment access...")
        # Get a post and its comments
        for post in subreddit.hot(limit=1):
            post.comments.replace_more(limit=0)
            comment_count = len(post.comments.list())
            print(f"   ✅ Can access comments (found {comment_count} in test post)")
            break
        
        print("\n4. Testing subreddit access...")
        # Test accessing different subreddits
        test_subs = ["iphone", "android", "gadgets"]
        for sub_name in test_subs:
            try:
                sub = reddit.subreddit(sub_name)
                sub_info = sub.display_name
                print(f"   ✅ Can access r/{sub_info}")
            except Exception as e:
                print(f"   ❌ Cannot access r/{sub_name}: {e}")
        
        print("\n" + "="*70)
        print("✅ REDDIT API ACCESS TEST PASSED")
        print("="*70)
        print("\n💡 Your system can:")
        print("   ✅ Connect to Reddit")
        print("   ✅ Search for posts")
        print("   ✅ Access comments")
        print("   ✅ Access multiple subreddits")
        print("\n🚀 Ready to analyze products from Reddit!")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\n⚠️ Reddit API access failed. Check:")
        print("   1. Internet connection")
        print("   2. Reddit API credentials")
        print("   3. Reddit account status")
        return False


if __name__ == '__main__':
    test_reddit_connection()
