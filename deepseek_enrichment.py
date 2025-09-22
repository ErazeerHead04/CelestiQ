import re  # For regex keyword extraction
import requests  # For API requests
import pandas as pd  # For data manipulation
import json  # For parsing JSON responses
import time  # For rate limiting
import os  # For environment variables
from dotenv import load_dotenv  # To load .env file

# Load environment variables from .env file
load_dotenv()

# get DeepSeek API key securely from .env
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
# API endpoint for DeepSeek requests
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"


def extract_keywords(text, top_n=8):
    """Naive keyword extraction: capitalized words."""
    if pd.isna(text) or not text:  # handle empty or NaN text
        return []
    words = re.findall(r"\b[A-Z][a-zA-Z]+\b", str(text))  # Find capitalized words
    freq = pd.Series(words).value_counts()  # Count occurrences
    return freq.head(top_n).index.tolist()  # Return top N keywords


def analyze_with_deepseek(title, text, audience, category):
    """Use DeepSeek API to analyze content relevance for the target audience."""
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",  # Auth header
        "Content-Type": "application/json"  # Data format
    }
    
    # Choose prompt depending on type of content
    if category == "image":
        prompt = f"""
        Analyze this space/astronomy image title for a {audience} audience:
        
        Title: {title}
        Content Type: Image/Visual Content
        
        Please provide:
        1. Relevance score (0-10) for {audience} audience based on the title
        2. Key scientific keywords from the title (max 5)
        3. Brief explanation of why it's suitable/unsuitable for {audience}
        
        Respond in JSON format:
        {{
            "relevance_score": <number>,
            "keywords": ["keyword1", "keyword2", ...],
            "explanation": "brief explanation"
        }}
        """
    else:
        prompt = f"""
        Analyze this space/astronomy content for a {audience} audience:
        
        Title: {title}
        Content: {text[:500]}...
        
        Please provide:
        1. Relevance score (0-10) for {audience} audience
        2. Key scientific keywords (max 5)
        3. Brief explanation of why it's suitable/unsuitable for {audience}
        
        Respond in JSON format:
        {{
            "relevance_score": <number>,
            "keywords": ["keyword1", "keyword2", ...],
            "explanation": "brief explanation"
        }}
        """

    # build payload for DeepSeek API
    payload = {
        "model": "deepseek-chat",  # Model type
        "messages": [
            {"role": "user", "content": prompt}  # User prompt
        ],
        "max_tokens": 300,  # Max response length
        "temperature": 0.3  # Keep responses consistent
    }
    
    try:
        # Send request to API
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:  # Success
            result = response.json()  # Parse JSON
            content = result['choices'][0]['message']['content']  # Extract text
            
            # Try extracting JSON from response
            try:
                json_start = content.find('{')
                json_end = content.rfind('}') + 1
                if json_start != -1 and json_end != -1:
                    json_str = content[json_start:json_end]
                    parsed = json.loads(json_str)  # Convert to dict
                    return parsed
            except json.JSONDecodeError:
                pass  # If parsing fails, continue
            
            # Fallback default
            return {
                "relevance_score": 5,
                "keywords": extract_keywords(title if category == "image" else text, 3),
                "explanation": f"Content analyzed for {audience} audience"
            }
        else:
            # If API returns error
            print(f"API Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        # Handle request errors
        print(f"DeepSeek API error: {e}")
        return None


def score_relevance_fallback(keywords, audience):
    """Fallback relevance scoring rules when API fails."""
    # Define audience-specific keywords
    audience_terms = {
        "student": ["Milky", "Planetary", "Moon", "Galaxy", "Sun", "Solar", "Earth", "Space"],
        "researcher": ["X-ray", "Dark", "Cluster", "Nebula", "Cosmology", "Observatory", "Spectroscopy", "Wavelength"],
        "general": ["Moon", "Sun", "Eclipse", "Stars", "Astronomy", "Planet", "Comet", "Meteor"]
    }
    audience = audience if audience in audience_terms else "general"  # Default
    overlap = [kw for kw in keywords if kw in audience_terms[audience]]  # Matches
    return len(overlap), overlap  # Return score and matched words


def enrich_with_deepseek(df, audience="general"):
    """Enrich dataframe using DeepSeek API analysis."""
    enriched_rows = []  # Store results
    
    for idx, row in df.iterrows():  # Loop over rows
        print(f"Processing article {idx + 1}/{len(df)}...")
        
        # Extract basic keywords depending on category
        if row["category"] == "image":
            basic_keywords = extract_keywords(row["title"])
            analysis_text = row["title"]  # For images, use title
        else:
            basic_keywords = extract_keywords(row["text"])
            analysis_text = row["text"]  # For text, use content
        
        # Try DeepSeek analysis
        deepseek_analysis = analyze_with_deepseek(row["title"], analysis_text, audience, row["category"])
        
        if deepseek_analysis:  # If API worked
            relevance_score = deepseek_analysis.get("relevance_score", 0)
            relevant_keywords = deepseek_analysis.get("keywords", basic_keywords[:3])
            summary = deepseek_analysis.get("explanation", f"Analysis for {audience} audience")
        else:  # If API failed → fallback
            score, matched = score_relevance_fallback(basic_keywords, audience)
            relevance_score = score
            relevant_keywords = matched
            summary = f"Basic analysis - {row['title']} for {audience} readers"

        # Add enriched row
        enriched_rows.append({
            "title": row["title"],
            "link": row["link"],
            "word_count": row["word_count"],
            "source": row["source"],
            "category": row["category"],
            "scientific_keywords": basic_keywords,
            "audience_fit": audience,
            "summary": summary,
            "relevance_score": relevance_score,
            "relevant_keywords": relevant_keywords
        })
        
        # Delay to avoid API rate limits
        time.sleep(0.5)

    return pd.DataFrame(enriched_rows)  # return enriched DataFrame
