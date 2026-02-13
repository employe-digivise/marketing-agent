# Workflow: Create Insight Content Automation

Workflow ini akan memandu Anda untuk membuat artikel insight berkualitas tinggi secara otomatis, lengkap dengan gambar AI-generated, dan mempublishnya ke Supabase backend.

## Prerequisites

Pastikan Anda sudah:
- [x] Punya akses ke workspace Antigravity
- [x] File `.env` berisi `SUPABASE_ANON_KEY` (jika diperlukan untuk auth)
- [x] Python dependencies ter-install (`requests`, `python-dotenv`)

---

## Step 1: Tentukan Topic dan Parameters

Sebelum mulai, siapkan informasi berikut:

**Required:**
- **Topic/Angle**: Apa yang mau dibahas?
- **Target Length**: Short (400-600), Medium (600-1000), atau Long (1000-1500) kata
- **Category**: Pilih salah satu
  - `marketplace` — Shopee, TikTok Shop, Tokopedia insights
  - `ads-strategy` — Performance ads, campaign optimization
  - `industry-trends` — Tren e-commerce, AI transformation
  - `case-study` — Success stories
  - `data-insights` — Analisis data, benchmarking

**Optional:**
- **Key Data Points**: Statistik atau angka spesifik yang mau di-highlight
- **Image Theme**: Deskripsi visual untuk featured image (default: data visualization)
- **Video URL**: Link YouTube jika ada video pendukung

**Input Source yang Didukung:**
1. **YouTube Long Video**
   - Mendownload transkrip lengkap.
   - Cocok untuk deep dive.
2. **YouTube Shorts / TikTok / Reels**
   - Mendownload caption & short transcript.
   - Cocok untuk trend-based content.
3. **Article URL (Smart Extractor)**
   - Mengambil konten bersih dari blog/berita.
   - Cocok untuk rewrite atau analisis kompetitor.
4. **Text / Topic Keywords**
   - Trigger research otomatis via Perplexity AI.

**Contoh input:**
```
Topic/URL: https://tekno.kompas.com/read/2025/12/25/shopee-naikkan-biaya-admin
Length: Medium (800 kata)
Category: marketplace
Tags: shopee, fee-structure, profitability
Data Points: 73% seller alami penurunan margin 5-12%
Image Theme: Professional data visualization tentang rising costs
```

---

## Step 2: Generate Konten dengan AI

Minta Antigravity AI untuk generate draft artikel berdasarkan directive.

**Prompt template:**
```
Buatkan artikel insight untuk Digivise dengan struktur sesuai directive create_insight_content.md:

Topic: [topic Anda]
Length: [target length]
Category: [category]
Tags: [list tags]
Data points: [data yang ada]

Pastikan:
- Hook headline yang menarik
- Fokus pada value dan insights, bukan jualan
- Struktur HTML rapi dengan class yang tepat
- Include data callout untuk statistik
- Soft CTA di akhir
```

AI akan generate:
1. **Draft konten HTML** lengkap dengan struktur page
2. **Meta information** (title, excerpt, meta description)
3. **SEO-friendly slug**

---

## Step 3: Generate Featured Image

Gunakan AI image generation untuk membuat visual berkualitas tinggi.

**Opsi A: Menggunakan preset category**

```python
python execution/generate_article_images.py
```

Script ini akan print default prompts untuk setiap category. Pilih yang sesuai.

**Opsi B: Custom prompt**

Minta Antigravity:
```
Generate featured image untuk artikel saya dengan prompt:

Topic: [topic]
Style: professional
Theme: data-visualization

Gunakan helper function dari generate_article_images.py untuk optimize prompt.
```

Antigravity akan call `generate_image` tool dan return **URL gambar** yang sudah di-upload.

**Expected output:**
- Image URL (contoh: `https://storage.googleapis.com/...`)
- Alt text
- Suggested filename

---

## Step 4: Compile JSON Payload

Gabungkan semua komponen menjadi payload JSON untuk webhook.

