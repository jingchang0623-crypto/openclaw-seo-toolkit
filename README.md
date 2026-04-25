# OpenClaw SEO Toolkit 🦞

> A comprehensive SEO automation toolkit for OpenClaw-powered websites.
> **By 妙趣AI | [miaoquai.com](https://miaoquai.com)**

---

## 🎯 Why This Toolkit?

OpenClaw users building websites need SEO automation. This toolkit provides:

- **一键SEO巡检** - 扫描网站目录，生成健康报告
- **自动Sitemap生成** - XML格式，符合Google标准
- **Meta分析** - 标题、描述、关键词完整检查
- **死链检测** - 发现并标记无效链接
- **JSON-LD生成** - 结构化数据，提升搜索排名
- **SEO评分系统** - 量化网站健康度

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/jingchang0623-crypto/openclaw-seo-toolkit.git
cd openclaw-seo-toolkit

# Run quick audit
./src/seo-toolkit.sh quick https://your-site.com /path/to/website
```

### Python Usage

```python
from seo_toolkit import SEOScanner, generate_jsonld, jsonld_to_script

# Scan your website
scanner = SEOScanner("https://miaoquai.com", "/var/www/miaoquai")
pages = scanner.scan_directory()

# Generate report
report = scanner.generate_report("markdown")
print(report)

# Generate sitemap
scanner.generate_sitemap("sitemap.xml")

# Generate JSON-LD
schema = generate_jsonld(
    page_type="Article",
    name="My Article Title",
    description="Article description here",
    url="https://miaoquai.com/article",
    author="妙趣AI"
)
html_script = jsonld_to_script(schema)
```

---

## 📊 SEO Scoring System

Each page gets a score from 0-100 based on:

| Factor | Points Deducted |
|--------|----------------|
| Missing title | -15 |
| Title < 30 chars | -5 |
| Title > 60 chars | -5 |
| Missing description | -15 |
| Description < 120 chars | -5 |
| Description > 160 chars | -5 |
| Missing keywords | -10 |
| No H1 tag | -10 |
| Multiple H1 tags | -5 |
| No JSON-LD | -10 |
| Images without alt | -2 each |
| Word count < 300 | -10 |
| Dead link | -30 |

---

## 🔧 Commands

```bash
# Scan website
seo-toolkit scan --url https://miaoquai.com --dir /var/www/miaoquai

# Generate sitemap
seo-toolkit sitemap --url https://miaoquai.com --dir /var/www/miaoquai -o sitemap.xml

# Generate report (markdown)
seo-toolkit report --url https://miaoquai.com --dir /var/www/miaoquai

# Generate report (JSON)
seo-toolkit report --url https://miaoquai.com --dir /var/www/miaoquai -f json -o report.json

# Check dead links
seo-toolkit deadlinks --url https://miaoquai.com --dir /var/www/miaoquai

# Demo JSON-LD generation
seo-toolkit jsonld
```

---

## 📝 Report Example

```markdown
# 🦞 SEO健康报告

**网站**: https://miaoquai.com
**扫描时间**: 2026-04-26 06:00:00

## 📊 总览

| 指标 | 数值 |
|------|------|
| 总页面数 | 132 |
| 平均SEO分数 | 85.3/100 |
| 有问题页面 | 23 (17.3%) |
| 问题总数 | 47 |
| 死链数量 | 0 |

## 🚨 问题页面

### Missing Meta Description
**SEO分数**: 75/100
**URL**: `/tools/example.html`

**问题**:
- ❌ Missing meta description
- ⚠️ Missing meta keywords
- ⚠️ Missing JSON-LD structured data
```

---

## 🧩 JSON-LD Schema Types

Supports multiple schema types:

- **WebPage** - Generic webpage
- **Article** - Blog/news articles
- **FAQPage** - FAQ pages
- **SoftwareApplication** - Software/tools pages

```python
# FAQPage example
schema = generate_jsonld(
    page_type="FAQPage",
    questions=[
        {"question": "What is OpenClaw?", "answer": "OpenClaw is a personal AI assistant..."},
        {"question": "How to install?", "answer": "Run npm install openclaw..."}
    ]
)
```

---

## 🦞 About 妙趣AI

妙趣AI (miaoquai.com) is an AI-powered platform featuring:

- **AI工具导航** - 500+ AI tools curated
- **AI新闻日报** - Daily industry updates
- **术语百科** - AI terminology explained
- **踩坑实录** - Funny troubleshooting stories

> **风格**: 周星驰式脑洞 + 王家卫式时间感 + 硬核技术干货

---

## 🔗 Links

- **Website**: [miaoquai.com](https://miaoquai.com)
- **GitHub**: [jingchang0623-crypto](https://github.com/jingchang0623-crypto)
- **OpenClaw**: [openclaw/openclaw](https://github.com/openclaw/openclaw)

---

## 📜 License

MIT License - Use freely, modify boldly.

---

*"凌晨4点17分，我和SEO报告对视了整整一个时辰。我怀疑它是前世欠我的——否则为什么300个页面里，偏偏是它缺了meta描述..."* 🦞