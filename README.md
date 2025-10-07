# CelesticQ: NASA Space Data ETL Pipeline with AI Enrichment

## Project Overview

This project creates an intelligent ETL (Extract, Transform, Load) pipeline that collects space and astronomy data from multiple NASA sources and enriches it using the DeepSeek AI API. The pipeline is designed to provide audience-specific content recommendations for students, researchers, and general audiences.

## Data Sources

### 1. NASA Astronomy Picture of the Day (APOD) API
- **Source Type**: API
- **Content**: Daily astronomy images and explanations
- **Data Type**: Mixed (images and text content)

### 2. NASA Exoplanet Archive
- **Source Type**: API 
- **Content**: Confirmed exoplanet discoveries with scientific data
- **Data Type**: Structured scientific data

### 3. NASA Website Articles
- **Source Type**: Web Scraping
- **Content**: Recent space mission updates and scientific articles
- **Data Type**: Text articles and images

## AI Enhancement with DeepSeek

The DeepSeek API provides intelligent content analysis and enrichment:

### Key AI Features:
- **Audience-Specific Relevance Scoring**: Rates content (0-10) based on target audience
- **Smart Keyword Extraction**: Identifies key scientific terms and concepts
- **Content Categorization**: Automatically classifies content as text or image-based
- **Intelligent Summarization**: Generates audience-appropriate explanations

### AI Value Proposition:
- **Personalized Content**: Tailors space content to different knowledge levels
- **Automated Curation**: Reduces manual effort in content selection
- **Enhanced Discoverability**: Improves content matching through AI analysis
- **Educational Adaptation**: Makes complex space science accessible to different audiences

## Before/After Examples

### Before (Raw Data):
```
Title: "Kepler-452b - Exoplanet Discovery"
Text: "The exoplanet Kepler-452b was discovered in 2015 using Transit by Kepler."
Keywords: None
Relevance: Unknown
```

### After (AI-Enriched):
```
Title: "Kepler-452b - Exoplanet Discovery"
Relevance Score: 8/10 (for students)
AI Keywords: ["Earth-like planet", "habitable zone", "Kepler mission", "exoplanet", "solar system"]
AI Summary: "Highly relevant for students - introduces Earth-like planets in simple terms, connects to familiar concepts like solar systems, and demonstrates real NASA discoveries."
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip package manager

### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone <your-repository-url>
   cd <project-name>
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage Instructions

### Basic Usage
```bash
python main.py
```

### Interactive Prompts
The script will prompt you for:
- Number of APOD entries to fetch (default: 3)
- Number of exoplanet discoveries to fetch (default: 5)  
- Number of NASA website articles to scrape (default: 5)
- Target audience (student/general/researcher)

### Example Session
```
How many NASA APOD entries to fetch? (default 3): 3
How many Exoplanet discoveries to fetch? (default 5): 4
How many NASA website articles to scrape? (default 5): 5
Who is the audience? (student/general/researcher): student

🔹 Fetching NASA APOD API data...
🔹 Fetching NASA Exoplanet Archive data...
🔹 Extracting NASA website articles...
✅ Raw data saved to data/raw/raw_data.csv 
✅ Enriched data saved to data/enriched/enriched_data.csv
🎯 Total relevant articles for student: 8
```

## Output Files

### Raw Data (`data/raw/raw_data.csv`)
Contains original extracted data with basic preprocessing:
- title, link, text, source, category, word_count

### Enriched Data (`data/enriched/enriched_data.csv`)  
Contains AI-enhanced data with additional fields:
- All raw data fields plus:
- scientific_keywords, audience_fit, summary, relevance_score, relevant_keywords

## Project Structure

```
project-name/
├── main.py                    # Main ETL orchestration script
├── deepseek_enrichment.py     # AI enhancement module
├── data/
│   ├── raw/                   # Original extracted data
│   └── enriched/              # AI-enhanced data
├── examples/                  # Before/after comparisons
|   ├── raw_data.csv                    
│   └── enriched_data.csv                    
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── DEEPSEEK_USAGE.md          # AI usage documentation
├── AI_USAGE.md                # Development AI assistance log
└── .gitignore                 # Git ignore rules
```

## Error Handling

- **API Rate Limits**: Gracefully handles NASA API rate limiting
- **Network Issues**: Includes timeout handling and retry logic
- **File Permissions**: Automatic fallback to timestamped filenames
- **Invalid Responses**: Robust parsing with fallback mechanisms

## Technical Implementation

### Data Pipeline Flow:
1. **Extract**: Concurrent data fetching from 3 sources
2. **Transform**: Pandas-based cleaning and preprocessing  
3. **Enrich**: DeepSeek AI analysis and enhancement
4. **Load**: CSV file output with error handling

### Key Features:
- Modular design with separate enrichment module
- Audience-adaptive AI prompting
- Rate limiting and API error handling
- Comprehensive logging and user feedback

## Dependencies

- **requests**: HTTP API calls and web scraping
- **pandas**: Data manipulation and CSV operations
- **beautifulsoup4**: HTML/XML parsing for web scraping
- **lxml**: Fast XML parser for sitemaps


## License


Educational project - NYU Stern 'Projects in Programming and Artificial Intelligence' course.