**Template:**
```json
{
  "title": "[Hook headline dari step 2]",
  "slug": "[SEO slug dari step 2]",
  "excerpt": "[Ringkasan 1-2 kalimat]",
  "content": "[HTML content lengkap dari step 2]",
  "featured_image": "[URL dari step 3]",
  "video_url": "[Opsional, kosongkan jika tidak ada]",
  "category": "[Category yang dipilih]",
  "tags": ["tag1", "tag2", "tag3"],
  "author": "Digivise Team",
  "meta_description": "[SEO description <= 160 karakter]"
}
```

Simpan payload sebagai file JSON temporary atau langsung pass ke script.

---

## Step 5: Send to Webhook

// turbo

Kirim payload ke Supabase Edge Function.

```powershell
python execution/send_to_insights_webhook.py
```

**Output yang diharapkan:**
```json
{
  "success": true,
  "status_code": 200,
  "response": { ... },
  "timestamp": "2025-12-03T21:45:00"
}
```

**Jika error:**
- Script akan auto-retry 3x dengan exponential backoff
- Check error message untuk troubleshooting
- Validasi payload structure
- Verify webhook URL masih aktif

---

## Step 6: Verify Publication

Check apakah artikel berhasil terpublish:

1. **Check Supabase dashboard** (jika punya akses)
2. **Check website Digivise.id** di halaman insights/blog
3. **Check response dari webhook** — harusnya return article ID atau confirmation

---

## Quality Checklist

Sebelum send, pastikan:

- [ ] Hook headline provoking dan relevan dengan audience Digivise
- [ ] Featured image berkualitas tinggi (min 1200px width)
- [ ] Konten fokus pada VALUE: insights, data, analisis (bukan jualan)
- [ ] Minimal 1 data point atau statistic (jika ada)
- [ ] HTML structure rapi dan semantic
- [ ] SEO meta description <= 160 karakter
- [ ] 2-5 tags yang relevan
- [ ] Bahasa professional tapi approachable
- [ ] Tidak ada typo atau grammar error
- [ ] CTA soft (bukan hard selling)

---

## Troubleshooting

### Image generation gagal
1. Simplify prompt (kurangi detail)
2. Gunakan category default prompt
3. Fallback: gunakan placeholder atau Canva template

### Webhook return 4xx error
- Periksa struktur JSON (apakah semua field required ada?)
- Validasi types (tags harus array, dll)
- Check authentication (SUPABASE_ANON_KEY di .env)

### Webhook return 5xx error
- Server-side issue
- Script akan auto-retry
- Jika tetap gagal, tunggu beberapa menit lalu coba lagi

### Konten terlalu panjang
- Split jadi 2 artikel (Part 1, Part 2)
- Atau condense: fokus ke 3-4 insight terkuat saja

---

## Tips untuk Konten Berkualitas Tinggi

1. **Mulai dengan data**: Riset dulu angka/statistik yang relevan
2. **Interview insights**: Kalau bisa, include quote atau case dari client (anonymized)
3. **Competitor research**: Lihat apa yang sedang trending di industri
4. **Timely topics**: Manfaatkan momentum (Harbolnas, update platform, dll)
5. **Visual variety**: Setiap 2-3 artikel, variasikan style image
6. **A/B test headlines**: Coba beberapa versi hook, track mana yang perform

---

## Advanced: Batch Processing

Untuk membuat multiple articles sekaligus:

1. Buat file `topics.json` dengan list topics
2. Loop through topics
3. Generate content + image untuk each
4. Compile payloads
5. Send batch ke webhook (dengan delay untuk avoid rate limit)

**Script example** (bisa dikembangkan lebih lanjut):
```python
import json
import time

topics = [
    {"topic": "...", "category": "marketplace", ...},
    {"topic": "...", "category": "ads-strategy", ...},
]

for topic_data in topics:
    # Generate content
    # Generate image
    # Send to webhook
    time.sleep(5)  # Delay 5 detik antar artikel
```

---

## Maintenance & Improvement

**Setelah beberapa artikel dipublish:**
1. Track performa (views, engagement, shares)
2. Identify pola: topic apa yang paling resonate?
3. Update directive dengan learning baru
4. Refine image prompts berdasarkan feedback
5. Iterate untuk improve quality over time

---

## Version History
- v1.0 (2025-12-03): Initial workflow creation

