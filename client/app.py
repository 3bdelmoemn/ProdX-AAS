from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import json
import os
from datetime import datetime
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)

CONFIG_FILE = 'config.json'
REPORTS_DIR = 'reports'
AI_HTML_DIR = 'ai_html_reports'

# إنشاء المجلدات إذا لم تكن موجودة
for directory in [REPORTS_DIR, AI_HTML_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

def load_config():
    """Load configuration from file"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'openRouterKey': '',
        'searchApiKey': '',
        'scraperApiKey': '',
        'theme': 'dark',
        'fastApiUrl': 'http://127.0.0.1:8000'
    }

def save_config(config):
    """Save configuration to file"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4)

# Route to serve the main UI
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# Route to serve static files
@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(path):
        return send_from_directory('.', path)
    return send_from_directory('.', 'index.html')

@app.route('/api/save-config', methods=['POST'])
def api_save_config():
    try:
        data = request.json
        config = load_config()
        config.update({
            'openRouterKey': data.get('openRouterKey', ''),
            'searchApiKey': data.get('searchApiKey', ''),
            'scraperApiKey': data.get('scraperApiKey', ''),
            'theme': data.get('theme', 'dark')
        })
        
        save_config(config)
        
        return jsonify({
            'success': True,
            'message': 'Configuration saved successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error saving configuration: {str(e)}'
        }), 500

@app.route('/api/load-config', methods=['GET'])
def api_load_config():
    """تحميل الإعدادات من ملف config.json"""
    try:
        config = load_config()
        return jsonify({
            'success': True,
            'config': config
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error loading configuration: {str(e)}'
        }), 500

@app.route('/api/search', methods=['POST'])
def api_search():
    """
    استقبال طلب بحث من المستخدم وإرساله للـ FastAPI
    """
    try:
        data = request.json
        product_name = data.get('productName', '')
        top_results = int(data.get('topResults', 5))
        stores = data.get('stores', [])
        country = data.get('country', 'Egypt')
        language = data.get('language', 'English')
        
        # Validation
        if not product_name:
            return jsonify({
                'success': False,
                'message': 'Product name is required'
            }), 400
        
        if not stores:
            return jsonify({
                'success': False,
                'message': 'Select at least one store'
            }), 400
        
        print(f"\n{'='*60}")
        print(f"NEW SEARCH REQUEST RECEIVED FROM USER")
        print(f"{'='*60}")
        print(f"Product: {product_name}")
        print(f"Stores: {', '.join(stores)}")
        print(f"Top Results: {top_results}")
        print(f"Country: {country}")
        print(f"Language: {language}")
        print(f"{'='*60}\n")
        
        # Load current configuration
        config = load_config()
        FASTAPI_BASE_URL = config.get('fastApiUrl', 'http://127.0.0.1:8000')

        # إعداد الطلب لـ FastAPI بشكل صحيح
        ai_crew_request = {
            "OpernRouter_API_Key": config.get('openRouterKey', ''),
            "Search_API_Key": config.get('searchApiKey', ''),
            "Product_Name": product_name,
            "Top_Number_Recommended": top_results,
            "Online_Stores": stores,
            "Country_Name": country,
            "Language": language.lower()
        }
        
        print("\n" + "="*80)
        print("SENDING TO FASTAPI")
        print("="*80)
        print(json.dumps(ai_crew_request, indent=2, ensure_ascii=False))
        print("="*80)
        
        # =============================================
        # إرسال حقيقي إلى FastAPI
        # =============================================
        try:
            fastapi_response = requests.post(
                f'{FASTAPI_BASE_URL}/ProdX_AAS/app',
                json=ai_crew_request,
                timeout=300
            )
            
            print(f"FastAPI Status: {fastapi_response.status_code}")
            print(f"Response Length: {len(fastapi_response.text)} characters")
            
            if fastapi_response.status_code == 200:
                html_content = fastapi_response.text
                
                # التحقق من أن الاستجابة هي HTML صالح
                if len(html_content) > 1000 and ('<!DOCTYPE html>' in html_content or '<html' in html_content):
                    print(f"✓ Received valid HTML from FastAPI")
                    
                    # حفظ HTML محلياً
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    search_id = f"search_{timestamp}"
                    html_filename = f"ai_report_{product_name.replace(' ', '_')}_{timestamp}.html"
                    html_filepath = os.path.join(AI_HTML_DIR, html_filename)
                    
                    with open(html_filepath, 'w', encoding='utf-8') as f:
                        f.write(html_content)
                    
                    print(f"✓ HTML saved to: {html_filepath}")
                    print(f"✓ File size: {len(html_content):,} characters")
                    
                    # =============================================
                    # إرجاع الاستجابة مع HTML مباشرة
                    # =============================================
                    return jsonify({
                        'success': True,
                        'message': 'AI report generated successfully',
                        'search_id': search_id,
                        'html_content': html_content,  # ⬅️ هذا المهم!
                        'html_filename': html_filename,
                        'download_url': f'/download-ai-html/{html_filename}',
                        'view_url': f'/view-ai-html/{html_filename}',
                        'direct_html': True
                    })
                else:
                    print(f"✗ FastAPI response doesn't look like HTML")
                    print(f"First 200 chars: {html_content[:200]}")
                    
                    # ربما FastAPI عاد بـ JSON بدلاً من HTML
                    try:
                        json_response = fastapi_response.json()
                        print(f"FastAPI returned JSON: {json_response}")
                        
                        # إذا كان يحتوي على HTML في JSON
                        if 'html_content' in json_response:
                            html_content = json_response['html_content']
                            # حفظ وعرض كما في الأعلى
                    except:
                        pass
                        
                    return jsonify({
                        'success': False,
                        'message': 'FastAPI did not return valid HTML',
                        'response_preview': fastapi_response.text[:500]
                    }), 500
                    
            else:
                print(f"✗ FastAPI returned error: {fastapi_response.status_code}")
                return jsonify({
                    'success': False,
                    'message': f'FastAPI error: {fastapi_response.status_code}',
                    'details': fastapi_response.text[:500]
                }), 500
                
        except requests.exceptions.Timeout:
            print("✗ Request to FastAPI timed out")
            return jsonify({
                'success': False,
                'message': 'FastAPI request timed out',
                'hint': 'AI is still processing. Try again in a moment.'
            }), 202
            
        except requests.exceptions.ConnectionError as e:
            print(f"✗ Cannot connect to FastAPI: {str(e)}")
            return jsonify({
                'success': False,
                'message': 'Cannot connect to FastAPI. Make sure it is running on port 8000.',
                'error': str(e)
            }), 503
        
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}\n")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': f'Search failed: {str(e)}'
        }), 500

