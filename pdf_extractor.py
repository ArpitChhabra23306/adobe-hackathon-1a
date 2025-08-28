import os
import json
import sys
from pathlib import Path
import re
from typing import List, Dict, Optional
import logging

# Use PyPDF2 (Mac-compatible)
try:
    from PyPDF2 import PdfReader
import utils.transport
import utils.session
    PDF_LIBRARY = "PyPDF2"
except ImportError:
    print("Error: Please install PyPDF2:")
    print("pip install PyPDF2==3.0.1")
    sys.exit(1)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFStructureExtractor:
    def __init__(self):
        self.common_title_indicators = [
            'title', 'subject', 'heading', 'document', 'report', 'form', 'application'
        ]
        
    def extract_text_from_pdf(self, pdf_path: str) -> List[Dict]:
        """Extract text from PDF using PyPDF2"""
        try:
            reader = PdfReader(pdf_path)
            extracted_text = []
            
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                
                # Split into lines and analyze
                lines = text.split('\n')
                for line_num, line in enumerate(lines):
                    line = line.strip()
                    if line and not line.isspace():
                        # Estimate importance based on position and content
                        estimated_size = self.estimate_font_size(line, line_num, len(lines))
                        
                        extracted_text.append({
                            "text": line,
                            "page": page_num + 1,
                            "estimated_size": estimated_size,
                            "line_position": line_num,
                            "total_lines": len(lines)
                        })
            
            return extracted_text
            
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {e}")
            return []
    
    def estimate_font_size(self, text: str, line_pos: int, total_lines: int) -> float:
        """Estimate font size based on text characteristics and position"""
        base_size = 12.0
        
        # Title indicators (likely larger)
        if line_pos < 3:  # First few lines
            base_size += 4
        
        # All caps might indicate heading
        if text.isupper() and len(text) > 3:
            base_size += 2
        
        # Short lines at top might be titles/headings
        if len(text) < 50 and line_pos < 5:
            base_size += 1
        
        # Very long lines are likely body text
        if len(text) > 100:
            base_size -= 1
        
        # Lines with numbers/dates are likely smaller
        if re.search(r'\d{2,}', text):
            base_size -= 0.5
        
        return base_size
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Remove common artifacts but keep meaningful content
        text = re.sub(r'^[\d\.\-\s]*', '', text)  # Remove leading numbers
        
        return text
    
    def is_likely_heading(self, text: str) -> bool:
        """Determine if text is likely a heading"""
        text = text.strip()
        
        # Skip if too short or too long
        if len(text) < 3 or len(text) > 150:
            return False
        
        # Skip common non-heading patterns
        skip_patterns = [
            r'^\d+$',  # Just numbers
            r'^page \d+',  # Page numbers
            r'^figure \d+',  # Figure captions
            r'^table \d+',  # Table captions
            r'^\w+@\w+',  # Email addresses
            r'^https?://',  # URLs
            r'^[^\w\s]+$',  # Only special characters
        ]
        
        for pattern in skip_patterns:
            if re.match(pattern, text.lower()):
                return False
        
        return True
    
    def detect_title(self, text_items: List[Dict]) -> Optional[str]:
        """Detect document title"""
        if not text_items:
            return None
        
        # Look for title in first page, first few lines
        first_page_items = [item for item in text_items if item["page"] == 1]
        
        if not first_page_items:
            return None
        
        # Find the item with highest estimated size in first few lines
        top_items = [item for item in first_page_items if item["line_position"] < 5]
        
        if top_items:
            # Sort by estimated size, then by position
            title_candidate = max(top_items, key=lambda x: (x["estimated_size"], -x["line_position"]))
            
            title_text = self.clean_text(title_candidate["text"])
            if title_text and len(title_text) > 5:
                return title_text
        
        return None
    
    def classify_heading_level(self, item: Dict, title_text: str = None) -> Optional[str]:
        """Classify text as H1, H2, or H3"""
        text = item["text"].strip()
        
        # Skip if it's the title
        if title_text and self.clean_text(text) == title_text:
            return None
        
        # Must be likely heading
        if not self.is_likely_heading(text):
            return None
        
        estimated_size = item["estimated_size"]
        line_pos = item["line_position"]
        
        # Classification based on estimated size and position
        if estimated_size >= 16:
            return 'H1'
        elif estimated_size >= 14:
            return 'H2'
        elif estimated_size >= 12.5:
            return 'H3'
        
        # Secondary classification for structured documents
        # Check for numbered sections
        if re.match(r'^\d+\.?\s+[A-Za-z]', text):
            if estimated_size >= 13:
                return 'H1'
            elif estimated_size >= 12:
                return 'H2'
            else:
                return 'H3'
        
        return None
    
    def extract_outline(self, pdf_path: str) -> Dict:
        """Main function to extract document outline"""
        try:
            logger.info(f"Processing PDF: {pdf_path} (using {PDF_LIBRARY})")
            
            # Extract text
            text_items = self.extract_text_from_pdf(pdf_path)
            
            if not text_items:
                logger.warning("No text found in PDF")
                return {"title": "", "outline": []}
            
            # Detect title
            title = self.detect_title(text_items)
            if title:
                title = re.sub(r'\s+', ' ', title).strip()
            
            logger.info(f"Detected title: {title}")
            
            # Extract headings
            outline = []
            seen_headings = set()
            
            for item in text_items:
                level = self.classify_heading_level(item, title)
                if level:
                    cleaned_text = self.clean_text(item["text"])
                    
                    if cleaned_text and cleaned_text not in seen_headings and len(cleaned_text) > 2:
                        outline.append({
                            "level": level,
                            "text": cleaned_text,
                            "page": item["page"]
                        })
                        seen_headings.add(cleaned_text)
            
            # Sort by page and level priority
            outline.sort(key=lambda x: (x["page"], ['H1', 'H2', 'H3'].index(x["level"])))
            
            # Limit to reasonable number of headings
            if len(outline) > 20:
                outline = outline[:20]
            
            result = {
                "title": title or "",
                "outline": outline
            }
            
            logger.info(f"Extracted {len(outline)} headings")
            return result
            
        except Exception as e:
            logger.error(f"Error processing {pdf_path}: {str(e)}")
            return {"title": "", "outline": []}

def process_pdf_file(input_path: str, output_path: str):
    """Process a single PDF file"""
    extractor = PDFStructureExtractor()
    result = extractor.extract_outline(input_path)
    
    # Write output
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Output saved to: {output_path}")

def main():
    """Main function for Docker execution"""
    input_dir = Path("/app/input")
    output_dir = Path("/app/output")
    
    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if not input_dir.exists():
        logger.error(f"Input directory {input_dir} not found")
        sys.exit(1)
    
    # Process all PDF files in input directory
    pdf_files = list(input_dir.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning("No PDF files found in input directory")
        return
    
    for pdf_file in pdf_files:
        output_file = output_dir / f"{pdf_file.stem}.json"
        logger.info(f"Processing: {pdf_file.name}")
        
        try:
            process_pdf_file(str(pdf_file), str(output_file))
        except Exception as e:
            logger.error(f"Failed to process {pdf_file.name}: {str(e)}")
            # Create empty output for failed files
            with open(output_file, 'w') as f:
                json.dump({"title": "", "outline": []}, f, indent=2)

if __name__ == "__main__":
    main()