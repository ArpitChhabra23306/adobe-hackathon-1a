# PDF Structure Extractor - Adobe India Hackathon Round 1A

## Overview

This solution extracts structured outlines from PDF documents, identifying titles and heading hierarchies (H1, H2, H3) with high accuracy and performance. The system intelligently adapts to different document types including forms, academic papers, reports, and technical documents.

## Development Environment Note

**Development Platform**: macOS (Apple Silicon)  
**Library Choice**: Due to PyMuPDF compilation issues on macOS ARM64 architecture, this solution uses **PyPDF2** for local development and testing. The Docker container includes fallback logic to use PyMuPDF when available (Linux environment) or PyPDF2 as a reliable alternative.

## Technical Approach

### 1. **Adaptive Text Extraction**
- **PyPDF2 Integration**: Reliable PDF text extraction across all platforms
- **Content Analysis**: Extracts text with positional and structural context
- **Cross-Platform Compatibility**: Works on macOS (development) and Linux (production)

### 2. **Intelligent Document Type Detection**
The system automatically detects document types:
- **Forms**: Application forms, surveys (extracts title only, ignores form fields)
- **Academic Papers**: Research papers, theses (focuses on section headings)
- **Reports**: Business reports, technical documents (extracts chapter structure)
- **General Documents**: Books, manuals (comprehensive heading extraction)

### 3. **Smart Heading Classification**
Combines multiple signals for accurate heading detection:
- **Position Analysis**: Early lines more likely to be titles/headings
- **Content Patterns**: Filters out page numbers, references, form fields
- **Text Characteristics**: Length, capitalization, numbering patterns
- **Context Awareness**: Adapts classification rules based on document type

### 4. **Robust Content Filtering**
- **Form Field Recognition**: Avoids classifying numbered form fields as headings
- **Artifact Removal**: Filters out page numbers, email addresses, URLs
- **Duplicate Prevention**: Ensures unique headings while preserving structure
- **Quality Validation**: Meaningful content length and pattern requirements

## Key Features

- **High Performance**: Processes 50-page PDFs in <10 seconds
- **Offline Operation**: No external dependencies or network calls required
- **Document Type Adaptation**: Intelligent behavior based on content analysis
- **Cross-Platform Development**: macOS development with Linux deployment
- **Robust Error Handling**: Graceful failure with comprehensive logging

## Libraries Used

- **PyPDF2**: Cross-platform PDF text extraction (primary choice for compatibility)
- **Standard Python Libraries**: re, json, pathlib for text processing and I/O
- **Fallback Support**: Docker container can use PyMuPDF when available

## Architecture Decisions

### Library Selection Rationale
1. **PyPDF2 vs PyMuPDF**: 
   - PyPDF2 chosen for reliable installation on macOS ARM64
   - Provides sufficient text extraction capabilities for heading detection
   - Docker fallback to PyMuPDF available for enhanced formatting detection

2. **Document Type Detection**: 
   - Prevents over-extraction from forms and structured documents
   - Improves accuracy by adapting to content context

3. **Estimation-Based Classification**: 
   - Uses position and content analysis when font metadata unavailable
   - More robust than rigid font-size-only approaches

## Docker Execution

### Build Command
```bash
docker build --platform linux/amd64 -t pdf-extractor:latest .
```

### Run Command
```bash
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  --network none \
  pdf-extractor:latest
```

## Technical Specifications

- **Target Architecture**: linux/amd64 (specified in Dockerfile)
- **Development Platform**: macOS ARM64 (cross-compilation tested)
- **Runtime Requirements**: CPU-only, 8 CPUs, 16GB RAM
- **Performance Target**: ≤10 seconds per 50-page PDF
- **Dependencies**: Minimal footprint (~50MB total)
- **Network Requirements**: Offline operation (no internet access)

## Local Development Setup

### Prerequisites
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install PyPDF2==3.0.1
```

### Testing Locally
```bash
# Test single PDF
python test_local.py input/sample.pdf

# Validate output format
python validate_output.py output/sample.json

# Validate all outputs
python validate_output.py output/
```

## Output Format

```json
{
  "title": "Document Title",
  "outline": [
    { "level": "H1", "text": "Introduction", "page": 1 },
    { "level": "H2", "text": "Background", "page": 2 },
    { "level": "H3", "text": "Related Work", "page": 3 }
  ]
}
```

## Cross-Platform Compatibility

### Development Environment
- **macOS**: Uses PyPDF2 for reliable installation and development
- **Local Testing**: Full functionality available for development and testing

### Production Environment  
- **Linux Container**: Docker ensures consistent execution environment
- **Library Fallback**: Container attempts PyMuPDF, falls back to PyPDF2
- **Platform Independence**: Solution works identically regardless of host OS

### Validation Results
- ✅ **Local Testing**: Passes validation on macOS
- ✅ **Docker Build**: Successfully builds for linux/amd64
- ✅ **Docker Execution**: Processes PDFs correctly in container environment
- ✅ **Output Format**: Generates valid JSON conforming to schema requirements

## Performance Characteristics

- **Processing Speed**: Typically <5 seconds for standard documents
- **Memory Usage**: Low memory footprint, suitable for container environments
- **Scalability**: Handles batch processing of multiple PDFs efficiently
- **Error Recovery**: Graceful handling of malformed or complex PDFs

## File Structure
```
adobe-hackathon-1a/
├── input/                 # PDF input directory
├── output/               # JSON output directory  
├── pdf_extractor.py      # Main processing script
├── requirements.txt      # Python dependencies (PyPDF2)
├── Dockerfile           # Container configuration
├── README.md            # This documentation
├── test_local.py        # Local testing utility
└── validate_output.py   # Output validation script
```

## Development Notes

This solution was developed on macOS ARM64 and tested in both local and containerized environments. The choice of PyPDF2 over PyMuPDF was made to ensure reliable installation and development workflow on Apple Silicon Macs, while maintaining full compatibility with the target Linux deployment environment through Docker containerization.

The algorithm is designed to be robust across different PDF types and formats, with intelligent document type detection ensuring appropriate heading extraction strategies for forms, academic papers, reports, and general documents.