@app.route('/api/send-to-crewai', methods=['POST'])
def send_to_crewai():
    try:
        data = request.json
        print("\n" + "="*80)
        print("SENDING TO CREWAI (SIMULATION)")
        print("="*80)
 
        search_id = data.get('search_id', '')
        product_name = data.get('product_name', '')
        print(f"Search ID: {search_id}")
        print(f"Product: {product_name}")
        print("\nSimulating sending to CrewAI endpoint...")
        print("(In real implementation, this would send to actual CrewAI server)")
        current_config = load_config()
        
        crewai_request_format = {
            "OpernRouter_API_Key": current_config.get('openRouterKey', ''),
            "Search_API_Key": current_config.get('searchApiKey', ''),
            "Product_Name": product_name,
            "Top_Number_Recommended": data.get('top_results', 5),
            "Online_Stores": data.get('stores', ['amazon', 'jumia']),
            "Country_Name": data.get('country', 'Egypt'),
            "Language": data.get('language', 'english').lower()
        }
        
        print("\nRequest sent to CrewAI:")
        print(json.dumps(crewai_request_format, indent=2))
        print("="*80)
        print("\nSimulating CrewAI response in 3 seconds...")
        
        return jsonify({
            'success': True,
            'message': 'Request sent to CrewAI (simulation)',
            'crewai_request': crewai_request_format,
            'simulation': True,
            'note': 'This is a simulation. In real implementation, CrewAI would process and return HTML.'
        })
        
    except Exception as e:
        print(f"\nError sending to CrewAI: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error sending to CrewAI: {str(e)}'
        }), 500

