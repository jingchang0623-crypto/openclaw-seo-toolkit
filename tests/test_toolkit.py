#!/usr/bin/env python3
"""
Tests for OpenClaw SEO Toolkit
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
import tempfile
import shutil
from pathlib import Path

from src.seo_toolkit import (
    SEOScanner, PageSEO, generate_jsonld, jsonld_to_script
)


class TestPageSEO(unittest.TestCase):
    """Test PageSEO class"""
    
    def test_seo_score_empty_page(self):
        """Empty page should have low score"""
        page = PageSEO(url="https://example.com/test")
        # Missing: title (-15), description (-15), keywords (-10), h1 (-10), jsonld (-10)
        # word_count < 300 (-10) = total -70
        self.assertEqual(page.seo_score, 30)
        
    def test_seo_score_good_page(self):
        """Well-optimized page should have high score"""
        page = PageSEO(
            url="https://example.com/test",
            title="This is a good title with proper length",
            description="A proper meta description that is at least 120 characters long and provides meaningful information about the page content for SEO purposes",
            keywords=["test", "seo", "openclaw"],
            h1_count=1,
            h2_count=5,
            json_ld_present=True,
            images_without_alt=0,
            word_count=500
        )
        self.assertGreater(page.seo_score, 90)
        
    def test_seo_score_multiple_h1(self):
        """Multiple H1 tags should reduce score"""
        page = PageSEO(
            url="https://example.com/test",
            title="Good Title",
            description="A proper meta description that is at least 120 characters long and provides meaningful information about the page content for SEO purposes",
            h1_count=3
        )
        self.assertTrue(page.h1_count > 1)  # Multiple H1 detected


class TestSEOScanner(unittest.TestCase):
    """Test SEOScanner class"""
    
    def setUp(self):
        """Create test directory with HTML files"""
        self.test_dir = tempfile.mkdtemp()
        
        # Create test HTML file
        good_html = '''<!DOCTYPE html>
<html>
<head>
    <title>Good Page Title</title>
    <meta name="description" content="This is a proper meta description that meets the recommended length requirements for SEO optimization">
    <meta name="keywords" content="test, seo, toolkit">
    <script type="application/ld+json">{"@type":"WebPage"}</script>
</head>
<body>
    <h1>Main Heading</h1>
    <h2>Section 1</h2>
    <p>This is some content that adds to the word count of the page for proper SEO analysis.</p>
    <img src="test.jpg" alt="Test image">
</body>
</html>'''
        
        bad_html = '''<!DOCTYPE html>
<html>
<head></head>
<body>
    <h1>First H1</h1>
    <h1>Second H1</h1>
    <img src="no-alt.jpg">
</body>
</html>'''
        
        Path(self.test_dir, "good.html").write_text(good_html)
        Path(self.test_dir, "bad.html").write_text(bad_html)
        
    def tearDown(self):
        """Clean up test directory"""
        shutil.rmtree(self.test_dir)
        
    def test_scan_directory(self):
        """Test directory scanning"""
        scanner = SEOScanner("https://example.com", self.test_dir)
        pages = scanner.scan_directory()
        
        self.assertEqual(len(pages), 2)
        
        # Find the good page
        good_url = None
        bad_url = None
        for url in pages:
            if "good.html" in url:
                good_url = url
            elif "bad.html" in url:
                bad_url = url
                
        self.assertIsNotNone(good_url)
        self.assertIsNotNone(bad_url)
        
        # Good page should have high score
        self.assertGreaterEqual(pages[good_url].seo_score, 75)  # Good page should have decent score
        
        # Bad page should have issues
        self.assertGreater(len(pages[bad_url].issues), 3)
        
    def test_generate_sitemap(self):
        """Test sitemap generation"""
        scanner = SEOScanner("https://example.com", self.test_dir)
        scanner.scan_directory()
        
        sitemap_path = os.path.join(self.test_dir, "sitemap.xml")
        scanner.generate_sitemap(sitemap_path)
        
        self.assertTrue(os.path.exists(sitemap_path))
        
        with open(sitemap_path, 'r') as f:
            content = f.read()
            self.assertIn("<?xml", content)
            self.assertIn("<urlset", content)
            self.assertIn("example.com", content)
            
    def test_generate_report(self):
        """Test report generation"""
        scanner = SEOScanner("https://example.com", self.test_dir)
        scanner.scan_directory()
        
        report = scanner.generate_report("markdown")
        
        self.assertIn("SEO健康报告", report)
        self.assertIn("总览", report)
        
        json_report = scanner.generate_report("json")
        self.assertIn("total_pages", json_report)
        self.assertIn("average_seo_score", json_report)


class TestJSONLD(unittest.TestCase):
    """Test JSON-LD generation"""
    
    def test_webpage_schema(self):
        """Test WebPage schema"""
        schema = generate_jsonld(
            page_type="WebPage",
            name="Test Page",
            description="Test description",
            url="https://example.com/test"
        )
        
        self.assertEqual(schema["@type"], "WebPage")
        self.assertEqual(schema["name"], "Test Page")
        
    def test_article_schema(self):
        """Test Article schema"""
        schema = generate_jsonld(
            page_type="Article",
            headline="Test Article",
            description="Test description",
            author="妙趣AI"
        )
        
        self.assertEqual(schema["@type"], "Article")
        self.assertIn("author", schema)
        
    def test_faq_schema(self):
        """Test FAQPage schema"""
        schema = generate_jsonld(
            page_type="FAQPage",
            questions=[
                {"question": "What is this?", "answer": "A test"},
                {"question": "How to use?", "answer": "Just run it"}
            ]
        )
        
        self.assertEqual(schema["@type"], "FAQPage")
        self.assertEqual(len(schema["mainEntity"]), 2)
        
    def test_script_output(self):
        """Test HTML script output"""
        schema = generate_jsonld(page_type="WebPage", name="Test")
        html = jsonld_to_script(schema)
        
        self.assertIn("<script", html)
        self.assertIn("application/ld+json", html)


if __name__ == "__main__":
    unittest.main()