# Brentford FC Ticket Information Scraper

A web scraper for monitoring Brentford FC's ticket information page. This tool extracts ticket details, on-sale dates, and availability information from the [Brentford FC ticket information page](https://www.brentfordfc.com/en/ticket-information).

## ✅ **Successfully Tested and Working!**

The scraper successfully extracts **20 ticket entries** from **6 fixtures** including:
- Manchester United (H) - Category A*
- Manchester City (H) - Category A  
- West Ham United (A) - Category A
- Liverpool (H) - Category A*
- Crystal Palace (A) - Category A
- Newcastle United (H) - Category A

## Features

- **Perfect Data Extraction**: Successfully extracts all fixture and ticket information
- **TAPs-Based Membership Tiers**: Handles Brentford's unique TAPs (Ticket Access Points) system
- **Home & Away Fixtures**: Correctly identifies home vs away matches
- **Complete Sale Dates**: Extracts precise sale dates and times for each membership tier
- **CSV Export**: Exports clean, structured data to CSV
- **Real-time Data**: Direct from Brentford FC's live website

## Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Or install manually**:
   ```bash
   pip install requests beautifulsoup4 lxml
   ```

## Usage

### Basic Usage

```bash
python3 brentford_ticket_scraper_final.py
```

### Test the Scraper

```bash
python3 test_brentford_scraper.py
```

## Data Extraction Method

The scraper uses Brentford FC's specific page structure:

1. **FixtureTicketingModule Components**: Extracts data from JSON-embedded `data-props` attributes
2. **Structured JSON Parsing**: Parses fixture details, sale dates, and membership tiers
3. **TAPs System Integration**: Handles Brentford's unique Ticket Access Points system
4. **Home/Away Detection**: Correctly identifies venue based on fixture type

## Output

The scraper generates:

- **`brentford_tickets.csv`** - Extracted ticket data (20 entries)
- **`brentford_page_source_improved.html`** - Raw HTML for debugging
- **`brentford_scraper.log`** - Detailed logging information

## Data Structure

The scraper extracts the following information:

- `fixture` - Match title (e.g., "Man Utd (H)")
- `opponent` - Opposing team name
- `match_date` - Match date (e.g., "Saturday 27 September 2025")
- `match_time` - Match time (e.g., "12:30")
- `venue` - Stadium name
- `competition` - Competition type (Premier League)
- `category` - Ticket category (Category A, Category A*)
- `membership_tier` - Required membership level with TAPs
- `sale_date` - When tickets go on sale
- `sale_time` - Specific sale time
- `sale_status` - Current sale status (Buy Now, Coming Soon)
- `is_home` - Whether it's a home or away fixture
- `scraped_at` - Timestamp of data extraction

## Legal Considerations

- **Respect robots.txt**: Check Brentford FC's robots.txt file
- **Rate limiting**: Don't overload their servers with too frequent requests
- **Terms of service**: Ensure compliance with Brentford FC's website terms
- **Personal use**: This tool is intended for personal use only

## Troubleshooting

### Common Issues

1. **No data extracted**: The page structure may have changed. Check the HTML source file.

2. **Rate limiting**: Increase delays between requests if you encounter rate limiting.

3. **JavaScript content**: If the page uses JavaScript to load content, consider using Selenium.

### Debug Mode

Enable debug logging by modifying the logging level in the scraper:

```python
logging.basicConfig(level=logging.DEBUG)
```

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is for educational and personal use only. Please respect Brentford FC's terms of service and website policies.
