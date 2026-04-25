#!/usr/bin/env python3
"""
Example: Quick SEO audit for miaoquai.com
"""

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.seo_toolkit import SEOScanner, generate_jsonld, jsonld_to_script

def main():
    # Example: Scan a website directory
    print("🦞 OpenClaw SEO Toolkit - Example Usage")
    print("=" * 50)
    
    # Create scanner
    base_url = "https://miaoquai.com"
    site_dir = "/var/www/miaoquai"  # Adjust to your actual path
    
    # Check if directory exists
    if os.path.exists(site_dir):
        scanner = SEOScanner(base_url, site_dir)
        pages = scanner.scan_directory()
        
        print(f"\n📊 Scanned {len(pages)} pages")
        
        # Generate report
        report = scanner.generate_report("markdown")
        print("\n" + report[:1000] + "..." if len(report) > 1000 else report)
        
        # Generate sitemap
        sitemap_path = os.path.join(site_dir, "sitemap_generated.xml")
        scanner.generate_sitemap(sitemap_path)
        print(f"\n🗺️ Sitemap saved: {sitemap_path}")
        
    else:
        print(f"⚠️ Directory not found: {site_dir}")
        print("Please adjust the path to your actual website directory.")
    
    # Demo: JSON-LD generation
    print("\n📝 JSON-LD Example:")
    schema = generate_jsonld(
        page_type="Article",
        name="OpenClaw SEO Toolkit 发布",
        description="一个为OpenClaw用户打造的SEO自动化工具",
        url="https://github.com/jingchang0623-crypto/openclaw-seo-toolkit",
        author="妙趣AI",
        datePublished="2026-04-26"
    )
    print(jsonld_to_script(schema))


if __name__ == "__main__":
    main()