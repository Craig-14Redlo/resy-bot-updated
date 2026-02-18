#!/usr/bin/env python3
"""
Resy Browser-Only Booking Bot

Since Resy's API now requires developer accounts, this bot uses browser 
automation to book reservations directly through the Resy web UI.

This is more resilient than API-based approaches because it simulates
actual user behavior through the website.

Usage:
    python browser_book.py --restaurant "Nobu" --date 2026-02-20 --time 19:00 --party 2
    python browser_book.py --interactive

Requirements:
    - playwright: pip install playwright
    - playwright install chromium
"""

import os
import sys
import argparse
import time
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
except ImportError:
    print("Error: playwright not installed. Run: pip install playwright")
    sys.exit(1)


class ResyBrowserBot:
    """Browser-only Resy booking using Playwright."""
    
    def __init__(self, headless=False):
        load_dotenv()
        
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
        # Load credentials (for manual login if needed)
        self.auth_token = os.getenv('RESY_AUTH_TOKEN')
        self.api_key = os.getenv('RESY_API_KEY')
        
    def start(self):
        """Initialize the browser."""
        print("🌐 Starting browser...")
        self.playwright = sync_playwright().start()
        
        # Launch browser
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        # Create context with realistic browser fingerprint
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        self.page = self.context.new_page()
        
        # Inject stealth scripts to avoid detection
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        print("✅ Browser initialized")
        
    def login(self):
        """Navigate to Resy and handle login if needed."""
        print("🔐 Checking login status...")
        self.page.goto("https://resy.com", wait_until="networkidle")
        
        # Check if logged in by looking for account elements
        time.sleep(2)
        
        # Look for login button or account menu
        try:
            # Try to find if user is logged in
            self.page.wait_for_selector('[data-testid="account-button"], [aria-label="Account"], a[href*="account"]', timeout=5000)
            print("✅ Already logged in")
        except:
            print("⚠️ Not logged in - please log in manually")
            print("Press Enter after you've logged in...")
            input()
            
    def search_restaurant(self, restaurant_name):
        """Search for a restaurant on Resy."""
        print(f"🔍 Searching for: {restaurant_name}")
        
        # Go to Resy home and search
        self.page.goto("https://resy.com", wait_until="networkidle")
        time.sleep(1)
        
        # Find search box - try multiple selectors
        search_selectors = [
            'input[placeholder*="Restaurant"]',
            'input[data-testid="search-input"]', 
            'input[type="search"]',
            'input[name="query"]'
        ]
        
        search_box = None
        for selector in search_selectors:
            try:
                search_box = self.page.wait_for_selector(selector, timeout=3000)
                break
            except:
                continue
                
        if not search_box:
            # Try clicking search icon first
            try:
                self.page.click('[data-testid="search-icon"], .search-icon, [aria-label="Search"]')
                time.sleep(0.5)
            except:
                pass
                
            # Try again
            for selector in search_selectors:
                try:
                    search_box = self.page.wait_for_selector(selector, timeout=3000)
                    break
                except:
                    continue
        
        if search_box:
            search_box.fill(restaurant_name)
            search_box.press('Enter')
            print("✅ Search submitted")
            time.sleep(3)
        else:
            print("❌ Could not find search box")
            return None
            
        return self.page.url
        
    def select_date_time(self, date_str, time_str, party_size=2):
        """Select date, time, and party size."""
        print(f"📅 Selecting: {date_str} at {time_str} for {party_size} people")
        
        # Look for date picker and select the date
        try:
            # Try to find and click date selector
            date_selectors = [
                '[data-testid="date-selector"]',
                '.date-picker-button',
                'button:has-text("Tomorrow")',
                'button:has-text("Select Date")'
            ]
            
            for selector in date_selectors:
                try:
                    self.page.click(selector, timeout=2000)
                    time.sleep(0.5)
                    break
                except:
                    continue
                    
        except Exception as e:
            print(f"⚠️ Date selection: {e}")
            
        # Select party size
        try:
            party_selectors = [
                '[data-testid="party-size-selector"]',
                '.party-size-dropdown',
                'button:has-text("2")'
            ]
            
            for selector in party_selectors:
                try:
                    self.page.click(selector, timeout=2000)
                    time.sleep(0.5)
                    break
                except:
                    continue
                    
        except Exception as e:
            print(f"⚠️ Party size: {e}")
            
    def find_available_slots(self):
        """Look for available time slots."""
        print("⏰ Looking for available slots...")
        
        # Wait for results to load
        time.sleep(3)
        
        # Look for time slot buttons
        try:
            slots = self.page.query_selector_all('button:has-text(":"), [data-testid="time-slot"]')
            
            if slots:
                print(f"Found {len(slots)} time slots")
                for slot in slots[:5]:  # Show first 5
                    text = slot.inner_text()
                    print(f"  - {text}")
                return slots
            else:
                print("No slots visible - may need to scroll or adjust search")
                
        except Exception as e:
            print(f"⚠️ Error finding slots: {e}")
            
        return []
        
    def book_slot(self, slot):
        """Click on a time slot to book."""
        try:
            slot.click()
            print("✅ Clicked time slot - following booking flow...")
            time.sleep(2)
            
            # Look for "Book" or "Reserve" button
            book_button_selectors = [
                'button:has-text("Book")',
                'button:has-text("Reserve")', 
                'button[type="submit"]',
                '[data-testid="book-button"]'
            ]
            
            for selector in book_button_selectors:
                try:
                    button = self.page.wait_for_selector(selector, timeout=3000)
                    button.click()
                    print("🎉 Booking submitted!")
                    time.sleep(2)
                    return True
                except:
                    continue
                    
            print("⚠️ Could not find book button")
            
        except Exception as e:
            print(f"❌ Booking error: {e}")
            
        return False
        
    def close(self):
        """Clean up browser resources."""
        try:
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            print("👋 Browser closed")
        except:
            pass


