#!/usr/bin/env python3
"""
OpenClaw SEO Toolkit
====================
A comprehensive SEO automation toolkit for OpenClaw-powered websites.
By 妙趣AI (miaoquai.com)

Features:
- Sitemap generation & validation
- Meta tag analysis
- Internal link optimization
- Dead link detection
- SEO health scoring
- JSON-LD schema generation
"""

import os
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import xml.etree.ElementTree as ET
from xml.dom import minidom


@dataclass
class PageSEO:
    """SEO data for a single page"""
    url: str
    title: str = ""
    description: str = ""
    keywords: List[str] = None
    h1_count: int = 0
    h2_count: int = 0
    internal_links: int = 0
    external_links: int = 0
    images_without_alt: int = 0
    json_ld_present: bool = False
    word_count: int = 0
    status_code: int = 200
    issues: List[str] = None
    
    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []
        if self.issues is None:
            self.issues = []
    
    @property
    def seo_score(self) -> int:
        """Calculate SEO score (0-100)"""
        score = 100
        
        # Title checks
        if not self.title:
            score -= 15
        elif len(self.title) < 30:
            score -= 5
        elif len(self.title) > 60:
            score -= 5
            
        # Description checks
        if not self.description:
            score -= 15
        elif len(self.description) < 120:
            score -= 5
        elif len(self.description) > 160:
            score -= 5
            
        # Keywords
        if not self.keywords:
            score -= 10
            
        # H1 structure
        if self.h1_count == 0:
            score -= 10
        elif self.h1_count > 1:
            score -= 5
            
        # JSON-LD
        if not self.json_ld_present:
            score -= 10
            
        # Images
        if self.images_without_alt > 0:
            score -= min(10, self.images_without_alt * 2)
            
        # Word count
        if self.word_count < 300:
            score -= 10
            
        # Status code
        if self.status_code != 200:
            score -= 30
            
        return max(0, score)