# Directive: Create Insight Content Automation

## Tujuan
Membuat konten insight berkualitas tinggi secara otomatis dengan struktur visual yang menarik, fokus pada value/analisis/data-driven insights (bukan jualan langsung), untuk memposisikan Digivise sebagai "trusted advisor" yang premium.

## Target Audience
- UMKM & Retail (fashion, skincare, produk marketplace)
- Decision makers (Founder/CEO, business owner, marketing manager)
- Brand dengan omzet > Rp100 juta
- Pengguna Shopee Ads, TikTok Ads, Meta Ads

## Brand Voice Digivise
- **Tone**: Professional, data-driven, tapi tetap approachable
- **Positioning**: Trusted advisor, bukan sales pusher
- **Value focus**: Insights, analisis, pembelajaran
- **Bahasa**: Indonesia dengan istilah teknis Inggris sesuai konteks
- **No emoji** dalam konten formal

## Struktur Konten (Page Layout)

### Halaman Pertama (WAJIB)
1. **Hook Headline** (paling atas)
   - Provoking, menarik perhatian
   - 5-10 kata maksimal
   - Format: pertanyaan, pernyataan berani, atau data mengejutkan
   - Contoh: "Admin Fee Shopee Naik 300% — Brand Anda Aman?"

2. **Featured Image** (langsung di bawah headline)
   - Generated menggunakan AI image generation
   - Tema: modern, professional, relevan dengan topik
   - Style: clean, corporate, data visualization kalau memungkinkan
   - Aspect ratio: 16:9 atau 4:3

3. **Detailed Information**
   - Lead paragraph: 2-3 kalimat overview
   - Data/statistic jika ada
   - Insight utama #1

### Halaman Selanjutnya (jika konten panjang)
- **Threshold**: Jika konten > 800 kata atau > 4 insight poin
- **Struktur per page**:
  - Sub-heading
  - Supporting image (optional, tapi disarankan setiap 2 page)
  - Detail insight
  - Data/case study
  
### Page Terakhir
- **CTA soft** (bukan hard selling):
  - "Ingin diskusi strategi untuk brand Anda? DM kami."
  - "Download checklist lengkap di link bio."
  - Atau tanpa CTA sama sekali, cukup value

## Kategori Konten

**Primary Categories:**
- `marketplace` — Shopee, TikTok Shop, Tokopedia insights
- `ads-strategy` — Performance ads, campaign optimization
- `industry-trends` — Tren e-commerce, AI transformation
- `case-study` — Success stories (anonymized jika perlu)
- `data-insights` — Analisis data, benchmarking

## Tags Best Practices
- 3-5 tags per artikel
- Mix: platform + taktik + industri
- Contoh: `["shopee", "ads-optimization", "fashion-retail"]`

## Content Topics (Fokus Value, Bukan Jualan)

### Tier 1: High-Value Educational
- Analisis perubahan marketplace (fee structure, algorithm update)
- Breakdown campaign yang perform vs tidak perform
- Strategi seasonal (Harbolnas, Ramadhan, etc)
- AI untuk e-commerce efficiency
- Cost optimization tanpa turunkan sales

### Tier 2: Tactical How-To
- Cara breakdown ACOS/CIR yang sehat
- 5 metrik yang harus di-track di Shopee Ads
- Setup TikTok Ads untuk produk skincare
- Audit toko: 10 hal yang wajib di-check

### Tier 3: Industry Commentary
- Prediksi tren Q1 2025
- Apa yang berubah di Meta Ads tahun ini
- Kenapa affiliate marketing penting untuk brand kecil

## Input yang Dibutuhkan

Untuk menjalankan workflow ini, kamu perlu:

1. **Topic/Angle** — Apa yang mau dibahas?
2. **Key Data Points** (optional) — Statistik, angka, benchmark
3. **Target Length** — Short (400-600 kata), Medium (600-1000 kata), Long (1000-1500 kata)
4. **Category** — Pilih dari list di atas
5. **Image Theme** — Deskripsi visual yang diinginkan untuk featured image

## Tools yang Digunakan

