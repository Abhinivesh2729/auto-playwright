from playwright.sync_api import sync_playwright
import os
import time
from urllib.parse import urljoin, urlparse
from datetime import datetime
import json

class WebsiteAnalyzer:
    def __init__(self, start_url, headless=False):
        self.start_url = start_url
        self.headless = headless
        self.visited_pages = set()
        self.visited_states = set()  # Track unique page states
        self.screenshots_dir = os.path.join(os.path.dirname(__file__), "screenshots")
        self.screenshot_count = 0
        self.interaction_log = []
        
        # Generic test credentials to try
        self.test_credentials = [
            {"username": "demo@mailflow.app", "password": "password123"},
            {"username": "admin", "password": "admin"},
            {"username": "test", "password": "test"},
            {"username": "demo", "password": "demo"}
        ]
        
        # Create screenshots directory if it doesn't exist
        os.makedirs(self.screenshots_dir, exist_ok=True)
        print(f"Screenshots will be saved to: {self.screenshots_dir}")
    
    def is_same_domain(self, url):
        """Check if URL belongs to the same domain/directory as start URL"""
        if url.startswith("file://"):
            # For file URLs, check if it's in the same directory
            start_path = urlparse(self.start_url).path
            url_path = urlparse(url).path
            start_dir = os.path.dirname(start_path)
            url_dir = os.path.dirname(url_path)
            return url_dir == start_dir
        else:
            # For HTTP URLs, check domain
            return urlparse(url).netloc == urlparse(self.start_url).netloc
    
    def get_page_state_id(self, page):
        """Generate a unique ID for the current page state"""
        try:
            url = page.url
            title = page.title()
            # Get a hash of visible content
            content_hash = page.evaluate("""
                () => {
                    const text = document.body.innerText.substring(0, 500);
                    return text;
                }
            """)
            return f"{url}_{title}_{hash(content_hash)}"
        except:
            return page.url
    
    def detect_and_handle_login_form(self, page):
        """Detect login forms and attempt to fill and submit them"""
        try:
            # Check for common login form patterns
            has_login_form = page.evaluate("""
                () => {
                    const emailInputs = document.querySelectorAll('input[type="email"], input[type="text"][name*="user"], input[name*="email"], input[id*="user"], input[id*="email"]');
                    const passwordInputs = document.querySelectorAll('input[type="password"]');
                    const submitButtons = document.querySelectorAll('button[type="submit"], input[type="submit"], button:has-text("sign in"), button:has-text("login")');
                    
                    return emailInputs.length > 0 && passwordInputs.length > 0 && submitButtons.length > 0;
                }
            """)
            
            if not has_login_form:
                return False
            
            print("     🔐 Login form detected! Attempting to authenticate...")
            
            # Try each credential set
            for cred in self.test_credentials:
                try:
                    current_url = page.url
                    
                    # Find and fill username/email field
                    username_selectors = [
                        'input[type="email"]',
                        'input[type="text"][name*="user"]',
                        'input[name*="email"]',
                        'input[id*="user"]',
                        'input[id*="email"]',
                        'input#username',
                        'input[name="username"]'
                    ]
                    
                    for selector in username_selectors:
                        if page.locator(selector).count() > 0:
                            page.fill(selector, cred["username"])
                            print(f"     ✓ Filled username: {cred['username']}")
                            break
                    
                    # Find and fill password field
                    page.fill('input[type="password"]', cred["password"])
                    print(f"     ✓ Filled password: {'*' * len(cred['password'])}")
                    
                    # Submit the form
                    submit_selectors = [
                        'button[type="submit"]',
                        'input[type="submit"]',
                        'button:has-text("sign in")',
                        'button:has-text("Sign In")',
                        'button:has-text("login")',
                        'button:has-text("Login")'
                    ]
                    
                    for selector in submit_selectors:
                        if page.locator(selector).count() > 0:
                            page.click(selector)
                            print(f"     ✓ Clicked submit button")
                            break
                    
                    # Wait for navigation or page change
                    time.sleep(2)
                    page.wait_for_load_state("networkidle", timeout=5000)
                    
                    # Check if we navigated away (successful login)
                    if page.url != current_url:
                        print(f"     ✅ Login successful! Navigated to: {page.url}")
                        self.interaction_log.append({
                            "action": "login",
                            "credentials": cred["username"],
                            "from_url": current_url,
                            "to_url": page.url,
                            "success": True
                        })
                        return True
                    
                except Exception as e:
                    print(f"     ✗ Login attempt failed: {str(e)}")
                    continue
            
            print("     ⚠️  All login attempts failed")
            return False
            
        except Exception as e:
            print(f"     ✗ Error handling login form: {str(e)}")
            return False
    
    def capture_full_page_screenshot(self, page, page_name):
        """Capture screenshot by scrolling through the entire page"""
        print(f"\n  📸 Capturing screenshots for: {page_name}")
        
        # Get page dimensions
        viewport_height = page.viewport_size['height']
        total_height = page.evaluate("document.documentElement.scrollHeight")
        
        print(f"     Page height: {total_height}px, Viewport: {viewport_height}px")
        
        # Capture full page screenshot
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.screenshot_count:03d}_{page_name}_fullpage_{timestamp}.png"
        filepath = os.path.join(self.screenshots_dir, filename)
        
        page.screenshot(path=filepath, full_page=True)
        self.screenshot_count += 1
        print(f"     ✓ Saved: {filename}")
        
        # Scroll back to top
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(0.2)
    
    def extract_all_navigation_elements(self, page):
        """Extract all possible navigation elements (links, buttons)"""
        elements = page.evaluate("""
            () => {
                const links = [];
                
                // Get all anchor tags with href
                document.querySelectorAll('a[href]').forEach(a => {
                    const href = a.href;
                    if (href && 
                        !href.startsWith('javascript:') && 
                        !href.startsWith('mailto:') && 
                        !href.startsWith('tel:') &&
                        !href.startsWith('#')) {
                        links.push({
                            type: 'link',
                            href: href,
                            text: a.innerText.trim().substring(0, 50)
                        });
                    }
                });
                
                // Get buttons with onclick that might navigate
                document.querySelectorAll('button[onclick], a[role="button"]').forEach(btn => {
                    const onclick = btn.getAttribute('onclick');
                    if (onclick && onclick.includes('location')) {
                        links.push({
                            type: 'button',
                            text: btn.innerText.trim().substring(0, 50)
                        });
                    }
                });
                
                // Remove duplicates
                const unique = [];
                const seen = new Set();
                links.forEach(link => {
                    const key = link.href || link.text;
                    if (!seen.has(key)) {
                        seen.add(key);
                        unique.push(link);
                    }
                });
                
                return unique;
            }
        """)
        return elements
    
    def get_page_name(self, url):
        """Generate a clean page name from URL"""
        if url.startswith("file://"):
            path = urlparse(url).path
            filename = os.path.basename(path)
            return filename.replace('.html', '').replace('.htm', '') or 'index'
        else:
            path = urlparse(url).path
            return path.strip('/').replace('/', '_') or 'index'
    
    def crawl_page(self, page, url, depth=0):
        """Recursively crawl and capture screenshots of a page"""
        if url in self.visited_pages or depth > 10:  # Prevent infinite loops
            return
        
        if not self.is_same_domain(url):
            print(f"  ⊘ Skipping external URL: {url}")
            return
        
        self.visited_pages.add(url)
        indent = "  " * depth
        
        try:
            print(f"\n{indent}{'='*60}")
            print(f"{indent}🌐 Visiting: {url}")
            print(f"{indent}{'='*60}")
            
            # Navigate to the page
            page.goto(url, wait_until="networkidle", timeout=10000)
            time.sleep(1)  # Wait for animations and dynamic content
            
            # Get page name
            page_name = self.get_page_name(url)
            
            # Check for and handle login forms
            login_handled = self.detect_and_handle_login_form(page)
            
            if login_handled:
                # Capture the page after login
                new_page_name = self.get_page_name(page.url)
                self.capture_full_page_screenshot(page, new_page_name)
                
                # Mark the new page as visited
                self.visited_pages.add(page.url)
            else:
                # Capture current page
                self.capture_full_page_screenshot(page, page_name)
            
            # Extract all navigation elements
            print(f"\n{indent}  🔍 Discovering navigation elements...")
            nav_elements = self.extract_all_navigation_elements(page)
            
            # Filter new URLs
            new_urls = []
            for elem in nav_elements:
                if elem.get('href'):
                    if elem['href'] not in self.visited_pages and self.is_same_domain(elem['href']):
                        new_urls.append(elem['href'])
            
            print(f"{indent}  Found {len(nav_elements)} navigation elements, {len(new_urls)} new pages")
            
            # Crawl new URLs
            for new_url in new_urls:
                self.crawl_page(page, new_url, depth + 1)
            
        except Exception as e:
            print(f"{indent}  ✗ Error processing {url}: {str(e)}")
    
    def analyze(self):
        """Main method to start the website analysis"""
        print("\n" + "="*70)
        print("🚀 INTELLIGENT WEBSITE ANALYZER STARTED")
        print("="*70)
        print(f"Target URL: {self.start_url}")
        print(f"Headless mode: {self.headless}")
        print(f"Screenshots directory: {self.screenshots_dir}")
        print("="*70 + "\n")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless, slow_mo=300)
            context = browser.new_context(viewport={'width': 1920, 'height': 1080})
            page = context.new_page()
            
            # Start crawling from the initial URL
            self.crawl_page(page, self.start_url)
            
            # Summary
            print("\n" + "="*70)
            print("✅ ANALYSIS COMPLETE")
            print("="*70)
            print(f"Total pages visited: {len(self.visited_pages)}")
            print(f"Total screenshots captured: {self.screenshot_count}")
            print(f"Screenshots saved to: {self.screenshots_dir}")
            
            if self.interaction_log:
                print("\n🔐 Authentication Events:")
                for log in self.interaction_log:
                    print(f"  • Logged in as '{log['credentials']}' - Success: {log['success']}")
            
            print("\n📄 Pages crawled:")
            for i, url in enumerate(sorted(self.visited_pages), 1):
                page_name = self.get_page_name(url)
                print(f"  {i}. {page_name}")
            print("="*70 + "\n")
            
            # Keep browser open briefly
            time.sleep(2)
            browser.close()


