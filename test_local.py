import os
import sys
import json
from pathlib import Path

# Add the current directory to path to import our main module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_extractor import PDFStructureExtractor

def test_pdf_extraction(pdf_path: str):
    """Test the PDF extraction on a single file"""
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file {pdf_path} not found")
        return
    
    print(f"Testing PDF extraction on: {pdf_path}")
    print("-" * 50)
    
    extractor = PDFStructureExtractor()
    result = extractor.extract_outline(pdf_path)
    
    print(f"Title: {result['title']}")
    print(f"Found {len(result['outline'])} headings:")
    print()
    
    for item in result['outline']:
        print(f"  {item['level']}: {item['text']} (Page {item['page']})")
    
    print("\nFull JSON output:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # Save to file
    output_path = f"{Path(pdf_path).stem}_output.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\nOutput saved to: {output_path}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python test_local.py <pdf_file_path>")
        print("Example: python test_local.py sample.pdf")
        return
    
    pdf_path = sys.argv[1]
    test_pdf_extraction(pdf_path)

if __name__ == "__main__":
    main()