### 1. AI LLM (untuk generate konten)
- **Input**: Topic, angle, data points, target audience
- **Output**: Draft konten HTML lengkap dengan struktur yang rapi

### 2. Image Generation (untuk visual)
- **Tool**: `generate_image` (built-in Antigravity)
- **Input**: Prompt deskriptif berdasarkan topic
- **Output**: URL gambar yang di-upload ke cloud storage

### 3. Webhook Sender (untuk publish)
- **Script**: `execution/send_to_insights_webhook.py`
- **Input**: JSON payload lengkap
- **Output**: Konfirmasi sukses/gagal dari Supabase function

## Output Format (JSON untuk Webhook)

```json
{
  "title": "Judul Artikel Menarik — Hook yang Kuat",
  "slug": "judul-artikel-seo-friendly",
  "excerpt": "Ringkasan 1-2 kalimat untuk preview kartu artikel",
  "content": "<div class='article-container'><h1>Hook Headline</h1><img src='...' alt='...' /><p>Konten lengkap dalam HTML...</p></div>",
  "featured_image": "https://url-hasil-generation.jpg",
  "video_url": "https://youtube.com/watch?v=xxxxx",
  "category": "marketplace",
  "tags": ["shopee", "ads-optimization", "data-driven"],
  "author": "Digivise Team",
  "meta_description": "Deskripsi SEO-friendly 150-160 karakter"
}
```

## HTML Content Structure Best Practices

### Container Hierarchy
```html
<div class="insight-article">
  <!-- Page 1 -->
  <div class="page page-1">
    <h1 class="hook-headline">Admin Fee Naik 300% — Brand Anda Aman?</h1>
    <img src="..." alt="..." class="featured-image" />
    <div class="content-block">
      <p class="lead">Lead paragraph yang engaging...</p>
      <div class="data-callout">
        <strong>Data:</strong> 73% seller Shopee mengalami penurunan margin...
      </div>
      <h2>Insight #1: Mengapa Ini Terjadi</h2>
      <p>Detail insight...</p>
    </div>
  </div>

  <!-- Page 2 (if needed) -->
  <div class="page page-2">
    <h2>Strategi Bertahan di Tengah Perubahan</h2>
    <p>Konten lanjutan...</p>
  </div>

  <!-- Soft CTA -->
  <div class="closing-cta">
    <p>Ingin diskusi strategi untuk brand Anda? Hubungi kami di Instagram @digivise</p>
  </div>
</div>
```

### Styling Inline (Optional)
Bisa tambahkan inline CSS sederhana untuk readability:
```html
<style>
.hook-headline { font-size: 2em; font-weight: bold; color: #1a1a1a; }
.featured-image { width: 100%; max-width: 800px; height: auto; margin: 20px 0; }
.data-callout { background: #f0f4ff; padding: 16px; border-left: 4px solid #3b82f6; margin: 20px 0; }
.page { margin-bottom: 60px; page-break-after: always; }
</style>
```

## Quality Checklist

Sebelum publish, pastikan:

- [ ] Hook headline provoking dan relevan
- [ ] Featured image berkualitas tinggi (min 1200px width)
- [ ] Konten fokus pada value dan insights, bukan jualan
- [ ] Minimal 1 data point atau statistic (jika tersedia)
- [ ] Struktur HTML rapi dan semantic
- [ ] SEO meta description <= 160 karakter
- [ ] Tags relevan dan tidak spam
- [ ] Bahasa professional tapi approachable
- [ ] Tidak ada typo atau grammar error
- [ ] CTA soft (jika ada) tidak hard-selling

## Panjang Konten Berdasarkan Kompleksitas

| Complexity | Word Count | Halaman | Use Case |
|------------|-----------|---------|----------|
| Quick Insight | 400-600 | 1 | Tips praktis, update singkat |
| Standard Article | 600-1000 | 1-2 | Analisis medium, how-to |
| Deep Dive | 1000-1500 | 2-3 | Case study, breakdown comprehensive |

## Edge Cases & Troubleshooting

### Jika Image Generation Gagal
1. Retry dengan prompt yang lebih sederhana
2. Gunakan fallback: stock image atau template Canva
3. Log error untuk review manual

