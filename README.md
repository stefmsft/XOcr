# XOcr - OCR + AI Document Analysis Pipeline

XOcr is a powerful document processing tool that combines OCR (Optical Character Recognition) with AI analysis to extract, structure, and format data from PDF and image files. It's designed with a flexible profile system to handle different document types like bank statements, invoices, and general documents.

## 🚀 Features

- **Advanced OCR**: Uses PaddleOCR for high-accuracy text extraction with 80+ language support
- **Position-Aware Processing**: Detects table structures and column layouts for complex documents
- **Flexible Profile System**: Configurable document type handling (bank statements, invoices, etc.)
- **AI Integration**: Ready for OpenAI/Anthropic integration for intelligent data structuring
- **Multiple Output Formats**: Raw text, structured JSON, and formatted Markdown
- **Bank Statement Specialization**: Automatic Credit/Debit column detection

## 📋 Requirements

- Python 3.11+
- Virtual environment (recommended)

## 🛠️ Installation

```bash
# Clone or navigate to the project directory
cd XOcr

# Create and activate virtual environment
python -m venv .
Scripts\activate  # Windows
# source bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
```

## ⚙️ Configuration

Edit `.env` file:
```bash
# OCR Settings
OCR_LANGUAGE=fr  # or 'en', 'es', etc.

# AI Provider (choose one)
ANTHROPIC_API_KEY=your_anthropic_key_here
# OPENAI_API_KEY=your_openai_key_here

# Default Profile
DEFAULT_PROFILE=bank
```

## 📖 Usage

### Basic Commands

```bash
# Process with default profile (from .env)
python main.py document.pdf

# Use specific profile
python main.py document.pdf --profile bank

# Raw OCR only (no AI processing)
python main.py document.pdf --raw-only

# Force position detection (override profile)
python main.py document.pdf --with-positions

# Custom output directory
python main.py document.pdf --output-dir ./results
```

### Bank Statement Processing

```bash
# Optimized for bank statements with column detection
python main.py bank_statement.pdf --profile bank
```

**Output files:**
- `*_raw.txt` - Raw OCR text
- `*_positions.json` - Detailed position data for each text element
- `*_table_analysis.json` - Column structure and Credit/Debit classification

## 📂 Profile System

### Available Profiles

- **`bank`**: Bank statement processing with transaction table detection
- **`default`**: General document processing

### Creating Custom Profiles

Create a new YAML file in `profiles/` directory:

```yaml
name: invoice
description: Invoice processing profile
document_type: invoice

ocr_settings:
  with_positions: true
  language: en
  min_confidence: 0.7
  params:
    use_angle_cls: true
    high_resolution: false

areas_of_interest:
  priority_sections:
    - header_info
    - line_items
    - totals
  ignore_patterns:
    - watermarks
    - footer_text

# ... additional configuration
```

## 🏦 Bank Statement Features

The bank profile provides specialized processing for financial documents:

### Column Detection
- **Date Column**: Automatically detects date formats (DD/MM, DD/MM/YYYY)
- **Description Column**: Transaction descriptions and references
- **Debit Column**: Outgoing amounts (withdrawals, payments)
- **Credit Column**: Incoming amounts (deposits, transfers)

### Debug Output
```bash
DEBUG: Amount '6,50' -> Column 3 (x=922)    # Debit
DEBUG: Amount '600,00' -> Column 4 (x=1084) # Credit
DEBUG: Bank analysis - Date col: 0, Desc col: 2, Debit col: 3, Credit col: 4
```

### Example Bank Statement Processing

```bash
python main.py bank_statement.pdf --profile bank
```

**Console Output:**
```
Using profile: bank (document_type: bank)
Processing bank_statement.pdf...
OCR settings: positions=True, language=fr
Analyzing table structure...
DEBUG: Detected column boundaries: [29, 114, 216, 904, 1084]
DEBUG: Amount '6,50' -> Column 3 (x=922)
DEBUG: Bank analysis - Date col: 0, Desc col: 2, Debit col: 3, Credit col: 4
Raw OCR output saved to: output/bank_statement_raw.txt
Position data saved to: output/bank_statement_positions.json  
Table analysis saved to: output/bank_statement_table_analysis.json
Detected 5 columns at x-positions: [29, 114, 216, 904, 1084]
```

## 🎯 Supported Formats

### Input Formats
- **PDF**: Both text-based and scanned PDFs
- **Images**: PNG, JPG, JPEG, TIFF, BMP

### Output Formats
- **TXT**: Raw extracted text
- **JSON**: Structured data with positions and analysis
- **MD**: Formatted presentation (future AI integration)

## 🤖 AI Integration (Coming Soon)

XOcr is designed for AI integration to provide:
- Intelligent data extraction based on document type
- Structured JSON output with semantic understanding
- Clean Markdown formatting for human-readable summaries

## 📁 Project Structure

```
XOcr/
├── main.py                 # CLI entry point
├── ocr_engine.py          # PaddleOCR processing
├── profile_manager.py     # Profile system
├── profiles/              # Document type profiles
│   ├── default.yaml       # General documents
│   └── bank.yaml         # Bank statements
├── requirements.txt       # Dependencies
├── .env.example          # Configuration template
├── CLAUDE.md             # Developer documentation
└── README.md             # This file
```

## 🔧 Development

### Adding OCR Languages

Update profile or use CLI:
```bash
python main.py document.pdf --profile bank  # Uses profile language setting
```

Supported languages: en, fr, es, de, it, pt, ru, zh, ja, ko, and 70+ more.

### Debugging

Enable detailed output by checking the console for DEBUG messages during processing. This shows:
- Column boundary detection
- Text element positioning
- Amount classification (Credit vs Debit)

### Testing

```bash
# Test with different document types
python main.py sample.pdf --profile bank
python main.py invoice.pdf --profile default

# Compare raw vs structured output
python main.py document.pdf --raw-only
python main.py document.pdf --with-positions
```

## 🐛 Troubleshooting

### Common Issues

1. **ImportError**: Missing dependencies
   ```bash
   pip install -r requirements.txt
   ```

2. **Profile not found**: Check profile name and file exists
   ```bash
   ls profiles/  # List available profiles
   ```

3. **OCR accuracy issues**: Try different language settings or higher resolution
   ```yaml
   ocr_settings:
     language: fr  # Match document language
     params:
       high_resolution: true
   ```

4. **Column detection problems**: Check DEBUG output for boundary detection
   - Ensure document has clear column structure
   - Try adjusting `min_gap` in column detection algorithm

## 📈 Performance Tips

- Use appropriate profiles for document types
- Enable `high_resolution` for low-quality scans
- Use `--raw-only` for simple text extraction
- Process single pages for large documents

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🔗 Related Tools

- **PaddleOCR**: Core OCR engine
- **PyMuPDF**: PDF processing
- **Click**: Command-line interface
- **PyYAML**: Profile configuration

---

For detailed technical documentation, see [CLAUDE.md](CLAUDE.md).