def main():
    # Website path - analyzer has NO prior knowledge of the structure
    website_url = "file:///Users/apple/Documents/projects/python/auto-playwright/test_page/index.html"
    
    # Create analyzer instance (headless=False for debugging)
    analyzer = WebsiteAnalyzer(website_url, headless=False)
    
    # Start analysis
    analyzer.analyze()


if __name__ == "__main__":
    main()
    
    def is_same_domain(self, url):
        """Check if URL belongs to the same domain/directory as start URL"""
        if url.startswith("file://"):
            # For file URLs, check if it's in the same directory
            start_path = urlparse(self.start_url).path
            url_path = urlparse(url).path
            start_dir = os.path.dirname(start_path)
            url_dir = os.path.dirname(url_path)
            return url_dir == start_dir
        else:
            # For HTTP URLs, check domain
            return urlparse(url).netloc == urlparse(self.start_url).netloc
    
    def capture_full_page_screenshot(self, page, page_name):
        """Capture screenshot by scrolling through the entire page"""
        print(f"\n  📸 Capturing screenshots for: {page_name}")
        
        # Get page dimensions
        viewport_height = page.viewport_size['height']
        total_height = page.evaluate("document.documentElement.scrollHeight")
        
        print(f"     Page height: {total_height}px, Viewport: {viewport_height}px")
        
        # Capture full page screenshot
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.screenshot_count:03d}_{page_name}_fullpage_{timestamp}.png"
        filepath = os.path.join(self.screenshots_dir, filename)
        
        page.screenshot(path=filepath, full_page=True)
        self.screenshot_count += 1
        print(f"     ✓ Saved: {filename}")
        
        # Also capture viewport screenshots while scrolling for better visibility
        scroll_position = 0
        scroll_step = viewport_height - 100  # Overlap for continuity
        section = 1
        
        while scroll_position < total_height:
            page.evaluate(f"window.scrollTo(0, {scroll_position})")
            time.sleep(0.3)  # Wait for any animations
            
            section_filename = f"{self.screenshot_count:03d}_{page_name}_section{section}_{timestamp}.png"
            section_filepath = os.path.join(self.screenshots_dir, section_filename)
            
            page.screenshot(path=section_filepath)
            self.screenshot_count += 1
            print(f"     ✓ Saved section {section}: {section_filename}")
            
            scroll_position += scroll_step
            section += 1
        
        # Scroll back to top
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(0.2)
    
    def extract_links(self, page):
        """Extract all clickable links from the current page"""
        links = page.evaluate("""
            () => {
                const anchors = Array.from(document.querySelectorAll('a[href]'));
                const buttons = Array.from(document.querySelectorAll('button[onclick], [role="link"]'));
                
                const hrefs = anchors.map(a => a.href).filter(href => href && !href.startsWith('javascript:') && !href.startsWith('mailto:') && !href.startsWith('tel:'));
                
                return [...new Set(hrefs)];
            }
        """)
        return links
    
    def get_page_name(self, url):
        """Generate a clean page name from URL"""
        if url.startswith("file://"):
            path = urlparse(url).path
            filename = os.path.basename(path)
            return filename.replace('.html', '').replace('.htm', '') or 'index'
        else:
            path = urlparse(url).path
            return path.strip('/').replace('/', '_') or 'index'
    
    def crawl_page(self, page, url, depth=0):
        """Recursively crawl and capture screenshots of a page"""
        if url in self.visited_pages or depth > 10:  # Prevent infinite loops
            return
        
        if not self.is_same_domain(url):
            print(f"  ⊘ Skipping external URL: {url}")
            return
        
        self.visited_pages.add(url)
        indent = "  " * depth
        
        try:
            print(f"\n{indent}{'='*60}")
            print(f"{indent}🌐 Visiting: {url}")
            print(f"{indent}{'='*60}")
            
            # Navigate to the page
            page.goto(url, wait_until="networkidle", timeout=10000)
            time.sleep(1)  # Wait for animations and dynamic content
            
            # Get page name
            page_name = self.get_page_name(url)
            
            # Capture screenshots
            self.capture_full_page_screenshot(page, page_name)
            
            # Extract all links
            print(f"\n{indent}  🔍 Discovering links...")
            links = self.extract_links(page)
            new_links = [link for link in links if link not in self.visited_pages]
            
            print(f"{indent}  Found {len(links)} total links, {len(new_links)} new")
            
            # Crawl new links
            for link in new_links:
                if self.is_same_domain(link):
                    self.crawl_page(page, link, depth + 1)
            
        except Exception as e:
            print(f"{indent}  ✗ Error processing {url}: {str(e)}")
    
    def analyze(self):
        """Main method to start the website analysis"""
        print("\n" + "="*70)
        print("🚀 WEBSITE ANALYZER STARTED")
        print("="*70)
        print(f"Target URL: {self.start_url}")
        print(f"Headless mode: {self.headless}")
        print(f"Screenshots directory: {self.screenshots_dir}")
        print("="*70 + "\n")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless, slow_mo=300)
            context = browser.new_context(viewport={'width': 1920, 'height': 1080})
            page = context.new_page()
            
            # Start crawling from the initial URL
            self.crawl_page(page, self.start_url)
            
            # Summary
            print("\n" + "="*70)
            print("✅ ANALYSIS COMPLETE")
            print("="*70)
            print(f"Total pages visited: {len(self.visited_pages)}")
            print(f"Total screenshots captured: {self.screenshot_count}")
            print(f"Screenshots saved to: {self.screenshots_dir}")
            print("\nPages crawled:")
            for i, url in enumerate(sorted(self.visited_pages), 1):
                page_name = self.get_page_name(url)
                print(f"  {i}. {page_name} - {url}")
            print("="*70 + "\n")
            
            # Keep browser open briefly
            time.sleep(2)
            browser.close()


def main():
    # Website path
    website_url = "file:///Users/apple/Documents/projects/python/auto-playwright/test_page/index.html"
    
    # Create analyzer instance (headless=False for debugging)
    analyzer = WebsiteAnalyzer(website_url, headless=False)
    
    # Start analysis
    analyzer.analyze()


if __name__ == "__main__":
    main()