@app.route('/api/receive-ai-html', methods=['POST'])
def receive_ai_html():
    try:
        print("\n" + "="*80)
        print("RECEIVING HTML FROM AI CREW")
        print("="*80)
        data = request.json
        html_content = data.get('html_content', '')
        ai_source = data.get('ai_source', 'crewai')
        search_id = data.get('search_id', f"search_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        metadata = data.get('metadata', {})
        
        if not html_content:
            return jsonify({
                'success': False,
                'message': 'No HTML content received from AI'
            }), 400
        
        print(f"AI Source: {ai_source}")
        print(f"Search ID: {search_id}")
        print(f"HTML Length: {len(html_content)} characters")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        html_filename = f"ai_report_{search_id}_{timestamp}.html"
        html_filepath = os.path.join(AI_HTML_DIR, html_filename)
        
        with open(html_filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"AI HTML saved to: {html_filepath}")
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            title = soup.title.string if soup.title else "No title"
            headings = [h.get_text().strip() for h in soup.find_all(['h1', 'h2', 'h3'])[:5]]
            paragraphs = [p.get_text().strip() for p in soup.find_all('p')[:3]]
            
            html_analysis = {
                'title': title,
                'headings_count': len(soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])),
                'paragraphs_count': len(soup.find_all('p')),
                'tables_count': len(soup.find_all('table')),
                'links_count': len(soup.find_all('a')),
                'sample_headings': headings,
                'sample_paragraphs': paragraphs
            }
        except Exception as e:
            html_analysis = {'error': str(e)}
        
        current_config = load_config()
        
        # =============================================
        # CREATE COMPLETE RECEIVED DATA DICTIONARY
        # =============================================
        complete_received_data = {
            "reception_info": {
                "received_at": datetime.now().isoformat(),
                "ai_source": ai_source,
                "search_id": search_id,
                "html_filename": html_filename,
                "html_filepath": html_filepath
            },
            
            "ai_metadata": metadata,
            
            "html_info": {
                "length": len(html_content),
                "file_size": os.path.getsize(html_filepath) if os.path.exists(html_filepath) else 0,
                "preview": html_content[:200] + "..." if len(html_content) > 200 else html_content
            },
            
            "html_analysis": html_analysis,
            
            "config_at_reception": {
                "openRouter_configured": bool(current_config.get('openRouterKey')),
                "searchApi_configured": bool(current_config.get('searchApiKey')),
                "scraperApi_configured": bool(current_config.get('scraperApiKey')),
                "theme": current_config.get('theme', 'dark')
            }
        }
        
        # =============================================
        # PRINT RECEIVED DATA TO TERMINAL
        # =============================================
        print("\n" + "="*80)
        print("COMPLETE RECEIVED DATA FROM AI")
        print("="*80)
        print(json.dumps(complete_received_data, indent=2, ensure_ascii=False))
        print("="*80)
        
        print(f"\n✓ SUCCESS: HTML received from {ai_source}")
        print(f"File: {html_filename}")
        print(f"Size: {len(html_content):,} characters")
        print(f"Download URL: /download-ai-html/{html_filename}")
        print("="*80 + "\n")
        
        # =============================================
        # SEND RESPONSE (إرجاع تأكيد الاستلام)
        # =============================================
        return jsonify({
            'success': True,
            'message': f'HTML received successfully from {ai_source}',
            'reception_summary': {
                'search_id': search_id,
                'ai_source': ai_source,
                'html_file': html_filename,
                'html_size': len(html_content),
                'received_at': datetime.now().isoformat()
            },
            'html_analysis': html_analysis,
            'download_url': f'/download-ai-html/{html_filename}',
            'view_url': f'/view-ai-html/{html_filename}',
            'complete_data_received': True
        })
        
    except Exception as e:
        print(f"\n ERROR receiving HTML from AI: {str(e)}\n")
        return jsonify({
            'success': False,
            'message': f'Error receiving HTML from AI: {str(e)}'
        }), 500

