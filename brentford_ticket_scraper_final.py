#!/usr/bin/env python3
"""
Improved Brentford FC Ticket Scraper

This script extracts ticket information from Brentford FC's ticket information page
using their specific page structure with FixtureTicketingModule components.
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
from datetime import datetime
from typing import List, Dict, Optional
import re

class BrentfordImprovedScraper:
    """Improved Brentford FC ticket scraper for their specific page structure"""
    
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
            print(f"Fetching: {self.url}")
            response = self.session.get(self.url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f"Error fetching page: {e}")
            return None
    
    def extract_ticket_data(self, soup):
        """Extract ticket data from FixtureTicketingModule components"""
        ticket_data = []
        
        try:
            # Look for FixtureTicketingModule components
            fixture_modules = soup.find_all('div', {'data-component': 'FixtureTicketingModule'})
            print(f"Found {len(fixture_modules)} FixtureTicketingModule components")
            
            for i, module in enumerate(fixture_modules):
                props_attr = module.get('data-props')
                if props_attr:
                    try:
                        props = json.loads(props_attr)
                        print(f"Processing fixture {i+1}: {props.get('title', 'Unknown')}")
                        
                        # Extract fixture information
                        fixture_info = self.parse_fixture_props(props)
                        if fixture_info:
                            ticket_data.extend(fixture_info)
                            
                    except json.JSONDecodeError as e:
                        print(f"Error parsing JSON props: {e}")
                        continue
            
            print(f"Extracted {len(ticket_data)} ticket entries")
            return ticket_data
            
        except Exception as e:
            print(f"Error extracting ticket data: {e}")
            return []
    
    def parse_fixture_props(self, props):
        """Parse fixture properties into ticket data"""
        ticket_entries = []
        
        try:
            # Extract basic fixture information
            title = props.get('title', '')
            opposition_name = props.get('oppositionName', '')
            fixture_date = props.get('fixtureDate', '')
            competition = props.get('competition', '')
            category = props.get('category', '')
            sale_status = props.get('saleStatus', '')
            is_home = props.get('isHomeFixture', True)
            
            # Parse fixture date
            match_date, match_time = self.parse_fixture_date(fixture_date)
            
            # Determine venue
            venue = "Brentford Community Stadium" if is_home else f"{opposition_name} Stadium"
            
            # Extract category sale dates
            categories = [
                ('category1Label', 'category1OnSaleDate'),
                ('category2Label', 'category2OnSaleDate'),
                ('category3Label', 'category3OnSaleDate'),
                ('category4Label', 'category4OnSaleDate')
            ]
            
            for label_key, date_key in categories:
                label = props.get(label_key, '')
                sale_date = props.get(date_key, '')
                
                if label and sale_date and sale_date != '0001-01-01T00:00:00+00:00':
                    # Parse sale date
                    sale_date_parsed, sale_time_parsed = self.parse_sale_date(sale_date)
                    
                    entry = {
                        'fixture': title,
                        'opponent': opposition_name,
                        'match_date': match_date,
                        'match_time': match_time,
                        'venue': venue,
                        'competition': competition,
                        'category': category,
                        'membership_tier': label,
                        'sale_date': sale_date_parsed,
                        'sale_time': sale_time_parsed,
                        'sale_status': sale_status,
                        'is_home': is_home,
                        'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    ticket_entries.append(entry)
                    print(f"  - {label}: {sale_date_parsed} at {sale_time_parsed}")
        
        except Exception as e:
            print(f"Error parsing fixture props: {e}")
        
        return ticket_entries
    
    def parse_fixture_date(self, date_string):
        """Parse fixture date string"""
        try:
            if not date_string:
                return '', ''
            
            # Parse ISO date string like "2025-09-27T12:30:00"
            from datetime import datetime
            dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            
            # Format date and time
            date_formatted = dt.strftime('%A %d %B %Y')
            time_formatted = dt.strftime('%H:%M')
            
            return date_formatted, time_formatted
            
        except Exception as e:
            print(f"Error parsing fixture date '{date_string}': {e}")
            return date_string, ''
    
    def parse_sale_date(self, date_string):
        """Parse sale date string"""
        try:
            if not date_string or date_string == '0001-01-01T00:00:00+00:00':
                return '', ''
            
            # Parse ISO date string like "2025-08-28T13:00:00+00:00"
            from datetime import datetime
            dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            
            # Format date and time
            date_formatted = dt.strftime('%A %d %B %Y')
            time_formatted = dt.strftime('%H:%M')
            
            return date_formatted, time_formatted
            
        except Exception as e:
            print(f"Error parsing sale date '{date_string}': {e}")
            return date_string, ''
    
    def export_to_csv(self, ticket_data, filename="brentford_tickets_improved.csv"):
        """Export ticket data to CSV"""
        if not ticket_data:
            print("No data to export")
            return False
        
        try:
            fieldnames = ticket_data[0].keys()
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(ticket_data)
            
            print(f"✓ Data exported to {filename}")
            print(f"  Total entries: {len(ticket_data)}")
            print(f"  Columns: {', '.join(fieldnames)}")
            
            # Show sample data
            print("\nSample entries:")
            for i, entry in enumerate(ticket_data[:3]):
                print(f"\nEntry {i+1}:")
                for key, value in entry.items():
                    print(f"  {key}: {value}")
            
            return True
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    def run(self):
        """Run the improved Brentford scraper"""
        print("Brentford FC Ticket Scraper - Improved Version")
        print("=" * 50)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Fetch page
        soup = self.fetch_page()
        if not soup:
            print("Failed to fetch page")
            return False
        
        # Save raw HTML for inspection
        with open("brentford_page_source_improved.html", "w", encoding="utf-8") as f:
            f.write(str(soup))
        print("✓ Raw HTML saved to brentford_page_source_improved.html for inspection")
        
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
            return False

def main():
    """Main function"""
    scraper = BrentfordImprovedScraper()
    success = scraper.run()
    
    if success:
        print("\n🎉 Success! Check brentford_tickets_improved.csv for the extracted data.")
    else:
        print("\n❌ Scraping failed. Check the output above for details.")
    
    return success

if __name__ == "__main__":
    main()