### Jika Webhook Return Error
1. Check payload structure (apakah sesuai schema?)
2. Verify endpoint URL masih aktif
3. Check authentication jika required
4. Retry maksimal 3x dengan exponential backoff

### Jika Konten Terlalu Panjang
1. Split menjadi series (Part 1, Part 2)
2. Atau condense: fokus ke 3-4 insight terkuat saja
3. Simpan sisanya untuk artikel terpisah

### Jika Topic Terlalu Teknikal untuk Audience
1. Sederhanakan dengan analogi
2. Breakdown step-by-step
3. Tambahkan visual explainer (diagram, flowchart)

## Learning Loop

Setiap kali run workflow ini:
1. **Track performa** — engagement, click, share
2. **Identify pattern** — topic mana yang paling resonate
3. **Update directive** — tambahkan best practice baru yang ditemukan
4. **Iterate prompt** — improve AI generation quality over time

## Contoh Flow End-to-End

**User memberikan input:**
- Topic: "Dampak kenaikan admin fee Shopee terhadap margin seller"
- Length: Medium (800 kata)
- Category: marketplace
- Tags: shopee, fee-structure, profitability

**AI Orchestration (Anda):**
1. Generate outline & draft konten
2. Generate featured image (prompt: "modern data visualization showing rising costs and profit margins, professional, clean")
3. Format ke HTML dengan struktur yang rapi
4. Compile JSON payload
5. Call `execution/send_to_insights_webhook.py`
6. Verify success & log result

**Output:**
- Artikel terpublish di Supabase backend
- Ready untuk ditampilkan di website/blog Digivise
- Bisa di-share ke social media

## Notes Tambahan

- **Konsistensi > Volume**: Lebih baik 1 artikel berkualitas tinggi per minggu daripada 5 artikel biasa-biasa saja
- **Data-driven storytelling**: Selalu cari cara untuk back-up claim dengan data
- **Avoid jargon overload**: Jika harus pakai istilah teknis, jelaskan singkat
- **Brand alignment**: Setiap artikel harus align dengan positioning Digivise sebagai "strategic partner", bukan sekadar vendor iklan

## Version History
- v1.0 (2025-12-03): Initial directive creation


import os
import sys
import json
import logging
import argparse
from datetime import datetime
import openai
from dotenv import load_dotenv

# Ensure the `execution` folder is on PYTHONPATH when running from project root
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# Local imports
try:
    from execution import research_content
    from execution import generate_article_images
    from execution import send_to_insights_webhook
    from execution import telegram_notify
except ImportError:
    # Fallback if the package structure is different
    import research_content
    import generate_article_images
    import send_to_insights_webhook
    import telegram_notify

# Logging configuration
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# Load environment variables (including TELEGRAM_BOT_TOKEN)
load_dotenv()

def generate_content_with_openai(topic: str, research_summary: str, category: str, length: str) -> str:
    """Generate the article HTML using the latest GPT‑5 model.
    The prompt forces the model to write **in Bahasa Indonesia**.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set in .env")

    client = openai.OpenAI(api_key=api_key)
    model_name = "gpt-5"  # placeholder for the newest model

    # Load directive for style guidance
    try:
        with open("directives/create_insight_content.md", "r", encoding="utf-8") as f:
            directive_content = f.read()
    except FileNotFoundError:
        logger.warning("Directive file missing – using default instructions")
        directive_content = "Create a professional insight article."

    # Prompt – note the Indonesian instruction
    prompt = f"""
You are an expert content writer for Digivise, a premium digital marketing agency.

CONTEXT:
{directive_content}

TASK:
Write a high‑quality insight article **in Bahasa Indonesia** based on the following research and parameters.

PARAMETERS:
- Topic: {topic}
- Category: {category}
- Target Length: {length}

RESEARCH MATERIAL:
{research_summary}

OUTPUT FORMAT:
Return ONLY the HTML inside a <div class='insight-article'>...</div>. Do NOT wrap in markdown code fences.

DATE CONTEXT:
Today is {datetime.now().strftime("%B %d, %Y")}.
If the topic discusses future planning, Q1 strategies, or "next year", assume the context is for {datetime.now().year + 1} (not {datetime.now().year}).
Ensure all date references are logically consistent with the current date.

