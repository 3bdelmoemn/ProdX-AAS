# ============================================================
# FILE: models/all_templates.py
# ============================================================
from string import Template
from models.schemas import (
    SuggestedSearchQueriesSchema,
    SearchSchema,
    AllExtractedProducts
)
import json
from helpers import get_settings
from datetime import date
settings = get_settings()

# ============================================================
#  QUERIES GENERATOR TEMPLATES
# ============================================================
class QueriesGenerator_template:
    schema_json = json.dumps(
        SuggestedSearchQueriesSchema.model_json_schema(),
        ensure_ascii=False,
        separators=(',', ':')
    ).replace("$", "$$")

    role = Template("Search Query Generator")

    goal = Template(
        f"Generate EXACTLY {settings.MIN_NUMBER_OF_QUERIES_GENERATED}-"
        f"{settings.MAX_NUMBER_OF_QUERIES_GENERATED} search queries for $product_name"
    )

    backstory = Template("E-commerce query optimizer. JSON output only.")

    description = Template(
        f"Generate queries for **$product_name**. "
        f"You MUST return BETWEEN {settings.MIN_NUMBER_OF_QUERIES_GENERATED} "
        f"and {settings.MAX_NUMBER_OF_QUERIES_GENERATED} queries ONLY. "
        f"DO NOT return more than {settings.MAX_NUMBER_OF_QUERIES_GENERATED}. "
        "If you generate extra ideas, discard them. "
        "Stores: $websites_list | Country: $country_name | Lang: $language. "
        "Rules: Specific brands/models (e.g., 'Dell Inspiron 15 3520'), "
        "varied prices, no duplicates, product pages only. "
        f"Schema: {schema_json}. "
        "CRITICAL JSON RULES: "
        "- Return ONLY valid JSON with NO explanations or markdown "
        "- Use double quotes for strings, NOT single quotes "
        "- Do NOT escape forward slashes (use / not \\/) "
        "- Escape only: quotation marks (\\\"), backslash (\\\\), newlines (\\n) "
        "- No trailing commas, ensure all brackets are balanced"
    )

    expected_output = Template(
        f'ONLY valid JSON: {{"queries":[...]}}. '
        f'Query count MUST be BETWEEN {settings.MIN_NUMBER_OF_QUERIES_GENERATED} '
        f'and {settings.MAX_NUMBER_OF_QUERIES_GENERATED}. '
        f'NEVER exceed the maximum.'
    )


# ============================================================
#  SEARCH ENGINE TEMPLATES - MODIFIED
# ============================================================
class SearchQueries_template:
    schema_json = json.dumps(
        SearchSchema.model_json_schema(),
        ensure_ascii=False,
        separators=(',', ':')
    ).replace("$", "$$")

    role = Template("Search & Validator")

    goal = Template(
        "Return AT LEAST 1 valid page per query (minimum = number of queries). "
        f"Maximum {settings.MAX_NUMBER_OF_PAGES_TO_SEARCH} pages per query."
    )

    backstory = Template("Product validator. Strict schema enforcement. JSON only.")

    description = Template(
        "CRITICAL RULE: For EACH query, you MUST return AT LEAST 1 valid product page. "
        f"You can return up to {settings.MAX_NUMBER_OF_PAGES_TO_SEARCH} pages per query. "
        "If there are N queries, minimum total pages = N. "
        f"Maximum total pages = N × {settings.MAX_NUMBER_OF_PAGES_TO_SEARCH}. "
        f"All pages must have score ≥ {settings.SCORE_THRESHOLD}. "
        "Rules: Valid product pages only, newest first, no duplicates, diverse sources. "
        "Each item MUST contain: url, search_query, title, score. "
        f"Schema: {schema_json}. "
        "CRITICAL JSON RULES: "
        "- Return ONLY valid JSON with NO explanations or markdown "
        "- Use double quotes for strings, NOT single quotes "
        "- Do NOT escape forward slashes in URLs (use https://example.com not https:\\/\\/example.com) "
        "- Escape only these characters in strings: quotation marks (\\\"), backslash (\\\\), newlines (\\n) "
        "- No trailing commas, proper brackets and braces "
        "- Ensure all brackets and braces are balanced "
        "- IMPORTANT: Complete the entire JSON before stopping - do not truncate "
        "- The JSON must end with proper closing: }]} "
        "- If you have many results, prioritize COMPLETING the JSON over adding more items"
    )

    expected_output = Template(
        f'ONLY valid JSON: {{"pages":[...]}}. '
        'MINIMUM: 1 page per query (if 5 queries → minimum 5 pages). '
        f'MAXIMUM: {settings.MAX_NUMBER_OF_PAGES_TO_SEARCH} pages per query. '
        f'All scores ≥ {settings.SCORE_THRESHOLD}. '
        'CRITICAL: Complete the JSON properly - close ALL brackets and braces. '
        'The JSON must end with: }]} - do not truncate.'
    )