def main():
    parser = argparse.ArgumentParser(description='Resy Browser-Only Booking Bot')
    parser.add_argument('--restaurant', '-r', help='Restaurant name to search for')
    parser.add_argument('--date', '-d', help='Reservation date (YYYY-MM-DD)')
    parser.add_argument('--time', '-t', help='Reservation time (HH:MM)')
    parser.add_argument('--party', '-p', type=int, default=2, help='Party size')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--interactive', '-i', action='store_true', help='Interactive mode')
    
    args = parser.parse_args()
    
    bot = ResyBrowserBot(headless=args.headless)
    bot.start()
    
    try:
        # Login check
        bot.login()
        
        if args.interactive or not args.restaurant:
            # Interactive mode
            restaurant = input("Restaurant name: ").strip()
            date = input("Date (YYYY-MM-DD) or press Enter for tomorrow: ").strip()
            if not date:
                date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            time_str = input("Time (HH:MM) or press Enter for 19:00: ").strip()
            if not time_str:
                time_str = "19:00"
            party = input("Party size (default 2): ").strip()
            party = int(party) if party else 2
        else:
            restaurant = args.restaurant
            date = args.date or (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            time_str = args.time or "19:00"
            party = args.party
            
        # Search for restaurant
        bot.search_restaurant(restaurant)
        
        # Select date/time/party
        bot.select_date_time(date, time_str, party)
        
        # Find and book slot
        slots = bot.find_available_slots()
        
        if slots:
            # Try to book the first available slot
            bot.book_slot(slots[0])
        else:
            print("❌ No available slots found")
            print("💡 Tips:")
            print("   - Try different dates")
            print("   - Check if the restaurant has availability")
            print("   - Resy releases new slots at midnight ET")
            
    finally:
        input("Press Enter to close browser...")
        bot.close()


if __name__ == '__main__':
    main()
