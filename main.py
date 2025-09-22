#Import required libraries for data extraction, processing, and file operations
import os
import re
import requests
import pandas as pd
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from deepseek_enrichment import enrich_with_deepseek

#Load environment variables from .env
load_dotenv()

# define file paths for storing raw and enriched data
RAW_PATH = "data/raw/raw_data.csv"
ENRICHED_PATH = "data/enriched/enriched_data.csv"

# NASA data source URLs - using working sitemaps and APIs
NASA_SITEMAPS = ["https://science.nasa.gov/wp-sitemap-posts-post-1.xml"]
APOD_API = "https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY&count="
EXOPLANET_API = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"

def clean_text(text):
    """Clean text by removing extra whitespace and normalizing format"""
    return re.sub(r"\s+", " ", text).strip()

def get_apod_data(limit=3):
    """Fetch NASA Astronomy Picture of the Day data from API"""
    print("🔹 Fetching NASA APOD API data...")
    try:
        # Make API request with rate limiting consideration
        r = requests.get(APOD_API + str(min(limit, 3)), timeout=10)
        
        # handle rate limiting (429 error) gracefully
        if r.status_code == 429:
            print("⚠️  Rate limited on APOD API")
            return pd.DataFrame()
        
        # parse JSON response if successful, otherwise return empty list
        data = r.json() if r.status_code == 200 else []
        records = []
        
        # Process each APOD item from the API response
        for item in data:
            # Ensure required fields exist before processing
            if "title" in item and "url" in item:
                # Extract explanation text if available
                explanation = item.get("explanation", "")
                # Determine content type based on explanation presence
                category = "text" if explanation.strip() else "image"
                
                # create standardized record structure
                records.append({
                    "title": item["title"],
                    "link": item["url"],
                    "text": clean_text(explanation) if category == "text" else "",
                    "source": "apod",
                    "category": category
                })
        
        # Log processing results
        print(f"✅ Processed {len(records)} APOD items")
        return pd.DataFrame(records)
    except:
        # Return empty DataFrame on any error
        return pd.DataFrame()

def get_exoplanet_data(limit=5):
    """Fetch exoplanet discovery data from NASA Exoplanet Archive"""
    print("🔹 Fetching NASA Exoplanet Archive data...")
    try:
        # SQL query to get recent exoplanet discoveries with key information
        query = "select pl_name, pl_discmethod, disc_year, disc_facility from ps where default_flag = 1 order by disc_year desc"
        
        # Make API request with query parameters
        r = requests.get(EXOPLANET_API, params={'query': query, 'format': 'json'}, timeout=15)
        
        # Return empty DataFrame if request fails
        if r.status_code != 200:
            return pd.DataFrame()
        
        # Parse JSON and limit results to requested count
        data = r.json()[:limit]
        records = []
        
        # process each exoplanet discovery record
        for item in data:
            # Extract key information with fallbacks for missing data
            name = item.get('pl_name', 'Unknown')
            method = item.get('pl_discmethod', 'Unknown')
            year = item.get('disc_year', 'Unknown')
            facility = item.get('disc_facility', 'Unknown')
            
            # Create descriptive title for the discovery
            title = f"{name} - Exoplanet Discovery"
            # Generate informative text content from discovery details
            text = f"The exoplanet {name} was discovered in {year} using {method} by {facility}."
            
            # Create standardized record structure
            records.append({
                "title": title,
                "link": f"https://exoplanetarchive.ipac.caltech.edu/overview/{name.replace(' ', '%20')}",
                "text": text,
                "source": "exoplanet",
                "category": "text"
            })
        
        # Log processing results
        print(f"✅ Processed {len(records)} exoplanet records")
        return pd.DataFrame(records)
    except:
        # Return empty DataFrame on any error
        return pd.DataFrame()