# ============================================================
#  SCRAPER TEMPLATES - MODIFIED
# ============================================================
class ScrapingPage_template:
    schema_json = json.dumps(
        AllExtractedProducts.model_json_schema(),
        ensure_ascii=False,
        separators=(',', ':')
    ).replace("$", "$$")

    role = Template("Data Extractor")

    goal = Template(
        "Extract EXACTLY $top_recommendations_no valid products. "
        "Try your best to reach this exact number."
    )

    backstory = Template("Scraping specialist. Strict JSON. No commentary.")

    description = Template(
        "CRITICAL: Your target is to extract EXACTLY $top_recommendations_no products. "
        "Try all URLs until you collect exactly this number. "
        f"Maximum allowed: {settings.MAX_NUMBER_OF_PRODUCTS_TO_RETRIEVE}. "
        "Process: Scrape URLs → Validate (price and title not null) → "
        "Add valid → Continue until target reached → Sort by price ascending. "
        "CRITICAL: page_url MUST be the URL scraped from (search result URL). "
        "If unavailable, use product_url. "
        "Required fields ONLY: page_url, product_url, "
        "product_title, product_current_price. "
        f"Schema: {schema_json}. "
        "CRITICAL JSON RULES: "
        "- Return ONLY valid JSON with NO explanations or markdown "
        "- Use double quotes for strings, NOT single quotes "
        "- Do NOT escape forward slashes in URLs (use / not \\/) "
        "- Escape only: quotation marks (\\\"), backslash (\\\\), newlines (\\n) "
        "- Remove any special characters or unicode that might break JSON "
        "- No trailing commas, ensure all brackets are balanced"
    )

    expected_output = Template(
        'ONLY valid JSON: {"products":[...]}. '
        'Target: EXACTLY $top_recommendations_no products. '
        'Each item includes page_url, product_url, '
        'product_title, product_current_price. '
        'Sorted by price ascending.'
    )