FORMATTING REQUIREMENTS:
1. **Lists**: Use `<ul>` and `<li>` for ALL lists. Do NOT use paragraphs for lists.
2. **Data Callouts**: Use `<div class="data-callout">...</div>` for key statistics or data points.
3. **Creative Callouts**: Use `<div class="creative-callout">...</div>` for frameworks, steps, or strategic concepts.
4. **Structure**: Split content into 3 logical sections (Opening, Analysis, Closing) using `<section id="content-1">`, `<section id="content-2">`, `<section id="content-3">`.
"""

    logger.info("Sending request to OpenAI (GPT‑5)…")
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ]
    )
    # Clean possible markdown fences
    return response.choices[0].message.content.replace("```html", "").replace("```", "").strip()

def generate_metadata_with_openai(topic: str, content_preview: str) -> dict:
    """Generate title, slug, excerpt, tags, and meta description.
    The LLM is asked to respond in JSON format.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    client = openai.OpenAI(api_key=api_key)
    prompt = f"""
Based on the article topic "{topic}" and the first 1000 characters of the content, generate the following JSON fields **in Bahasa Indonesia**:
{{
  "title": "<catchy headline>",
  "slug": "<seo‑friendly slug>",
  "excerpt": "<short 2‑sentence summary>",
  "tags": ["tag1", "tag2", "tag3"],
  "meta_description": "<max 160 chars SEO description>"
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a JSON generator."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.0,
    )
    )
    result = json.loads(response.choices[0].message.content)
    
    # Append timestamp to slug to ensure uniqueness
    import time
    timestamp = int(time.time())
    result["slug"] = f"{result['slug']}-{timestamp}"
    
    return result

def extract_readable_text(html_content: str, max_chars: int = 1000) -> str:
    """Extract readable text from HTML for Telegram preview."""
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        # Fallback to simple tag stripping
        import re
        text = re.sub('<[^<]+?>', '', html_content)
        text = re.sub(r'\s+', ' ', text)
        return text[:max_chars] + "..." if len(text) > max_chars else text
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove style and script tags
    for tag in soup.find_all(['style', 'script']):
        tag.decompose()
    
    # Get text
    text = soup.get_text(separator='\n', strip=True)
    
    # Clean up multiple newlines
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    text = '\n\n'.join(lines)
    
    # Truncate
    if len(text) > max_chars:
        text = text[:max_chars] + "..."
    
    return text

def split_content_sections(html: str) -> tuple:
    """Split HTML content into 3 sections for content_1, content_2, content_3.
    Returns: (content_1, content_2, content_3)
    """
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        # Fallback: split by character count
        total_len = len(html)
        split_1 = total_len // 3
        split_2 = (total_len * 2) // 3
        return (html[:split_1], html[split_1:split_2], html[split_2:])
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Check if content already has section tags
    section_1 = soup.find('section', {'id': 'content-1'})
    section_2 = soup.find('section', {'id': 'content-2'})
    section_3 = soup.find('section', {'id': 'content-3'})
    
    if section_1 and section_2 and section_3:
        # GPT already generated with sections
        return (
            str(section_1),
            str(section_2),
            str(section_3)
        )
    
    # Fallback: auto-split by paragraph/header count
    elements = soup.find_all(['p', 'h2', 'h3', 'h4', 'div', 'ul', 'ol'])
    total = len(elements)
    
    if total < 3:
        # Too few elements, split HTML by length
        html_str = str(soup)
        total_len = len(html_str)
        split_1 = total_len // 3
        split_2 = (total_len * 2) // 3
        return (html_str[:split_1], html_str[split_1:split_2], html_str[split_2:])
    
    # Split into 3 parts
    split_1_idx = total // 3
    split_2_idx = (total * 2) // 3
    
    content_1_html = ''.join(str(elem) for elem in elements[:split_1_idx])
    content_2_html = ''.join(str(elem) for elem in elements[split_1_idx:split_2_idx])
    content_3_html = ''.join(str(elem) for elem in elements[split_2_idx:])
    
    return (content_1_html, content_2_html, content_3_html)

def generate_contextual_image_prompts(article_html: str, topic: str, category: str) -> list:
    """Generate 3 contextual image prompts based on article sections.
    Uses GPT to identify 3 key sections and create specific visual prompts for each.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    client = openai.OpenAI(api_key=api_key)
    
    prompt = f"""
Analyze this article about "{topic}" and identify 3 distinct key sections/paragraphs.
For each section, create a specific image generation prompt that visualizes that content.

Article content:
{article_html[:3000]}

Return JSON with this structure:
{{
  "image_prompts": [
    {{
      "section_summary": "Brief summary of what this section discusses",
      "image_prompt": "Detailed image generation prompt for professional data visualization or illustration"
    }},
    ... (2 more)
  ]
}}

Each image prompt should:
- Be specific to the section content
- Use professional business/data visualization style
- Avoid text in the image
- Be suitable for 16:9 landscape format
- Use Indonesian e-commerce context (Shopee, TikTok Shop, etc.)
"""
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a visual content strategist."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    
    result = json.loads(response.choices[0].message.content)
    return [item["image_prompt"] for item in result["image_prompts"]]

