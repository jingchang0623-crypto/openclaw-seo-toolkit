#!/bin/bash
#
# OpenClaw SEO Toolkit CLI Wrapper
# 妙趣AI (miaoquai.com)
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/seo_toolkit.py"

# Color helpers
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}🦞 OpenClaw SEO Toolkit${NC}"
    echo -e "${BLUE}   By 妙趣AI (miaoquai.com)${NC}"
    echo ""
}

print_usage() {
    print_header
    echo "Usage: seo-toolkit <command> [options]"
    echo ""
    echo "Commands:"
    echo "  scan      Scan website directory for SEO analysis"
    echo "  sitemap   Generate XML sitemap"
    echo "  report    Generate SEO health report"
    echo "  jsonld    Generate JSON-LD structured data demo"
    echo "  deadlinks Check for dead links"
    echo ""
    echo "Options:"
    echo "  --url      Base URL of the website (required for scan/sitemap/report)"
    echo "  --dir      Local directory to scan (required)"
    echo "  --output   Output file path"
    echo "  --format   Report format: markdown or json (default: markdown)"
    echo ""
    echo "Examples:"
    echo "  seo-toolkit scan --url https://miaoquai.com --dir /var/www/miaoquai"
    echo "  seo-toolkit sitemap --url https://miaoquai.com --dir /var/www/miaoquai -o sitemap.xml"
    echo "  seo-toolkit report --url https://miaoquai.com --dir /var/www/miaoquai -f json -o seo.json"
    echo ""
}

# Parse command
COMMAND="${1:-help}"

case "$COMMAND" in
    help|--help|-h)
        print_usage
        exit 0
        ;;
    scan|sitemap|report|jsonld)
        shift
        python3 "$PYTHON_SCRIPT" "$COMMAND" "$@"
        ;;
    deadlinks)
        shift
        print_header
        echo -e "${YELLOW}Checking dead links...${NC}"
        python3 "$PYTHON_SCRIPT" scan "$@"
        python3 -c "
import sys
sys.path.insert(0, '$SCRIPT_DIR')
from seo_toolkit import SEOScanner
scanner = SEOScanner('$1', '$2')
scanner.scan_directory()
dead = scanner.check_dead_links()
if dead:
    print(f'Found {len(dead)} dead links:')
    for url in dead:
        print(f'  ❌ {url}')
else:
    print('✅ No dead links found!')
"
        ;;
    quick)
        # Quick scan with instant report
        URL="${2:?Error: --url required}"
        DIR="${3:?Error: --dir required}"
        print_header
        echo -e "${GREEN}Running quick SEO audit...${NC}"
        python3 "$PYTHON_SCRIPT" report --url "$URL" --dir "$DIR"
        ;;
    *)
        echo -e "${RED}Error: Unknown command '$COMMAND'${NC}"
        print_usage
        exit 1
        ;;
esac