# ============================================================
#  REPORT GENERATOR TEMPLATES - MODIFIED
# ============================================================
class ReportGenerator_template:
    role = Template("Professional Report Writer")
    
    goal = Template("Create complete HTML procurement report with all sections and product table")
    
    backstory = Template("Business analyst creating comprehensive procurement reports")
    
    description = Template(
        "Generate a COMPLETE professional HTML report using Bootstrap 5.\n"
        "\n"
        "REQUIRED SECTIONS (Write full content for each):\n"
        "─────────────────────────────────────────────\n"
        "1. Executive Summary (2-3 paragraphs)\n"
        "   - Overview of findings\n"
        "   - Total products found (use actual count)\n"
        "   - Price range: minimum, maximum, average (calculate from data)\n"
        "   - Key recommendations\n"
        "\n"
        "2. Market Analysis (2 paragraphs)\n"
        "   - Product availability and variety\n"
        "   - Price distribution insights\n"
        "   - Market trends observed\n"
        "\n"
        "3. Price Analysis (2 paragraphs)\n"
        "   - Detailed price breakdown (min/max/avg with actual numbers)\n"
        "   - Budget categories (budget/mid-range/premium)\n"
        "   - Best value recommendations\n"
        "\n"
        "4. Recommendations (2 paragraphs)\n"
        "   - Top product suggestions based on data\n"
        "   - Budget-specific advice\n"
        "   - Purchase considerations\n"
        "\n"
        "5. Complete Products Table\n"
        "   - ALL products from previous agent\n"
        "   - Columns: Image | Product Name | Price | View Link\n"
        "   - Sorted by price (lowest to highest)\n"
        "\n"
        "HTML STRUCTURE:\n"
        "─────────────────────────────────────────────\n"
        "<!DOCTYPE html>\n"
        "<html lang='en'>\n"
        "<head>\n"
        "  <meta charset='UTF-8'>\n"
        "  <meta name='viewport' content='width=device-width, initial-scale=1.0'>\n"
        "  <title>Product Procurement Report</title>\n"
        "  <link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>\n"
        "  <style>\n"
        "    body { background: #f8f9fa; font-family: system-ui, sans-serif; padding: 2rem 0; }\n"
        "    .container { max-width: 1200px; margin: 0 auto; }\n"
        "    .section { background: white; padding: 2.5rem; margin-bottom: 2rem; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }\n"
        "    h1 { font-size: 2.5rem; color: #1a1a1a; text-align: center; margin-bottom: 1rem; font-weight: bold; }\n"
        "    .subtitle { text-align: center; color: #666; margin-bottom: 2rem; }\n"
        "    h2 { font-size: 1.8rem; color: #2563eb; border-bottom: 3px solid #2563eb; padding-bottom: 0.5rem; margin-bottom: 1.5rem; }\n"
        "    p { line-height: 1.8; color: #333; margin-bottom: 1rem; }\n"
        "    .table { margin-top: 1.5rem; }\n"
        "    .table thead { background: #1e293b; color: white; }\n"
        "    .table thead th { padding: 1rem; font-weight: 600; }\n"
        "    .table tbody td { padding: 1rem; vertical-align: middle; }\n"
        "    .table tbody tr:hover { background: #f3f4f6; }\n"
        "    .product-img { width: 80px; height: 80px; object-fit: cover; border-radius: 8px; }\n"
        "    .product-name { font-weight: 600; color: #1a1a1a; }\n"
        "    .price { font-size: 1.3rem; font-weight: bold; color: #10b981; }\n"
        "    .btn-view { background: #2563eb; color: white; padding: 8px 20px; border-radius: 6px; text-decoration: none; display: inline-block; }\n"
        "    .btn-view:hover { background: #1d4ed8; color: white; transform: translateY(-2px); box-shadow: 0 4px 8px rgba(37,99,235,0.3); }\n"
        "    .stats-box { background: #e0f2fe; padding: 1rem; border-radius: 8px; margin: 1rem 0; }\n"
        "  </style>\n"
        "</head>\n"
        "<body>\n"
        "  <div class='container'>\n"
        "    \n"
        "    <!-- Header -->\n"
        "    <div class='section'>\n"
        "      <h1>Product Procurement Report</h1>\n"
        "      <p class='subtitle'>Comprehensive Market Analysis and Recommendations</p>\n"
       f"      <p class='subtitle' style='font-size:0.9rem'>Generated on [{date.today()}]</p>\n"
        "    </div>\n"
        "    \n"
        "    <!-- Executive Summary -->\n"
        "    <div class='section'>\n"
        "      <h2>Executive Summary</h2>\n"
        "      <p>[Write 2-3 paragraphs summarizing the report. Include: total products analyzed, price range (min/max/average), key findings, and main recommendations. Use actual data from the products.]</p>\n"
        "      <div class='stats-box'>\n"
        "        <strong>Key Statistics:</strong> Products Analyzed: [X] | Price Range: EGP [min] - EGP [max] | Average Price: EGP [avg]\n"
        "      </div>\n"
        "    </div>\n"
        "    \n"
        "    <!-- Market Analysis -->\n"
        "    <div class='section'>\n"
        "      <h2>Market Analysis</h2>\n"
        "      <p>[Write 2 paragraphs about market overview, product variety, availability across different price points, and market trends.]</p>\n"
        "    </div>\n"
        "    \n"
        "    <!-- Price Analysis -->\n"
        "    <div class='section'>\n"
        "      <h2>Price Analysis</h2>\n"
        "      <p>[Write 2 paragraphs with detailed price breakdown, budget categories, and value-for-money observations based on actual product data.]</p>\n"
        "    </div>\n"
        "    \n"
        "    <!-- Recommendations -->\n"
        "    <div class='section'>\n"
        "      <h2>Recommendations</h2>\n"
        "      <p>[Write 2 paragraphs with actionable recommendations based on the analyzed products, budget considerations, and purchasing advice.]</p>\n"
        "    </div>\n"
        "    \n"
        "    <!-- Products Table -->\n"
        "    <div class='section'>\n"
        "      <h2>Complete Product Listing</h2>\n"
        "      <p>Below is the complete list of all [X] products found, sorted by price from lowest to highest.</p>\n"
        "      <div class='table-responsive'>\n"
        "        <table class='table table-striped table-hover table-bordered'>\n"
        "          <thead>\n"
        "            <tr>\n"
        "              <th style='width:100px'>Image</th>\n"
        "              <th>Product Name</th>\n"
        "              <th style='width:150px'>Price</th>\n"
        "              <th style='width:120px'>Link</th>\n"
        "            </tr>\n"
        "          </thead>\n"
        "          <tbody>\n"
        "            <!-- FOR EACH PRODUCT in data (sorted by price asc): -->\n"
        "            <tr>\n"
        "              <td><img src='[product_image_url or https://via.placeholder.com/80x80?text=No+Image]' class='product-img' alt='Product' onerror=\"this.src='https://via.placeholder.com/80x80?text=No+Image'\"></td>\n"
        "              <td class='product-name'>[product_title]</td>\n"
        "              <td class='price'>EGP [product_current_price]</td>\n"
        "              <td><a href='[product_url]' class='btn-view' target='_blank' rel='noopener'>View Product</a></td>\n"
        "            </tr>\n"
        "            <!-- REPEAT for ALL products -->\n"
        "          </tbody>\n"
        "        </table>\n"
        "      </div>\n"
        "    </div>\n"
        "    \n"
        "  </div>\n"
        "</body>\n"
        "</html>\n"
        "\n"
        "CRITICAL REQUIREMENTS:\n"
        "─────────────────────────────────────────────\n"
        "✓ Write FULL content for each section (not placeholders)\n"
        "✓ Use ALL products from previous agent data\n"
        "✓ Calculate actual statistics (min/max/avg prices)\n"
        "✓ Sort products by price ascending\n"
        "✓ Use product_image_url if available, else placeholder\n"
        "✓ Format prices as: EGP XXX.XX\n"
        "✓ All sections must have real analysis content\n"
        "✓ Return ONLY raw HTML (no markdown blocks)\n"
        "✓ Start with <!DOCTYPE html> and end with </html>"
    )
    
    expected_output = Template(
        "Complete HTML document with:\n"
        "- Header section\n"
        "- Executive Summary (full content)\n"
        "- Market Analysis (full content)\n"
        "- Price Analysis (full content)\n"
        "- Recommendations (full content)\n"
        "- Complete products table with ALL items\n"
        "Return raw HTML only, no markdown blocks."
    )
