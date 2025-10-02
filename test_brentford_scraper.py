#!/usr/bin/env python3
"""
Test script for Brentford FC Ticket Scraper
"""

import sys
import os
import csv
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from brentford_ticket_scraper import BrentfordTicketScraper

def test_brentford_scraper():
    """Test the Brentford scraper and export data"""
    print("Testing Brentford FC Ticket Scraper...")
    print("=" * 50)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        scraper = BrentfordTicketScraper()
        
        # Fetch page content
        print("1. Fetching page content...")
        soup = scraper.fetch_page()
        if not soup:
            print("   ✗ Failed to fetch page content")
            return False
        print("   ✓ Page content fetched successfully")
        
        # Extract ticket data
        print("2. Extracting ticket data...")
        ticket_data = scraper.extract_ticket_data(soup)
        print(f"   Found {len(ticket_data)} ticket entries")
        
        if ticket_data:
            # Export to CSV
            print("3. Exporting data to CSV...")
            success = scraper.export_to_csv(ticket_data, "brentford_tickets_test.csv")
            if success:
                print("   ✓ Brentford scraper test completed successfully")
                return True
            else:
                print("   ✗ Failed to export data")
                return False
        else:
            print("   ⚠ No ticket data extracted")
            print("   This might be normal if the page structure is different")
            print("   Check brentford_page_source.html to see the page structure")
            return False
        
    except Exception as e:
        print(f"   ✗ Error in Brentford scraper test: {e}")
        return False

def main():
    """Main test function"""
    print("Brentford FC Ticket Scraper - Test Suite")
    print("=" * 50)
    
    # Test Brentford scraper
    brentford_success = test_brentford_scraper()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary:")
    print(f"Brentford Scraper: {'✓ SUCCESS' if brentford_success else '✗ FAILED'}")
    
    if brentford_success:
        print("\n✓ Brentford scraper is working!")
        print("Check the generated CSV files:")
        print("  - brentford_tickets_test.csv")
        print("\nAlso check brentford_page_source.html to see the raw page structure")
    else:
        print("\n✗ Brentford scraper tests failed. This could mean:")
        print("  - The page structure is different than expected")
        print("  - The page requires JavaScript to load content")
        print("  - There might be anti-bot measures")
        print("  - The page might not have ticket data in the expected format")
    
    return brentford_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
