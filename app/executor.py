from playwright.sync_api import sync_playwright
import os
import time

def main():
    with sync_playwright() as p:
        # Launch browser in non-headless mode to see the automation
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context()
        page = context.new_page()

        # Navigate to the login page
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        login_url = f"file://{base_path}/test_page/index.html"
        
        print(f"Opening landing page: {login_url}")
        page.goto(login_url)
        
        # Wait for page to load
        page.wait_for_load_state("networkidle")
        time.sleep(1)
        
        # Click the "Log in" button on the landing page
        print("Clicking 'Log in' button...")
        page.click("a.btn-primary")
        
        # Wait for login page to load
        page.wait_for_load_state("networkidle")
        time.sleep(1)
        
        print("Filling in login credentials...")
        # Fill in the email field
        page.fill("input#username", "demo@mailflow.app")
        
        # Fill in the password field
        page.fill("input#password", "password123")
        
        time.sleep(0.5)
        
        # Click the Sign In button
        print("Clicking 'Sign In' button...")
        page.click("button#loginBtn")
        
        # Wait for navigation to dashboard
        print("Waiting for dashboard to load...")
        page.wait_for_url("**/dashboard.html", timeout=5000)
        page.wait_for_load_state("networkidle")
        
        # Verify we're on the dashboard
        time.sleep(2)
        if "dashboard.html" in page.url:
            print("✓ Successfully logged in and navigated to dashboard!")
            print(f"Current URL: {page.url}")
            
            # Check for dashboard elements
            if page.is_visible("text=Total Subscribers"):
                print("✓ Dashboard content loaded successfully")
        else:
            print("✗ Failed to reach dashboard")
        
        # Test all clickable elements on the dashboard
        print("\n" + "="*60)
        print("TESTING DASHBOARD FUNCTIONAL BUTTONS")
        print("="*60 + "\n")
        
        # Test sidebar navigation links
        print("Testing Sidebar Navigation:")
        
        # Test Campaigns link
        try:
            original_url = page.url
            campaigns_link = page.locator("a.nav-link[href='campaigns.html']")
            if campaigns_link.is_visible():
                campaigns_link.click()
                time.sleep(1)
                if "campaigns.html" in page.url:
                    print(f"  ✓ Campaigns link: FUNCTIONAL (navigated to campaigns page)")
                    # Go back to dashboard
                    page.click("a.nav-link[href='dashboard.html']")
                    time.sleep(1)
                else:
                    print(f"  ✗ Campaigns link: INACTIVE (clicked but no navigation occurred)")
            else:
                print(f"  ✗ Campaigns link: NOT VISIBLE")
        except Exception as e:
            print(f"  ✗ Campaigns link: ERROR - {str(e)}")
        
        # Test Subscribers link
        try:
            subscribers_link = page.locator("a.nav-link[href='subscribers.html']")
            if subscribers_link.is_visible():
                subscribers_link.click()
                time.sleep(1)
                if "subscribers.html" in page.url:
                    print(f"  ✓ Subscribers link: FUNCTIONAL (navigated to subscribers page)")
                    # Go back to dashboard
                    page.click("a.nav-link[href='dashboard.html']")
                    time.sleep(1)
                else:
                    print(f"  ✗ Subscribers link: INACTIVE (clicked but no navigation occurred)")
            else:
                print(f"  ✗ Subscribers link: NOT VISIBLE")
        except Exception as e:
            print(f"  ✗ Subscribers link: ERROR - {str(e)}")
        
        # Test Analytics link (likely inactive/placeholder)
        try:
            analytics_link = page.locator("a.nav-link:has-text('Analytics')")
            if analytics_link.is_visible():
                original_url = page.url
                analytics_link.click()
                time.sleep(1)
                new_url = page.url
                if new_url != original_url and "analytics" in new_url.lower():
                    print(f"  ✓ Analytics link: FUNCTIONAL (navigated to analytics page)")
                else:
                    print(f"  ✗ Analytics link: INACTIVE (clicked but no action/navigation)")
            else:
                print(f"  ✗ Analytics link: NOT VISIBLE")
        except Exception as e:
            print(f"  ✗ Analytics link: ERROR - {str(e)}")
        
        # Test Settings link (likely inactive/placeholder)
        try:
            settings_link = page.locator("a.nav-link:has-text('Settings')")
            if settings_link.is_visible():
                original_url = page.url
                settings_link.click()
                time.sleep(1)
                new_url = page.url
                if new_url != original_url and "settings" in new_url.lower():
                    print(f"  ✓ Settings link: FUNCTIONAL (navigated to settings page)")
                else:
                    print(f"  ✗ Settings link: INACTIVE (clicked but no action/navigation)")
            else:
                print(f"  ✗ Settings link: NOT VISIBLE")
        except Exception as e:
            print(f"  ✗ Settings link: ERROR - {str(e)}")
        
        # Make sure we're back on dashboard
        if "dashboard.html" not in page.url:
            page.goto(page.url.replace(page.url.split('/')[-1], 'dashboard.html'))
            time.sleep(1)
        
        # Test primary action button
        print("\nTesting Action Buttons:")
        try:
            new_campaign_btn = page.locator("button:has-text('New Campaign')")
            if new_campaign_btn.is_visible():
                original_url = page.url
                # Check if any modal or overlay appears, or URL changes
                new_campaign_btn.click()
                time.sleep(1)
                
                # Check for modal/dialog
                has_modal = page.locator("dialog, .modal, [role='dialog']").is_visible()
                url_changed = page.url != original_url
                
                if has_modal or url_changed:
                    print(f"  ✓ '+ New Campaign' button: FUNCTIONAL (triggered action)")
                    # Close modal if present
                    if has_modal:
                        page.keyboard.press("Escape")
                else:
                    print(f"  ✗ '+ New Campaign' button: INACTIVE (clicked but no action)")
            else:
                print(f"  ✗ '+ New Campaign' button: NOT VISIBLE")
        except Exception as e:
            print(f"  ✗ '+ New Campaign' button: ERROR - {str(e)}")
        
        # Test "View All" link in Recent Campaigns section
        print("\nTesting Table Links:")
        try:
            view_all_link = page.locator("a:has-text('View All')")
            if view_all_link.is_visible():
                original_url = page.url
                view_all_link.click()
                time.sleep(1)
                if page.url != original_url:
                    print(f"  ✓ 'View All' link: FUNCTIONAL (navigated to {page.url.split('/')[-1]})")
                    # Go back if needed
                    if "dashboard.html" not in page.url:
                        page.click("a.nav-link[href='dashboard.html']")
                        time.sleep(1)
                else:
                    print(f"  ✗ 'View All' link: INACTIVE (clicked but no navigation)")
            else:
                print(f"  ✗ 'View All' link: NOT VISIBLE")
        except Exception as e:
            print(f"  ✗ 'View All' link: ERROR - {str(e)}")
        
        # Test clicking on Campaigns page
        print("\n" + "="*60)
        print("TESTING CAMPAIGNS PAGE FUNCTIONAL BUTTONS")
        print("="*60 + "\n")
        try:
            print("Navigating to Campaigns page...")
            page.click("a.nav-link[href='campaigns.html']")
            page.wait_for_load_state("networkidle")
            time.sleep(1)
            
            if "campaigns.html" in page.url:
                print("✓ On Campaigns page\n")
                
                # Test Create Campaign button
                try:
                    create_btn = page.locator("button:has-text('Create Campaign')")
                    if create_btn.is_visible():
                        original_url = page.url
                        create_btn.click()
                        time.sleep(1)
                        
                        has_modal = page.locator("dialog, .modal, [role='dialog']").is_visible()
                        url_changed = page.url != original_url
                        
                        if has_modal or url_changed:
                            print(f"  ✓ '+ Create Campaign' button: FUNCTIONAL")
                            if has_modal:
                                page.keyboard.press("Escape")
                        else:
                            print(f"  ✗ '+ Create Campaign' button: INACTIVE (no action)")
                    else:
                        print(f"  ✗ '+ Create Campaign' button: NOT VISIBLE")
                except Exception as e:
                    print(f"  ✗ '+ Create Campaign' button: ERROR - {str(e)}")
                
                # Test action buttons in table (Report, Edit, Pause)
                print("\nTesting Campaign Table Action Buttons:")
                try:
                    action_buttons = page.locator("button.btn-outline")
                    count = action_buttons.count()
                    
                    for i in range(min(count, 4)):  # Test first 4 buttons
                        try:
                            btn = action_buttons.nth(i)
                            btn_text = btn.text_content().strip()
                            original_url = page.url
                            
                            btn.click()
                            time.sleep(0.5)
                            
                            has_modal = page.locator("dialog, .modal, [role='dialog']").is_visible()
                            url_changed = page.url != original_url
                            content_changed = page.locator(".toast, .notification, .alert").is_visible()
                            
                            if has_modal or url_changed or content_changed:
                                print(f"  ✓ '{btn_text}' button: FUNCTIONAL")
                                if has_modal:
                                    page.keyboard.press("Escape")
                                    time.sleep(0.3)
                            else:
                                print(f"  ✗ '{btn_text}' button: INACTIVE (no action)")
                        except Exception as e:
                            print(f"  ✗ Button {i+1}: ERROR - {str(e)}")
                except Exception as e:
                    print(f"  ✗ Action buttons: ERROR - {str(e)}")
            else:
                print(f"✗ Failed to navigate to Campaigns page")
        except Exception as e:
            print(f"✗ Error on Campaigns page: {str(e)}")
        
        # Test clicking on Subscribers page
        print("\n" + "="*60)
        print("TESTING SUBSCRIBERS PAGE FUNCTIONAL BUTTONS")
        print("="*60 + "\n")
        try:
            print("Navigating to Subscribers page...")
            page.click("a.nav-link[href='subscribers.html']")
            page.wait_for_load_state("networkidle")
            time.sleep(1)
            
            if "subscribers.html" in page.url:
                print("✓ On Subscribers page\n")
                
                # Test Export CSV button
                try:
                    export_btn = page.locator("button:has-text('Export CSV')")
                    if export_btn.is_visible():
                        original_url = page.url
                        
                        # Listen for download or check for action
                        export_btn.click()
                        time.sleep(1)
                        
                        has_modal = page.locator("dialog, .modal, [role='dialog']").is_visible()
                        url_changed = page.url != original_url
                        notification = page.locator(".toast, .notification, .alert").is_visible()
                        
                        if has_modal or url_changed or notification:
                            print(f"  ✓ 'Export CSV' button: FUNCTIONAL")
                        else:
                            print(f"  ✗ 'Export CSV' button: INACTIVE (no action/download)")
                    else:
                        print(f"  ✗ 'Export CSV' button: NOT VISIBLE")
                except Exception as e:
                    print(f"  ✗ 'Export CSV' button: ERROR - {str(e)}")
                
                # Test Add Subscriber button
                try:
                    add_btn = page.locator("button:has-text('Add Subscriber')")
                    if add_btn.is_visible():
                        original_url = page.url
                        add_btn.click()
                        time.sleep(1)
                        
                        has_modal = page.locator("dialog, .modal, [role='dialog']").is_visible()
                        url_changed = page.url != original_url
                        
                        if has_modal or url_changed:
                            print(f"  ✓ '+ Add Subscriber' button: FUNCTIONAL")
                            if has_modal:
                                page.keyboard.press("Escape")
                        else:
                            print(f"  ✗ '+ Add Subscriber' button: INACTIVE (no action)")
                    else:
                        print(f"  ✗ '+ Add Subscriber' button: NOT VISIBLE")
                except Exception as e:
                    print(f"  ✗ '+ Add Subscriber' button: ERROR - {str(e)}")
                
                # Test search input
                print("\nTesting Search Functionality:")
                try:
                    search_input = page.locator("input[placeholder*='Search']")
                    if search_input.is_visible():
                        original_html = page.locator("tbody").inner_html()
                        search_input.fill("sarah")
                        time.sleep(0.5)
                        new_html = page.locator("tbody").inner_html()
                        
                        if original_html != new_html:
                            print(f"  ✓ Search input: FUNCTIONAL (content filtered)")
                        else:
                            print(f"  ✗ Search input: INACTIVE (no filtering occurs)")
                    else:
                        print(f"  ✗ Search input: NOT VISIBLE")
                except Exception as e:
                    print(f"  ✗ Search input: ERROR - {str(e)}")
            else:
                print(f"✗ Failed to navigate to Subscribers page")
        except Exception as e:
            print(f"✗ Error on Subscribers page: {str(e)}")
        
        # Test Sign Out button
        print("\n" + "="*60)
        print("TESTING SIGN OUT FUNCTIONALITY")
        print("="*60 + "\n")
        try:
            sign_out_btn = page.locator("a.btn-outline:has-text('Sign Out')")
            if sign_out_btn.is_visible():
                current_url = page.url
                sign_out_btn.click()
                time.sleep(1)
                
                if "index.html" in page.url or "login.html" in page.url:
                    print(f"  ✓ 'Sign Out' button: FUNCTIONAL (logged out and redirected)")
                else:
                    print(f"  ✗ 'Sign Out' button: INACTIVE (clicked but still on {page.url.split('/')[-1]})")
            else:
                print(f"  ✗ 'Sign Out' button: NOT VISIBLE")
        except Exception as e:
            print(f"  ✗ 'Sign Out' button: ERROR - {str(e)}")
        
        print("\n" + "="*60)
        print("TEST SUMMARY COMPLETE")
        print("="*60 + "\n")
        
        # Keep browser open for a few seconds to see the result
        time.sleep(3)
        
        browser.close()
        print("Test completed!")

if __name__ == "__main__":
    main()
