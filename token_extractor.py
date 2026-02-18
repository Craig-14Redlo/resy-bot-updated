#!/usr/bin/env python3
"""
Resy Token Extractor - Capture fresh auth tokens from browser

Since Resy's API requires developer accounts now, this tool helps you
get fresh tokens from your logged-in browser session.

Usage:
    python token_extractor.py
    
Then use the captured tokens in your .env file.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Error: playwright not installed. Run: pip install playwright")
    exit(1)


class TokenExtractor:
    """Extract auth tokens from Resy browser session."""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.tokens = {}
        
    def start(self):
        """Start browser with network interception."""
        print("🌐 Starting browser for token capture...")
        self.playwright = sync_playwright().start()
        
        self.browser = self.playwright.chromium.launch(headless=False)
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        
        self.page = self.context.new_page()
        
        # Enable network interception to capture tokens
        self.page.on("request", self.capture_request)
        
    def capture_request(self, request):
        """Capture relevant tokens from API requests."""
        url = request.url
        headers = request.headers
        
        # Capture x-resy-auth-token
        if 'x-resy-auth-token' in headers:
            token = headers.get('x-resy-auth-token')
            if token and token != self.tokens.get('x-resy-auth-token'):
                self.tokens['x-resy-auth-token'] = token
                print(f"✅ Captured x-resy-auth-token: {token[:20]}...")
                
        # Capture authorization header
        if 'authorization' in headers:
            auth = headers.get('authorization', '')
            if 'ResyAPI' in auth and 'api_key' in auth:
                # Extract api_key from: ResyAPI api_key="xxx"
                import re
                match = re.search(r'api_key="([^"]+)"', auth)
                if match:
                    api_key = match.group(1)
                    if api_key != self.tokens.get('api_key'):
                        self.tokens['api_key'] = api_key
                        print(f"✅ Captured api_key: {api_key[:20]}...")
                        
    def go_to_resy(self):
        """Navigate to Resy and wait for user to interact."""
        print("\n📱 Please do the following in the browser:")
        print("   1. Log into your Resy account")
        print("   2. Search for any restaurant")
        print("   3. Open a few restaurant pages")
        print("   4. Press Enter here when done (tokens will be captured automatically)")
        print()
        
        self.page.goto("https://resy.com")
        
        try:
            input("Press Enter when you've finished browsing...")
        except:
            pass
            
        # Wait a bit more for any pending requests
        import time
        time.sleep(2)
        
    def save_tokens(self):
        """Save captured tokens to file."""
        if self.tokens:
            print("\n💾 Saving tokens...")
            
            # Save to JSON
            with open('captured_tokens.json', 'w') as f:
                json.dump(self.tokens, f, indent=2)
            print(f"   Saved to captured_tokens.json")
            
            # Save to .env format
            with open('.env.new', 'w') as f:
                f.write(f"RESY_AUTH_TOKEN={self.tokens.get('x-resy-auth_token', '')}\n")
                f.write(f"RESY_API_KEY={self.tokens.get('api_key', '')}\n")
            print(f"   Saved to .env.new")
            
            print("\n📝 Add to your .env file:")
            print(f"RESY_AUTH_TOKEN={self.tokens.get('x-resy-auth-token', 'NOT FOUND')}")
            print(f"RESY_API_KEY={self.tokens.get('api_key', 'NOT FOUND')}")
            
        else:
            print("\n⚠️ No tokens captured!")
            print("   Try browsing more pages on Resy")
            
    def close(self):
        """Clean up."""
        try:
            self.browser.close()
            self.playwright.stop()
        except:
            pass


def main():
    extractor = TokenExtractor()
    extractor.start()
    
    try:
        extractor.go_to_resy()
    finally:
        extractor.save_tokens()
        extractor.close()


if __name__ == '__main__':
    main()