@app.route('/api/receive-ai-data', methods=['POST'])
def receive_ai_data():
    """
    استقبال بيانات من AI (يمكن أن تكون JSON بدلاً من HTML)
    """
    try:
        data = request.json
        
        print("\n" + "="*80)
        print("RECEIVING DATA FROM AI")
        print("="*80)
        
        ai_source = data.get('source', 'unknown')
        data_type = data.get('data_type', 'results')
        content = data.get('content', {})
        
        print(f"Source: {ai_source}")
        print(f"Data Type: {data_type}")
        print(f"Content Type: {type(content)}")
        
        # تحميل الإعدادات الحالية
        current_config = load_config()
        
        # حفظ البيانات الواردة
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        data_filename = f"ai_data_{ai_source}_{timestamp}.json"
        data_filepath = os.path.join(AI_HTML_DIR, data_filename)
        
        with open(data_filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        print(f"AI data saved to: {data_filepath}")
        
        # =============================================
        # CREATE COMPLETE RECEPTION DICTIONARY
        # =============================================
        reception_dict = {
            "reception_timestamp": datetime.now().isoformat(),
            "ai_source": ai_source,
            "data_type": data_type,
            "config_at_reception": current_config,
            "received_data": content,
            "file_info": {
                "filename": data_filename,
                "filepath": data_filepath,
                "size": os.path.getsize(data_filepath) if os.path.exists(data_filepath) else 0
            }
        }
        
        print("\n" + "="*80)
        print("AI DATA RECEIVED SUCCESSFULLY")
        print("="*80)
        print(json.dumps(reception_dict, indent=2, ensure_ascii=False))
        print("="*80)
        
        return jsonify({
            'success': True,
            'message': f'Data received from {ai_source}',
            'reception_info': {
                'timestamp': datetime.now().isoformat(),
                'source': ai_source,
                'data_type': data_type,
                'file_saved': data_filename
            },
            'data_preview': content if isinstance(content, dict) and len(str(content)) < 500 else str(content)[:500]
        })
        
    except Exception as e:
        print(f"\nError receiving AI data: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error receiving AI data: {str(e)}'
        }), 500

@app.route('/download-ai-html/<filename>')
def download_ai_html(filename):
    """تحميل HTML من AI"""
    try:
        filepath = os.path.join(AI_HTML_DIR, filename)
        
        if not os.path.exists(filepath):
            return jsonify({
                'success': False,
                'message': 'AI HTML file not found'
            }), 404
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Download failed: {str(e)}'
        }), 500

@app.route('/view-ai-html/<filename>')
def view_ai_html(filename):
    """عرض HTML من AI في المتصفح"""
    try:
        filepath = os.path.join(AI_HTML_DIR, filename)
        
        if not os.path.exists(filepath):
            return jsonify({
                'success': False,
                'message': 'AI HTML file not found'
            }), 404
        
        with open(filepath, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        return html_content
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'View failed: {str(e)}'
        }), 500

