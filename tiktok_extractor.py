"""
TikTok Video Extractor - Extract videos from TikTok's Explore page
This script fetches video metadata from TikTok's explore page
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
import pandas as pd
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TikTokExtractor:
    """Extract videos from TikTok's explore page"""
    
    def __init__(self):
        self.base_url = "https://www.tiktok.com/explore"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.videos = []
    
    def extract_videos(self, num_videos=30):
        """
        Extract videos from TikTok explore page using web scraping
        
        Args:
            num_videos (int): Number of videos to extract (default: 30)
        
        Returns:
            list: List of video data dictionaries
        """
        try:
            logger.info(f"Starting extraction of {num_videos} videos...")
            
            # Fetch the explore page
            response = requests.get(self.base_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            # Parse HTML content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract video information from page data
            self._parse_page_data(soup, num_videos)
            
            logger.info(f"Successfully extracted {len(self.videos)} videos")
            return self.videos
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching TikTok page: {e}")
            return []
    
    def _parse_page_data(self, soup, num_videos):
        """Parse video data from page HTML"""
        try:
            # Look for script tags containing video data
            scripts = soup.find_all('script', {'id': 'SIGI_STATE'})
            
            if scripts:
                data = json.loads(scripts[0].string)
                # Navigate through the JSON structure to find videos
                self._extract_from_json(data, num_videos)
            else:
                logger.warning("Could not find video data in page")
        
        except (json.JSONDecodeError, KeyError, IndexError) as e:
            logger.error(f"Error parsing page data: {e}")
    
    def _extract_from_json(self, data, num_videos):
        """Extract video information from JSON data"""
        try:
            # This is a fallback approach - extract from page structure
            video_elements = data.get('ItemModule', {})
            
            for idx, (video_id, video_info) in enumerate(video_elements.items()):
                if idx >= num_videos:
                    break
                
                try:
                    video_data = {
                        'video_id': video_id,
                        'desc': video_info.get('desc', ''),
                        'create_time': video_info.get('createTime', ''),
                        'stats': video_info.get('stats', {}),
                        'author': video_info.get('author', ''),
                        'music': video_info.get('music', {}),
                        'extracted_at': datetime.now().isoformat()
                    }
                    self.videos.append(video_data)
                
                except Exception as e:
                    logger.warning(f"Error extracting video {video_id}: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error processing JSON data: {e}")
    
    def extract_with_selenium(self, num_videos=30):
        """
        Alternative method using Selenium for dynamic content loading
        Note: Requires ChromeDriver
        
        Args:
            num_videos (int): Number of videos to extract
        
        Returns:
            list: List of video data dictionaries
        """
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            logger.info("Starting Selenium-based extraction...")
            
            # Initialize Chrome driver
            options = webdriver.ChromeOptions()
            options.add_argument('--start-maximized')
            driver = webdriver.Chrome(options=options)
            
            try:
                driver.get(self.base_url)
                time.sleep(3)  # Wait for page load
                
                # Scroll to load more videos
                last_height = driver.execute_script("return document.body.scrollHeight")
                videos_loaded = 0
                
                while videos_loaded < num_videos:
                    # Scroll down
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
                    
                    # Extract video information
                    video_links = driver.find_elements(By.XPATH, "//a[@href[contains(., '/video/')]]")
                    videos_loaded = len(video_links)
                    
                    # Check if reached the end
                    new_height = driver.execute_script("return document.body.scrollHeight")
                    if new_height == last_height:
                        break
                    last_height = new_height
                
                # Extract data from loaded videos
                for link in video_links[:num_videos]:
                    try:
                        video_url = link.get_attribute('href')
                        video_data = {
                            'url': video_url,
                            'video_id': video_url.split('/video/')[-1],
                            'extracted_at': datetime.now().isoformat()
                        }
                        self.videos.append(video_data)
                    except Exception as e:
                        logger.warning(f"Error extracting video URL: {e}")
                
                logger.info(f"Extracted {len(self.videos)} videos using Selenium")
            
            finally:
                driver.quit()
            
            return self.videos
        
        except ImportError:
            logger.error("Selenium not installed. Install with: pip install selenium")
            return []
        except Exception as e:
            logger.error(f"Error during Selenium extraction: {e}")
            return []
    
    def save_to_json(self, filename='tiktok_videos.json'):
        """Save extracted videos to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.videos, f, indent=2, ensure_ascii=False)
            logger.info(f"Videos saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
    
    def save_to_csv(self, filename='tiktok_videos.csv'):
        """Save extracted videos to CSV file"""
        try:
            if not self.videos:
                logger.warning("No videos to save")
                return
            
            df = pd.DataFrame(self.videos)
            df.to_csv(filename, index=False, encoding='utf-8')
            logger.info(f"Videos saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
    
    def display_videos(self):
        """Display extracted videos in formatted output"""
        if not self.videos:
            logger.info("No videos extracted yet")
            return
        
        print(f"\n{'='*80}")
        print(f"Extracted {len(self.videos)} Videos from TikTok Explore Page")
        print(f"{'='*80}\n")
        
        for idx, video in enumerate(self.videos, 1):
            print(f"Video #{idx}")
            print(f"  Video ID: {video.get('video_id', 'N/A')}")
            print(f"  Description: {video.get('desc', 'N/A')[:100]}...")
            print(f"  Author: {video.get('author', 'N/A')}")
            print(f"  Extracted: {video.get('extracted_at', 'N/A')}")
            print(f"  {'─'*76}\n")


def main():
    """Main execution function"""
    print("TikTok Video Extractor")
    print("=" * 50)
    
    # Create extractor instance
    extractor = TikTokExtractor()
    
    # Extract videos (30 videos by default)
    videos = extractor.extract_videos(num_videos=30)
    
    if videos:
        # Display results
        extractor.display_videos()
        
        # Save to files
        extractor.save_to_json('tiktok_videos.json')
        extractor.save_to_csv('tiktok_videos.csv')
        
        print(f"\n✓ Successfully extracted {len(videos)} videos!")
        print(f"✓ Data saved to tiktok_videos.json and tiktok_videos.csv")
    else:
        print("✗ No videos extracted. Please check your internet connection.")


if __name__ == "__main__":
    main()
