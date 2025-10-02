#!/usr/bin/env python3
"""
Brentford FC Ticket Information Scraper

This script monitors Brentford FC's ticket information page for ticket details,
on-sale dates, and availability information.
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
from datetime import datetime
from typing import List, Dict, Optional
import re
import time
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('brentford_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BrentfordTicketScraper:
    """Brentford FC ticket information scraper"""
    
    def __init__(self):
        self.url = "https://www.brentfordfc.com/en/ticket-information"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def fetch_page(self):
        """Fetch the Brentford FC ticket information page"""
        try:
            logger.info(f"Fetching: {self.url}")
            response = self.session.get(self.url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            logger.error(f"Error fetching page: {e}")
            return None
    
    def extract_ticket_data(self, soup):
        """Extract ticket data from the page"""
        ticket_data = []
        
        try:
            # Look for common ticket information patterns
            # Brentford might use different structures than Chelsea
            
            # Strategy 1: Look for tables with ticket data
            tables = soup.find_all('table')
            logger.info(f"Found {len(tables)} tables on the page")
            
            for i, table in enumerate(tables):
                logger.info(f"Processing table {i+1}")
                rows = table.find_all('tr')
                
                # Try to identify header row
                header_row = None
                for row in rows:
                    cells = row.find_all(['th', 'td'])
                    cell_texts = [cell.get_text(strip=True).lower() for cell in cells]
                    if any(keyword in ' '.join(cell_texts) for keyword in ['fixture', 'match', 'opponent', 'date', 'time', 'ticket', 'sale', 'price']):
                        header_row = row
                        break
                
                if header_row:
                    logger.info(f"Found header row in table {i+1}")
                    # Process data rows
                    data_rows = rows[rows.index(header_row)+1:] if header_row in rows else rows[1:]
                    
                    for row in data_rows:
                        cells = row.find_all(['td', 'th'])
                        if len(cells) >= 3:  # Minimum expected columns
                            try:
                                ticket_info = self.parse_ticket_row(cells)
                                if ticket_info:
                                    ticket_data.append(ticket_info)
                            except Exception as e:
                                logger.warning(f"Error parsing row: {e}")
                                continue
            
            # Strategy 2: Look for structured data (JSON-LD, microdata)
            if not ticket_data:
                ticket_data.extend(self.extract_structured_data(soup))
            
            # Strategy 3: Look for specific CSS classes or IDs
            if not ticket_data:
                ticket_data.extend(self.extract_by_css_selectors(soup))
            
            # Strategy 4: Text-based extraction
            if not ticket_data:
                ticket_data.extend(self.extract_by_text_patterns(soup))
            
            logger.info(f"Extracted {len(ticket_data)} ticket entries")
            return ticket_data
            
        except Exception as e:
            logger.error(f"Error extracting ticket data: {e}")
            return []
    
    def parse_ticket_row(self, cells):
        """Parse a table row into ticket information"""
        try:
            cell_texts = [cell.get_text(strip=True) for cell in cells]
            
            # Look for fixture name (usually contains vs, v, or team names)
            fixture = ""
            for text in cell_texts:
                if any(indicator in text.lower() for indicator in ['vs', 'v ', 'v.', 'against', 'v']):
                    fixture = text
                    break
            
            if not fixture and len(cell_texts) > 0:
                fixture = cell_texts[0]  # Assume first column is fixture
            
            # Look for date patterns
            date = ""
            time_str = ""
            for text in cell_texts:
                if any(pattern in text for pattern in ['/', '-', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']):
                    if ':' in text or 'am' in text.lower() or 'pm' in text.lower():
                        time_str = text
                    else:
                        date = text
            
            # Look for price information
            price = ""
            for text in cell_texts:
                if '£' in text or 'price' in text.lower():
                    price = text
                    break
            
            # Look for availability status
            availability = ""
            for text in cell_texts:
                if any(status in text.lower() for status in ['available', 'sold out', 'on sale', 'coming soon', 'limited']):
                    availability = text
                    break
            
            return {
                'fixture': fixture,
                'date': date,
                'time': time_str,
                'venue': 'Brentford Community Stadium',
                'price': price,
                'availability': availability,
                'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            logger.warning(f"Error parsing ticket row: {e}")
            return None
    
    def extract_structured_data(self, soup):
        """Extract data from structured markup (JSON-LD, microdata)"""
        ticket_data = []
        
        try:
            # Look for JSON-LD scripts
            json_scripts = soup.find_all('script', type='application/ld+json')
            for script in json_scripts:
                try:
                    data = json.loads(script.string)
                    logger.info(f"Found JSON-LD data: {type(data)}")
                    # Parse JSON-LD data if it contains ticket information
                except:
                    continue
            
            # Look for microdata
            events = soup.find_all(attrs={'itemtype': lambda x: x and 'Event' in x})
            for event in events:
                # Extract event data from microdata
                pass
                
        except Exception as e:
            logger.warning(f"Error extracting structured data: {e}")
        
        return ticket_data
    
    def extract_by_css_selectors(self, soup):
        """Extract data using CSS selectors"""
        ticket_data = []
        
        try:
            # Common selectors for ticket data
            selectors = [
                '.ticket-sale',
                '.fixture',
                '.match',
                '.on-sale',
                '[data-ticket]',
                '[data-fixture]',
                '.ticket-info',
                '.sale-date',
                '.match-info',
                '.ticket-details'
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    logger.info(f"Found {len(elements)} elements with selector: {selector}")
                    # Process elements
                    for element in elements:
                        text_content = element.get_text(strip=True)
                        if any(keyword in text_content.lower() for keyword in ['vs', 'v ', 'ticket', 'sale', 'match']):
                            ticket_info = {
                                'fixture': text_content,
                                'date': '',
                                'time': '',
                                'venue': 'Brentford Community Stadium',
                                'price': '',
                                'availability': '',
                                'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                            }
                            ticket_data.append(ticket_info)
                    break
                    
        except Exception as e:
            logger.warning(f"Error extracting by CSS selectors: {e}")
        
        return ticket_data
    
    def extract_by_text_patterns(self, soup):
        """Extract data using text pattern matching"""
        ticket_data = []
        
        try:
            # Get all text content
            text_content = soup.get_text()
            
            # Look for patterns like "vs Team Name" or "v Team Name"
            fixture_patterns = [
                r'vs\s+([A-Za-z\s]+)',
                r'v\s+([A-Za-z\s]+)',
                r'against\s+([A-Za-z\s]+)'
            ]
            
            for pattern in fixture_patterns:
                matches = re.findall(pattern, text_content, re.IGNORECASE)
                for match in matches:
                    logger.info(f"Found potential fixture: {match}")
                    # Create basic ticket info
                    ticket_info = {
                        'fixture': f"vs {match.strip()}",
                        'date': '',
                        'time': '',
                        'venue': 'Brentford Community Stadium',
                        'price': '',
                        'availability': '',
                        'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    ticket_data.append(ticket_info)
            
        except Exception as e:
            logger.warning(f"Error extracting by text patterns: {e}")
        
        return ticket_data
    
    def export_to_csv(self, ticket_data, filename="brentford_tickets.csv"):
        """Export ticket data to CSV"""
        if not ticket_data:
            logger.warning("No data to export")
            return False
        
        try:
            fieldnames = ticket_data[0].keys()
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(ticket_data)
            
            logger.info(f"✓ Data exported to {filename}")
            logger.info(f"  Total entries: {len(ticket_data)}")
            logger.info(f"  Columns: {', '.join(fieldnames)}")
            
            # Show sample data
            print("\nSample entries:")
            for i, entry in enumerate(ticket_data[:3]):
                print(f"\nEntry {i+1}:")
                for key, value in entry.items():
                    print(f"  {key}: {value}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return False
    
    def run(self):
        """Run the Brentford ticket scraper"""
        print("Brentford FC Ticket Information Scraper")
        print("=" * 50)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Fetch page
        soup = self.fetch_page()
        if not soup:
            print("Failed to fetch page")
            return False
        
        # Save raw HTML for inspection
        with open("brentford_page_source.html", "w", encoding="utf-8") as f:
            f.write(str(soup))
        print("✓ Raw HTML saved to brentford_page_source.html for inspection")
        
        # Extract data
        ticket_data = self.extract_ticket_data(soup)
        
        if ticket_data:
            # Export to CSV
            success = self.export_to_csv(ticket_data)
            if success:
                print("\n✓ Scraping completed successfully!")
                return True
            else:
                print("\n✗ Failed to export data")
                return False
        else:
            print("\n⚠ No ticket data found")
            print("This might be normal if the page structure is different")
            print("Check brentford_page_source.html to see the page structure")
            return False

def main():
    """Main function"""
    scraper = BrentfordTicketScraper()
    success = scraper.run()
    
    if success:
        print("\n🎉 Success! Check brentford_tickets.csv for the extracted data.")
    else:
        print("\n❌ Scraping failed. Check the output above for details.")
    
    return success

if __name__ == "__main__":
    main()