def get_nasa_articles(limit=5):
    """Scrape NASA website articles from sitemaps"""
    print("🔹 Extracting NASA website articles...")
    urls = []
    
    # Fetch URLs from each sitemap
    for sitemap in NASA_SITEMAPS:
        try:
            # Request sitemap XML content
            r = requests.get(sitemap, timeout=10)
            if r.status_code == 200:
                # Parse XML and extract article URLs
                soup = BeautifulSoup(r.text, "xml")
                urls.extend([loc.text for loc in soup.find_all("loc")])
        except:
            # Skip failed sitemaps and continue
            continue
    
    articles = []
    # Process only the requested number of URLs
    for url in urls[:limit]:
        try:
            # Request individual article page
            page = requests.get(url, timeout=10)
            if page.status_code != 200:
                continue
            
            # Parse HTML content
            soup = BeautifulSoup(page.text, "html.parser")
            # Extract article title with fallback
            title = soup.find("title").text.strip() if soup.find("title") else "Untitled"
            
            # Extract text content from article
            article_tag = soup.find("article")
            if article_tag:
                # Prefer content from article tag
                paras = [p.get_text(strip=True) for p in article_tag.find_all("p") if p.get_text(strip=True)]
                text = " ".join(paras[:3])
            else:
                # Fallback to general paragraph extraction
                paras = [p.get_text(strip=True) for p in soup.find_all("p") if p.get_text(strip=True)]
                text = " ".join(paras[:3]) if paras else ""
            
            # Try meta description as last resort
            if not text:
                meta_desc = soup.find("meta", {"name": "description"})
                text = meta_desc.get("content", "").strip() if meta_desc else ""
            
            # categorize based on text content availability
            category = "text" if text and len(text.strip()) >= 10 else "image"
            
            # Create standardized record structure
            articles.append({
                "title": title,
                "link": url,
                "text": clean_text(text) if category == "text" else "",
                "source": "website",
                "category": category
            })
        except:
            # Skip failed articles and continue
            continue
    
    # Log processing results
    print(f"✅ Processed {len(articles)} website articles")
    return pd.DataFrame(articles)

def preprocess(df):
    """Add metadata and preprocessing to the combined dataset"""
    if df.empty:
        return df
    
    # Calculate word count based on content type
    df["word_count"] = df.apply(lambda row: 'N/A' if row['category'] == 'image' else len(row['text'].split()), axis=1)
    return df

def main():
    """Main orchestration function for the ETL pipeline"""
    # Get user input for data collection limits
    try:
        apod_n = int(input("How many NASA APOD entries to fetch? (default 3): ") or 3)
        exoplanet_n = int(input("How many Exoplanet discoveries to fetch? (default 5): ") or 5)
        web_n = int(input("How many NASA website articles to scrape? (default 5): ") or 5)
    except ValueError:
        # Use defaults if input parsing fails
        apod_n, exoplanet_n, web_n = 3, 5, 5
    
    # Get target audience for AI enrichment
    audience = input("Who is the audience? (student/general/researcher): ").strip().lower()
    if audience not in ["student", "general", "researcher"]:
        audience = "general"  # Default audience fallback
    
    # EXTRACT: Fetch data from all three sources
    df_apod = get_apod_data(apod_n)
    df_exoplanet = get_exoplanet_data(exoplanet_n)
    df_web = get_nasa_articles(web_n)
    
    # TRANSFORM: Combine and preprocess all data sources
    combined = pd.concat([df_apod, df_exoplanet, df_web], ignore_index=True)
    combined = preprocess(combined)
    
    # LOAD: Save raw data to CSV file
    os.makedirs(os.path.dirname(RAW_PATH), exist_ok=True)
    combined.to_csv(RAW_PATH, index=False)
    print(f"✅ Raw data saved to {RAW_PATH} ({len(combined)} articles)")
    
    # ENRICH: Use DeepSeek AI to enhance the dataset
    enriched = enrich_with_deepseek(combined, audience)
    
    # LOAD: Save enriched data with error handling
    os.makedirs(os.path.dirname(ENRICHED_PATH), exist_ok=True)
    try:
        # Attempt to save to primary location
        enriched.to_csv(ENRICHED_PATH, index=False)
        print(f"✅ Enriched data saved to {ENRICHED_PATH}")
    except PermissionError:
        # Use timestamped filename if original file is locked
        import time
        alt_path = f"data/enriched/enriched_data_{int(time.time())}.csv"
        enriched.to_csv(alt_path, index=False)
        print(f"⚠️  Saved to {alt_path}")
    
    # Display results filtered by audience relevance
    relevant = enriched[enriched["audience_fit"] == audience]
    # Sort by AI-determined relevance score (highest first)
    relevant = relevant.sort_values(by="relevance_score", ascending=False)
    
    # Print summary and detailed results
    print(f"🎯 Total relevant articles for {audience}: {len(relevant)}")
    for _, row in relevant.iterrows():
        # Handle keyword display formatting
        keywords = row.get('relevant_keywords', [])
        if isinstance(keywords, str):
            try:
                # Parse string representation of list
                keywords = eval(keywords) if keywords.startswith('[') else [keywords]
            except:
                # Fallback to empty list if parsing fails
                keywords = []
        
        # Display article title, keywords, and link
        print(f"- {row['title']} - Keywords: {keywords}")
        print(f"  Link: {row['link']}")

# Execute main function when script is run directly
if __name__ == "__main__":
    main()