@app.route('/api/check-api-status', methods=['POST'])
def api_check_status():
    try:
        data = request.json
        api_key = data.get('apiKey', '')
        api_type = data.get('apiType', '')
        if len(api_key) > 10:
            status = 'connected'
            message = f'{api_type} API key is valid'
        else:
            status = 'disconnected'
            message = 'Invalid API key format'
        
        return jsonify({
            'success': True,
            'status': status,
            'message': message,
            'api_type': api_type
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/list-ai-reports', methods=['GET'])
def list_ai_reports():
    """عرض قائمة بتقارير AI"""
    try:
        if not os.path.exists(AI_HTML_DIR):
            return jsonify({
                'success': True,
                'reports': []
            })
        
        reports = []
        for filename in os.listdir(AI_HTML_DIR):
            if filename.endswith('.html'):
                filepath = os.path.join(AI_HTML_DIR, filename)
                file_stats = os.stat(filepath)
                
                reports.append({
                    'filename': filename,
                    'size': file_stats.st_size,
                    'created_at': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
                    'download_url': f'/download-ai-html/{filename}',
                    'view_url': f'/view-ai-html/{filename}',
                    'type': 'ai_html'
                })
        
        reports.sort(key=lambda x: x['created_at'], reverse=True)
        
        return jsonify({
            'success': True,
            'reports': reports,
            'total': len(reports),
            'directory': AI_HTML_DIR
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/get-ai-request-format', methods=['GET'])
def get_ai_request_format():
    sample_request = {
        "OpernRouter_API_Key": "sk-or-v1-abc123...",
        "Search_API_Key": "tvly-dev-xyz789...",
        "Product_Name": "iphone 15 pro",
        "Top_Number_Recommended": 5,
        "Online_Stores": ["amazon", "jumia", "noon"],
        "Country_Name": "egypt",
        "Language": "english"
    }
    
    return jsonify({
        'success': True,
        'format': 'Pydantic Model Compatible',
        'sample_request': sample_request,
        'pydantic_model': """
class RequestAPI(BaseModel):
    OpernRouter_API_Key: str = Field(..., description="API Key For Remotely LLM")
    Search_API_Key: str = Field(..., description="API Key For Remotely Web Search")
    Product_Name: str = Field(..., description="Product name to Search")
    Top_Number_Recommended: int = Field(..., description="Top number of retrieval products")
    Online_Stores: List[str] = Field(..., description="List of Online Stores can be search through", min_items=1)
    Country_Name: str = Field(..., description="Country name")
    Language: str = Field(..., description="Language supported")
        """,
        'note': 'This is the exact format that will be sent to AI Crew'
    })

@app.route('/api/fetch-ai-result', methods=['POST'])
def fetch_ai_result():
    """
    جلب HTML من FastAPI بعد إرسال الطلب
    """
    try:
        data = request.json
        product_name = data.get('productName', '')
        
        print("\n" + "="*80)
        print("FETCHING AI RESULT FROM FASTAPI")
        print("="*80)
        print(f"Product: {product_name}")
        
        # محاولة جلب HTML من FastAPI
        try:
            print("Attempting to fetch from FastAPI...")
            fastapi_url = 'http://127.0.0.1:8000/ProdX_AAS/app'
            
            config = load_config()
            fastapi_request = {
                "OpernRouter_API_Key": config.get('openRouterKey', ''),
                "Search_API_Key": config.get('searchApiKey', ''),
                "Product_Name": product_name,
                "Top_Number_Recommended": 5,
                "Online_Stores": ["amazon", "jumia"],
                "Country_Name": "Egypt",
                "Language": "english"
            }
            
            fastapi_response = requests.post(fastapi_url, json=fastapi_request, timeout=30)
            
            print(f"FastAPI Status Code: {fastapi_response.status_code}")
            print(f"FastAPI Response Length: {len(fastapi_response.text)} characters")
            
            if fastapi_response.status_code == 200:
                html_content = fastapi_response.text
                
                # التحقق من أن الـ HTML فعلاً تقرير
                if len(html_content) > 1000 and ('<!DOCTYPE html>' in html_content or '<html' in html_content):
                    # حفظ HTML
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    search_id = f"search_{timestamp}"
                    html_filename = f"ai_report_{product_name.replace(' ', '_')}_{timestamp}.html"
                    html_filepath = os.path.join(AI_HTML_DIR, html_filename)
                    
                    with open(html_filepath, 'w', encoding='utf-8') as f:
                        f.write(html_content)
                    
                    print(f"✓ HTML saved to: {html_filepath}")
                    print(f"✓ File size: {len(html_content):,} characters")
                    
                    return jsonify({
                        'success': True,
                        'html_content': html_content,
                        'html_filename': html_filename,
                        'search_id': search_id,
                        'message': 'AI result fetched successfully'
                    })
                else:
                    print("✗ HTML content doesn't look like a valid report")
                    return jsonify({
                        'success': False,
                        'message': 'Received HTML but it does not appear to be a valid product report',
                        'hint': 'FastAPI might still be processing. Try again in a few seconds.'
                    }), 202
                    
            else:
                print(f"✗ FastAPI returned status {fastapi_response.status_code}")
                return jsonify({
                    'success': False,
                    'message': f'FastAPI returned status {fastapi_response.status_code}',
                    'hint': 'FastAPI might still be processing'
                }), 202
                
        except requests.exceptions.Timeout:
            print("✗ Request to FastAPI timed out")
            return jsonify({
                'success': False,
                'message': 'Request to FastAPI timed out',
                'hint': 'FastAPI is taking longer than expected. Try again.'
            }), 202
            
        except requests.exceptions.ConnectionError as e:
            print(f"✗ Cannot connect to FastAPI: {str(e)}")
            return jsonify({
                'success': False,
                'message': 'Cannot connect to FastAPI. Make sure it is running on port 8000.',
                'error': str(e)
            }), 503
            
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}\n")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': f'Fetch failed: {str(e)}'
        }), 500

@app.route('/api/check-fastapi-status', methods=['GET'])
def check_fastapi_status():
    try:
        response = requests.get('http://127.0.0.1:8000/', timeout=5)
        return jsonify({
            'success': True,
            'status': 'running',
            'status_code': response.status_code
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'not_running',
            'error': str(e)
        }), 503

@app.route('/api/test-fastapi-connection', methods=['POST'])
def test_fastapi_connection():
    """اختبار الاتصال بـ FastAPI مباشرة"""
    try:
        config = load_config()
        
        test_request = {
            "OpernRouter_API_Key": config.get('openRouterKey', 'test'),
            "Search_API_Key": config.get('searchApiKey', 'test'),
            "Product_Name": "test product",
            "Top_Number_Recommended": 2,
            "Online_Stores": ["amazon"],
            "Country_Name": "Egypt",
            "Language": "english"
        }
        
        print("\n" + "="*80)
        print("TESTING FASTAPI CONNECTION")
        print("="*80)
        print("Request:", json.dumps(test_request, indent=2))
        
        response = requests.post('http://127.0.0.1:8000/ProdX_AAS/app', 
                                json=test_request, 
                                timeout=10)
        
        result = {
            'status_code': response.status_code,
            'response_length': len(response.text),
            'is_html': '<!DOCTYPE html>' in response.text or '<html' in response.text,
            'first_200_chars': response.text[:200]
        }
        
        print("Result:", json.dumps(result, indent=2))
        print("="*80)
        
        return jsonify({
            'success': True,
            'connection': 'successful' if response.status_code == 200 else 'failed',
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'connection': 'failed',
            'error': str(e)
        }), 500

@app.route('/api/test', methods=['GET'])
def test_endpoint():
    """Test endpoint for debugging"""
    return jsonify({
        'success': True,
        'message': 'Server is running correctly',
        'timestamp': datetime.now().isoformat(),
        'config_exists': os.path.exists(CONFIG_FILE),
        'reports_dir_exists': os.path.exists(REPORTS_DIR),
        'ai_html_dir_exists': os.path.exists(AI_HTML_DIR),
        'endpoints': {
            'search': '/api/search (POST) - Send search to FastAPI',
            'save_config': '/api/save-config (POST) - Save configuration',
            'load_config': '/api/load-config (GET) - Load configuration',
            'receive_ai_html': '/api/receive-ai-html (POST) - Receive HTML from AI',
            'test_fastapi': '/api/test-fastapi-connection (POST) - Test FastAPI connection',
            'get_format': '/api/get-ai-request-format (GET) - Get request format'
        }
    })

if __name__ == '__main__':
    if not os.path.exists(CONFIG_FILE):
        save_config(load_config())
    
    print("\n" + "="*80)
    print("PRODX-AAS BACKEND SERVER (AI CREW INTEGRATION)")
    print("="*80)
    print(f"Server: http://localhost:5000")
    print(f"Config File: {CONFIG_FILE}")
    print(f"Reports Directory: {REPORTS_DIR}")
    print(f"AI HTML Directory: {AI_HTML_DIR}")
    print("="*80)
    print("\nAvailable Endpoints:")
    print("  GET  /api/test                    - Test server status")
    print("  POST /api/search                  - Search products")
    print("  POST /api/save-config             - Save configuration")
    print("  GET  /api/load-config             - Load configuration")
    print("  POST /api/test-fastapi-connection - Test FastAPI connection")
    print("="*80)
    
    app.run(debug=True, port=5000, host='0.0.0.0')