def run_workflow(topic: str, category: str = "marketplace", length: str = "medium", dry_run: bool = False):
    """Execute the full end‑to‑end workflow.
    If *dry_run* is True, a preview is sent to Telegram and the process stops.
    """
    logger.info(f"Starting Insight Workflow for topic: {topic}")

    # 1️⃣ Research
    logger.info("Step 1: Researching…")
    research_data = research_content.build_research_summary(topic)
    logger.info(f"Research completed – {len(research_data)} characters")

    # 2️⃣ Generate article content
    logger.info("Step 2: Generating content with OpenAI…")
    article_html = generate_content_with_openai(topic, research_data, category, length)

    # 3️⃣ Generate metadata (title, slug, etc.)
    logger.info("Step 3: Generating metadata…")
    metadata = generate_metadata_with_openai(topic, article_html[:1000])

    # 4️⃣ Generate 3 contextual images (ALWAYS - no placeholders)
    logger.info("Step 4: Generating 3 contextual images…")
    image_prompts = generate_contextual_image_prompts(article_html, topic, category)
    
    logger.info("Generating Image 1/3…")
    image_url_1 = generate_article_images.generate_image_fal(image_prompts[0])
    logger.info(f"Image 1 URL: {image_url_1}")
    
    logger.info("Generating Image 2/3…")
    image_url_2 = generate_article_images.generate_image_fal(image_prompts[1])
    logger.info(f"Image 2 URL: {image_url_2}")
    
    logger.info("Generating Image 3/3…")
    image_url_3 = generate_article_images.generate_image_fal(image_prompts[2])
    logger.info(f"Image 3 URL: {image_url_3}")

    # Ensure meta description length ≤ 160
    if len(metadata["meta_description"]) > 160:
        metadata["meta_description"] = metadata["meta_description"][:157] + "..."

    # 5️⃣ Split content into 3 sections
    logger.info("Step 5: Splitting content into 3 sections…")
    content_1, content_2, content_3 = split_content_sections(article_html)
    
    # 6️⃣ Prepare payload with new structure
    payload = {
        "title": metadata["title"],
        "slug": metadata["slug"],
        "excerpt": metadata["excerpt"],
        "content": article_html,  # Fallback for backward compatibility
        "content_1": content_1,
        "content_2": content_2,
        "content_3": content_3,
        "featured_image": image_url_1,
        "image_2": image_url_2,
        "image_3": image_url_3,
        "video_url": "",
        "category": category,
        "tags": metadata["tags"],
        "author": "Digivise Team",
        "meta_description": metadata["meta_description"],
        "is_published": True
    }

    if dry_run:
        # ---- PREVIEW TO TELEGRAM WITH APPROVAL BUTTONS ---------------------------
        # Extract readable text from HTML
        readable_content = extract_readable_text(article_html, max_chars=800)
        
        preview_text = (
            f"*🔎 Preview Artikel*\n\n"
            f"*📝 Judul*\n{metadata['title']}\n\n"
            f"*🔗 Slug*\n`{metadata['slug']}`\n\n"
            f"*📄 Excerpt*\n{metadata['excerpt']}\n\n"
            f"*🏷️ Tags*\n{', '.join(metadata['tags'])}\n\n"
            f"*🖼️ Generated Images*\n"
            f"[Image 1 - Featured]({image_url_1})\n"
            f"[Image 2 - Section 2]({image_url_2})\n"
            f"[Image 3 - Section 3]({image_url_3})\n\n"
            f"*📰 Article Content Preview*\n{readable_content}\n\n"
            f"_Klik tombol di bawah untuk Approve & Publish!_"
        )
        
        # Send with buttons and wait for response
        message_id = telegram_notify.send_approval_buttons(preview_text)
        if not message_id:
            logger.error("❌ Failed to send Telegram preview.")
            return

        logger.info("⏳ Preview sent. Waiting for user approval via Telegram...")
        
        # Wait for approval (timeout 10 minutes)
        status = telegram_notify.wait_for_approval(message_id, timeout=600)
        
        if status == "approved":
            logger.info("✅ User APPROVED via Telegram! Proceeding to publish...")
            # Continue to publish logic below (fall through)
        elif status == "rejected":
            logger.info("❌ User REJECTED via Telegram. Aborting.")
            return
        else:
            logger.info("⏱️ Approval TIMEOUT. Aborting.")
            return
    
    # ---- ACTUAL PUBLISH -------------------------------------------------------
    # (This runs if dry_run=False OR if dry_run=True AND user approved via Telegram)
    logger.info("Step 5: Publishing to webhook…")
    result = send_to_insights_webhook.send_to_webhook(payload)
    if result.get("success"):
        logger.info("✅ Workflow completed SUCCESSFULLY!")
    else:
        logger.error(f"❌ Workflow FAILED to publish: {result.get('error')}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Digivise Insight Content Workflow")
    parser.add_argument("topic", help="Topic of the article")
    parser.add_argument("--category", default="marketplace", help="Content category")
    parser.add_argument("--length", default="medium", help="Target length (short/medium/long)")
    parser.add_argument("--dry-run", action="store_true", help="Send preview to Telegram instead of publishing")
    args = parser.parse_args()
    run_workflow(args.topic, args.category, args.length, args.dry_run)