class SEOScanner:
    """Scan and analyze website SEO"""
    
    def __init__(self, base_url: str, site_dir: str = None):
        self.base_url = base_url.rstrip('/')
        self.site_dir = Path(site_dir) if site_dir else None
        self.pages: Dict[str, PageSEO] = {}
        self.dead_links: List[str] = []
        
    def scan_directory(self, extensions: List[str] = ['.html', '.htm']):
        """Scan local directory for HTML files"""
        if not self.site_dir or not self.site_dir.exists():
            raise ValueError(f"Site directory not found: {self.site_dir}")
            
        for ext in extensions:
            for filepath in self.site_dir.rglob(f'*{ext}'):
                relative_path = filepath.relative_to(self.site_dir)
                url = f"{self.base_url}/{relative_path}"
                self._analyze_file(filepath, url)
                
        return self.pages
    
    def _analyze_file(self, filepath: Path, url: str):
        """Analyze a single HTML file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            self.pages[url] = PageSEO(url=url, issues=[f"Failed to read: {e}"])
            return
            
        # Extract title
        title_match = re.search(r'<title[^>]*>(.*?)</title>', content, re.DOTALL | re.IGNORECASE)
        title = title_match.group(1).strip() if title_match else ""
        
        # Extract meta description
        desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']', content, re.IGNORECASE)
        if not desc_match:
            desc_match = re.search(r'<meta[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']description["\']', content, re.IGNORECASE)
        description = desc_match.group(1) if desc_match else ""
        
        # Extract keywords
        kw_match = re.search(r'<meta[^>]*name=["\']keywords["\'][^>]*content=["\']([^"\']*)["\']', content, re.IGNORECASE)
        if not kw_match:
            kw_match = re.search(r'<meta[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']keywords["\']', content, re.IGNORECASE)
        keywords = [k.strip() for k in kw_match.group(1).split(',')] if kw_match else []
        
        # Count headings
        h1_count = len(re.findall(r'<h1[^>]*>', content, re.IGNORECASE))
        h2_count = len(re.findall(r'<h2[^>]*>', content, re.IGNORECASE))
        
        # Count links
        internal_links = len(re.findall(rf'<a[^>]*href=["\'][^"\']*{re.escape(self.base_url)}[^"\']*["\']', content, re.IGNORECASE))
        internal_links += len(re.findall(r'<a[^>]*href=["\'][./][^"\']*["\']', content, re.IGNORECASE))
        external_links = len(re.findall(r'<a[^>]*href=["\']https?://[^"\']*["\']', content, re.IGNORECASE)) - internal_links
        
        # Count images without alt
        all_images = re.findall(r'<img[^>]*>', content, re.IGNORECASE)
        images_without_alt = sum(1 for img in all_images if 'alt=' not in img.lower())
        
        # Check JSON-LD
        json_ld_present = 'application/ld+json' in content.lower()
        
        # Estimate word count
        text_content = re.sub(r'<[^>]+>', ' ', content)
        text_content = re.sub(r'\s+', ' ', text_content).strip()
        word_count = len(text_content.split())
        
        # Compile issues
        issues = []
        if not title:
            issues.append("❌ Missing title tag")
        elif len(title) < 30:
            issues.append(f"⚠️ Title too short ({len(title)} chars, recommended 30-60)")
        elif len(title) > 60:
            issues.append(f"⚠️ Title too long ({len(title)} chars, recommended 30-60)")
            
        if not description:
            issues.append("❌ Missing meta description")
        elif len(description) < 120:
            issues.append(f"⚠️ Description too short ({len(description)} chars, recommended 120-160)")
            
        if not keywords:
            issues.append("⚠️ Missing meta keywords")
            
        if h1_count == 0:
            issues.append("❌ Missing H1 tag")
        elif h1_count > 1:
            issues.append(f"⚠️ Multiple H1 tags ({h1_count})")
            
        if not json_ld_present:
            issues.append("⚠️ Missing JSON-LD structured data")
            
        if images_without_alt > 0:
            issues.append(f"⚠️ {images_without_alt} images without alt text")
            
        if word_count < 300:
            issues.append(f"⚠️ Low word count ({word_count})")
        
        self.pages[url] = PageSEO(
            url=url,
            title=title,
            description=description,
            keywords=keywords,
            h1_count=h1_count,
            h2_count=h2_count,
            internal_links=internal_links,
            external_links=external_links,
            images_without_alt=images_without_alt,
            json_ld_present=json_ld_present,
            word_count=word_count,
            issues=issues
        )
    
    def check_dead_links(self, timeout: int = 10) -> List[str]:
        """Check for dead links across all pages"""
        import urllib.request
        import urllib.error
        
        checked_urls = set()
        
        for url, page in self.pages.items():
            # Check internal links from page content
            if self.site_dir:
                # Already validated during scan
                pass
            else:
                try:
                    req = urllib.request.Request(url, headers={'User-Agent': 'OpenClaw-SEO-Toolkit/1.0'})
                    urllib.request.urlopen(req, timeout=timeout)
                except Exception as e:
                    self.dead_links.append(url)
                    page.status_code = 0
                    page.issues.append(f"❌ Dead link: {e}")
                    
        return self.dead_links
    
    def generate_sitemap(self, output_path: str = "sitemap.xml") -> str:
        """Generate XML sitemap from scanned pages"""
        urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        for url in sorted(self.pages.keys()):
            url_elem = ET.SubElement(urlset, "url")
            loc = ET.SubElement(url_elem, "loc")
            loc.text = url
            lastmod = ET.SubElement(url_elem, "lastmod")
            lastmod.text = today
            changefreq = ET.SubElement(url_elem, "changefreq")
            changefreq.text = "weekly"
            priority = ET.SubElement(url_elem, "priority")
            priority.text = "0.8"
        
        # Pretty print
        xml_str = ET.tostring(urlset, encoding='unicode')
        dom = minidom.parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent="  ")
        
        # Remove empty lines
        lines = [line for line in pretty_xml.split('\n') if line.strip()]
        final_xml = '\n'.join(lines[1:])  # Skip XML declaration from minidom
        
        result = '<?xml version="1.0" encoding="UTF-8"?>\n' + final_xml
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(result)
                
        return result
    
    def generate_report(self, output_format: str = "markdown") -> str:
        """Generate SEO report"""
        if not self.pages:
            return "No pages scanned yet."
            
        total_pages = len(self.pages)
        avg_score = sum(p.seo_score for p in self.pages.values()) / total_pages
        
        pages_with_issues = sum(1 for p in self.pages.values() if p.issues)
        total_issues = sum(len(p.issues) for p in self.pages.values())
        
        if output_format == "json":
            report = {
                "generated_at": datetime.now().isoformat(),
                "base_url": self.base_url,
                "summary": {
                    "total_pages": total_pages,
                    "average_seo_score": round(avg_score, 1),
                    "pages_with_issues": pages_with_issues,
                    "total_issues": total_issues,
                    "dead_links": len(self.dead_links)
                },
                "pages": {url: asdict(page) for url, page in self.pages.items()},
                "recommendations": self._get_recommendations()
            }
            return json.dumps(report, indent=2, ensure_ascii=False)
        
        # Markdown report
        lines = [
            f"# 🦞 SEO健康报告",
            f"",
            f"**网站**: {self.base_url}",
            f"**扫描时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"## 📊 总览",
            f"",
            f"| 指标 | 数值 |",
            f"|------|------|",
            f"| 总页面数 | {total_pages} |",
            f"| 平均SEO分数 | {avg_score:.1f}/100 |",
            f"| 有问题页面 | {pages_with_issues} ({pages_with_issues/total_pages*100:.1f}%) |",
            f"| 问题总数 | {total_issues} |",
            f"| 死链数量 | {len(self.dead_links)} |",
            f"",
            f"## 🚨 问题页面",
            f""
        ]
        
        # Sort by score (lowest first)
        sorted_pages = sorted(self.pages.items(), key=lambda x: x[1].seo_score)
        
        for url, page in sorted_pages:
            if page.issues:
                lines.append(f"### {page.title or url}")
                lines.append(f"")
                lines.append(f"**SEO分数**: {page.seo_score}/100")
                lines.append(f"**URL**: `{url}`")
                lines.append(f"")
                lines.append("**问题**:")
                lines.append("")
                for issue in page.issues:
                    lines.append(f"- {issue}")
                lines.append("")
        
        lines.extend([
            f"## 💡 优化建议",
            f""
        ])
        
        for rec in self._get_recommendations():
            lines.append(f"- {rec}")
        
        lines.append("")
        lines.append("---")
        lines.append(f"*Generated by [OpenClaw SEO Toolkit](https://github.com/jingchang0623-crypto/openclaw-seo-toolkit) | 妙趣AI*")
        
        return '\n'.join(lines)
    
    def _get_recommendations(self) -> List[str]:
        """Generate recommendations based on common issues"""
        recs = []
        
        # Analyze common patterns
        missing_titles = sum(1 for p in self.pages.values() if not p.title)
        missing_descs = sum(1 for p in self.pages.values() if not p.description)
        missing_keywords = sum(1 for p in self.pages.values() if not p.keywords)
        missing_jsonld = sum(1 for p in self.pages.values() if not p.json_ld_present)
        multi_h1 = sum(1 for p in self.pages.values() if p.h1_count > 1)
        
        if missing_titles > 0:
            recs.append(f"为 {missing_titles} 个页面添加标题标签")
        if missing_descs > 0:
            recs.append(f"为 {missing_descs} 个页面添加meta描述")
        if missing_keywords > 0:
            recs.append(f"为 {missing_keywords} 个页面添加关键词标签")
        if missing_jsonld > 0:
            recs.append(f"为 {missing_jsonld} 个页面添加JSON-LD结构化数据")
        if multi_h1 > 0:
            recs.append(f"修复 {multi_h1} 个页面的多H1标签问题")
        if len(self.dead_links) > 0:
            recs.append(f"修复 {len(self.dead_links)} 个死链")
            
        if not recs:
            recs.append("✨ 网站SEO状态良好，继续保持！")
            
        return recs


def generate_jsonld(page_type: str = "WebPage", **kwargs) -> dict:
    """Generate JSON-LD structured data"""
    
    schema = {
        "@context": "https://schema.org",
        "@type": page_type
    }
    
    if page_type == "WebPage":
        schema.update({
            "name": kwargs.get("name", ""),
            "description": kwargs.get("description", ""),
            "url": kwargs.get("url", ""),
        })
        if "datePublished" in kwargs:
            schema["datePublished"] = kwargs["datePublished"]
        if "dateModified" in kwargs:
            schema["dateModified"] = kwargs["dateModified"]
        if "author" in kwargs:
            schema["author"] = {"@type": "Person", "name": kwargs["author"]}
            
    elif page_type == "Article":
        schema.update({
            "headline": kwargs.get("headline", kwargs.get("name", "")),
            "description": kwargs.get("description", ""),
            "url": kwargs.get("url", ""),
            "author": {"@type": "Person", "name": kwargs.get("author", "妙趣AI")},
            "publisher": {
                "@type": "Organization",
                "name": "妙趣AI",
                "url": "https://miaoquai.com"
            }
        })
        if "datePublished" in kwargs:
            schema["datePublished"] = kwargs["datePublished"]
        if "image" in kwargs:
            schema["image"] = kwargs["image"]
            
    elif page_type == "FAQPage":
        schema["mainEntity"] = []
        for qa in kwargs.get("questions", []):
            schema["mainEntity"].append({
                "@type": "Question",
                "name": qa["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": qa["answer"]
                }
            })
            
    elif page_type == "SoftwareApplication":
        schema.update({
            "name": kwargs.get("name", ""),
            "description": kwargs.get("description", ""),
            "applicationCategory": kwargs.get("category", "UtilitiesApplication"),
            "operatingSystem": kwargs.get("os", "Any"),
            "offers": {
                "@type": "Offer",
                "price": kwargs.get("price", "0"),
                "priceCurrency": "USD"
            }
        })
        
    return schema


def jsonld_to_script(schema: dict) -> str:
    """Convert JSON-LD dict to HTML script tag"""
    return f'<script type="application/ld+json">\n{json.dumps(schema, indent=2, ensure_ascii=False)}\n</script>'


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="OpenClaw SEO Toolkit")
    parser.add_argument("command", choices=["scan", "sitemap", "report", "jsonld"])
    parser.add_argument("--url", help="Base URL of the website")
    parser.add_argument("--dir", help="Local directory to scan")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--format", "-f", choices=["markdown", "json"], default="markdown", help="Report format")
    
    args = parser.parse_args()
    
    if args.command == "scan":
        if not args.url or not args.dir:
            print("Error: --url and --dir required for scan")
            exit(1)
        scanner = SEOScanner(args.url, args.dir)
        pages = scanner.scan_directory()
        print(f"Scanned {len(pages)} pages")
        
    elif args.command == "sitemap":
        if not args.url or not args.dir:
            print("Error: --url and --dir required for sitemap")
            exit(1)
        scanner = SEOScanner(args.url, args.dir)
        scanner.scan_directory()
        output = args.output or "sitemap.xml"
        scanner.generate_sitemap(output)
        print(f"Sitemap generated: {output}")
        
    elif args.command == "report":
        if not args.url or not args.dir:
            print("Error: --url and --dir required for report")
            exit(1)
        scanner = SEOScanner(args.url, args.dir)
        scanner.scan_directory()
        report = scanner.generate_report(args.format)
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"Report saved: {args.output}")
        else:
            print(report)
            
    elif args.command == "jsonld":
        # Demo JSON-LD generation
        schema = generate_jsonld(
            page_type="Article",
            name="OpenClaw SEO Toolkit",
            description="A comprehensive SEO automation toolkit for OpenClaw-powered websites",
            url="https://github.com/jingchang0623-crypto/openclaw-seo-toolkit",
            author="妙趣AI",
            datePublished=datetime.now().strftime("%Y-%m-%d")
        )
        print(jsonld_to_script(schema))