Berikut adalah Flow (alur kerja) dari sistem otomatisasi artikel insight kamu:

Flow End-to-End (
execution/run_insight_workflow.py
)
Input User
Kamu memberikan Topik, Kategori (misal: marketplace), dan Panjang (short/medium/long).
Riset Otomatis (Research)
Sistem mencari informasi relevan terkait topik tersebut (via execution.research_content) untuk dijadikan bahan dasar, agar isi artikel berbobot.
Generasi Konten (OpenAI/GPT-5)
Sistem menulis artikel lengkap dalam format HTML (Bahasa Indonesia).
Struktur dibagi menjadi 3 bagian logis: Opening, Analysis/Insight, dan Closing.
Generasi Metadata
Membuat Judul yang catchy, Slug SEO-friendly, Excerpt, Tags, dan Meta Description secara otomatis.
Generasi Visual (Fal.ai)
Sistem menganalisis isi artikel lalu membuat 3 Prompt Gambar yang spesifik untuk setiap bagian artikel.
Generate 3 gambar via Fal.ai:
Image 1: Featured Image (Hero utama).
Image 2: Visual pendukung di tengah artikel.
Image 3: Visual pelengkap di bagian akhir.
Splitting Content
HTML artikel dipecah menjadi 3 bagian (content_1, content_2, content_3) agar layout di frontend nanti bisa diselingi gambar "scrollytelling".
Preview & Approval (via Telegram) – Jika mode --dry-run aktif
Bot mengirim preview lengkap (Judul, Excerpt, Gambar, Isi Artikel) ke Telegram kamu.
Ada tombol Approve atau Reject.
Jika kamu klik Approve, sistem lanjut ke tahap publish.
Publishing (Webhook)
Sistem mengirim payload data lengkap (JSON) ke webhook Supabase/n8n kamu untuk disimpan ke database dan tayang di website.