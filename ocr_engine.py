"""
OCR Engine using PaddleOCR for text extraction from PDFs and images.
Enhanced with position detection for table/column recognition.
"""

from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
import io
import numpy as np
import json
from typing import Union, List, Dict, Tuple
from paddleocr import PaddleOCR


class OCREngine:
    """
    OCR Engine supporting PDF and image files using PaddleOCR.
    """
    
    def __init__(self, lang='en'):
        """
        Initialize OCR engine.
        
        Args:
            lang: Language code for OCR (default: 'en')
        """
        self.ocr = PaddleOCR(
            use_angle_cls=True, 
            lang=lang
        )
        
    def extract_text(self, file_path: Union[str, Path], with_positions=False) -> Union[str, Tuple[str, Dict]]:
        """
        Extract text from PDF or image file.
        
        Args:
            file_path: Path to the input file
            with_positions: If True, also return position information
            
        Returns:
            If with_positions=False: Extracted text as string
            If with_positions=True: Tuple of (text, position_data)
        """
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            if with_positions:
                return self._extract_from_pdf_with_positions(file_path)
            else:
                return self._extract_from_pdf(file_path)
        else:
            if with_positions:
                return self._extract_from_image_with_positions(file_path)
            else:
                return self._extract_from_image(file_path)
    
    def _extract_from_pdf(self, pdf_path: Path) -> str:
        """
        Extract text from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Combined text from all pages
        """
        text_content = []
        
        # Open PDF
        pdf_document = fitz.open(pdf_path)
        
        for page_num in range(pdf_document.page_count):
            page = pdf_document[page_num]
            
            # Try to extract text directly first (for text-based PDFs)
            direct_text = page.get_text().strip()
            if direct_text:
                text_content.append(f"=== PAGE {page_num + 1} (TEXT) ===\n{direct_text}\n")
            else:
                # Convert page to image for OCR (for scanned PDFs)
                pix = page.get_pixmap()
                img_data = pix.tobytes("png")
                
                # Convert to PIL Image for OCR
                image = Image.open(io.BytesIO(img_data))
                ocr_text = self._ocr_image(image)
                text_content.append(f"=== PAGE {page_num + 1} (OCR) ===\n{ocr_text}\n")
        
        pdf_document.close()
        return "\n".join(text_content)
    
    def _extract_from_image(self, image_path: Path) -> str:
        """
        Extract text from image file.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text
        """
        image = Image.open(image_path)
        return self._ocr_image(image)
    
    def _ocr_image(self, image: Image.Image) -> str:
        """
        Perform OCR on PIL Image.
        
        Args:
            image: PIL Image object
            
        Returns:
            Extracted text
        """
        # Convert PIL Image to numpy array for PaddleOCR
        img_array = np.array(image)
        
        # Perform OCR
        results = self.ocr.ocr(img_array)
        
        # Extract text from results
        text_lines = []
        if results and results[0]:
            for line in results[0]:
                if line and len(line) > 1:
                    text_lines.append(line[1][0])
        
        return "\n".join(text_lines)
    
    def _extract_from_pdf_with_positions(self, pdf_path: Path) -> Tuple[str, Dict]:
        """
        Extract text from PDF with position information.
        Forces OCR processing to get position data even for text-based PDFs.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (text, position_data)
        """
        text_content = []
        position_data = {"pages": []}
        
        # Open PDF
        pdf_document = fitz.open(pdf_path)
        
        for page_num in range(pdf_document.page_count):
            page = pdf_document[page_num]
            page_data = {"page_number": page_num + 1, "elements": []}
            
            # For position detection, always convert to image and use OCR
            # This ensures we get precise position data
            pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0))  # Higher resolution for better OCR
            img_data = pix.tobytes("png")
            
            # Convert to PIL Image for OCR
            image = Image.open(io.BytesIO(img_data))
            ocr_text, ocr_positions = self._ocr_image_with_positions(image)
            text_content.append(f"=== PAGE {page_num + 1} (OCR) ===\n{ocr_text}\n")
            
            page_data["type"] = "ocr_based"
            page_data["elements"] = ocr_positions
            
            position_data["pages"].append(page_data)
        
        pdf_document.close()
        return "\n".join(text_content), position_data
    
    def _extract_from_image_with_positions(self, image_path: Path) -> Tuple[str, Dict]:
        """
        Extract text from image file with positions.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (text, position_data)
        """
        image = Image.open(image_path)
        text, positions = self._ocr_image_with_positions(image)
        
        position_data = {
            "pages": [{
                "page_number": 1,
                "type": "ocr_based",
                "elements": positions
            }]
        }
        
        return text, position_data
    
    def _ocr_image_with_positions(self, image: Image.Image) -> Tuple[str, List[Dict]]:
        """
        Perform OCR on PIL Image with position information.
        
        Args:
            image: PIL Image object
            
        Returns:
            Tuple of (text, position_elements)
        """
        # Convert PIL Image to numpy array for PaddleOCR
        img_array = np.array(image)
        
        # Perform OCR
        results = self.ocr.ocr(img_array)
        
        # Debug: Print results structure
        print(f"DEBUG: OCR results type: {type(results)}")
        if results:
            print(f"DEBUG: OCR results length: {len(results)}")
            if results[0]:
                print(f"DEBUG: First page results length: {len(results[0])}")
                if len(results[0]) > 0:
                    # Safely access the first element
                    first_page = results[0]
                    if isinstance(first_page, list) and len(first_page) > 0:
                        print(f"DEBUG: First element type: {type(first_page[0])}")
                        print(f"DEBUG: First element: {first_page[0]}")
                    else:
                        print(f"DEBUG: Unexpected first_page structure: {first_page}")
            else:
                print("DEBUG: results[0] is None or empty")
        
        # Extract text and positions from results
        text_lines = []
        position_elements = []
        
        if results and len(results) > 0:
            # Handle PaddleOCR dictionary result structure
            page_result = results[0]
            
            if isinstance(page_result, dict):
                # Extract from PaddleOCR structured result
                rec_texts = page_result.get('rec_texts', [])
                rec_polys = page_result.get('rec_polys', [])
                rec_scores = page_result.get('rec_scores', [])
                
                print(f"DEBUG: Found {len(rec_texts)} texts, {len(rec_polys)} polys, {len(rec_scores)} scores")
                
                # Combine texts, coordinates, and scores
                for i, text in enumerate(rec_texts):
                    if i < len(rec_polys) and i < len(rec_scores):
                        coords = rec_polys[i]
                        confidence = rec_scores[i]
                        
                        text_lines.append(text)
                        
                        # Convert numpy array to list of points if needed
                        if hasattr(coords, 'tolist'):
                            coords_list = coords.tolist()
                        else:
                            coords_list = coords
                        
                        # Calculate bounding box from coordinates
                        x_coords = [point[0] for point in coords_list]
                        y_coords = [point[1] for point in coords_list]
                        
                        element = {
                            "text": text,
                            "confidence": confidence,
                            "bbox": {
                                "x_min": min(x_coords),
                                "y_min": min(y_coords),
                                "x_max": max(x_coords),
                                "y_max": max(y_coords)
                            },
                            "coordinates": coords_list
                        }
                        position_elements.append(element)
                        # print(f"DEBUG: Added element: text='{text[:20]}...', x={element['bbox']['x_min']}")
                    else:
                        print(f"DEBUG: Missing data for text {i}: '{text}'")
            
            elif isinstance(page_result, list):
                # Handle old format (list of [coords, (text, confidence)])
                for i, line in enumerate(page_result):
                    print(f"DEBUG: Processing line {i}: {line}")
                    
                    if line and len(line) >= 2:
                        coords = line[0]
                        text_info = line[1]
                        
                        if text_info:
                            if isinstance(text_info, (list, tuple)) and len(text_info) > 0:
                                text = text_info[0]
                                confidence = text_info[1] if len(text_info) > 1 else 1.0
                            elif isinstance(text_info, str):
                                text = text_info
                                confidence = 1.0
                            else:
                                print(f"DEBUG: Unexpected text_info format: {text_info}")
                                continue
                            
                            text_lines.append(text)
                            
                            # Calculate bounding box from coordinates
                            if coords and len(coords) >= 4:
                                x_coords = [point[0] for point in coords]
                                y_coords = [point[1] for point in coords]
                                
                                element = {
                                    "text": text,
                                    "confidence": confidence,
                                    "bbox": {
                                        "x_min": min(x_coords),
                                        "y_min": min(y_coords),
                                        "x_max": max(x_coords),
                                        "y_max": max(y_coords)
                                    },
                                    "coordinates": coords
                                }
                                position_elements.append(element)
                            else:
                                print(f"DEBUG: Invalid coordinates for text '{text}': {coords}")
            else:
                print(f"DEBUG: Unexpected page_result type: {type(page_result)}")
        else:
            print("DEBUG: No OCR results found or empty results")
        
        print(f"DEBUG: Found {len(position_elements)} text elements with positions")
        return "\n".join(text_lines), position_elements
    
    def analyze_table_structure(self, position_data: Dict) -> Dict:
        """
        Analyze table structure from position data for bank statements.
        
        Args:
            position_data: Position information from OCR
            
        Returns:
            Table structure analysis
        """
        analysis = {
            "detected_columns": [],
            "rows": [],
            "column_boundaries": []
        }
        
        for page in position_data["pages"]:
            if page["type"] == "ocr_based" and page["elements"]:
                elements = page["elements"]
                
                # Sort elements by vertical position (top to bottom)
                elements.sort(key=lambda x: x["bbox"]["y_min"])
                
                # Group elements into rows based on y-position
                rows = []
                current_row = []
                current_y = None
                y_tolerance = 10  # pixels tolerance for same row
                
                for element in elements:
                    element_y = element["bbox"]["y_min"]
                    
                    if current_y is None or abs(element_y - current_y) <= y_tolerance:
                        current_row.append(element)
                        current_y = element_y if current_y is None else current_y
                    else:
                        if current_row:
                            # Sort row elements by x-position (left to right)
                            current_row.sort(key=lambda x: x["bbox"]["x_min"])
                            rows.append(current_row)
                        current_row = [element]
                        current_y = element_y
                
                # Don't forget the last row
                if current_row:
                    current_row.sort(key=lambda x: x["bbox"]["x_min"])
                    rows.append(current_row)
                
                # Detect column boundaries first
                if rows:
                    # Analyze x-positions to detect columns
                    all_x_positions = []
                    for row in rows:
                        for element in row:
                            all_x_positions.append(element["bbox"]["x_min"])
                    
                    # Find column boundaries using clustering
                    all_x_positions.sort()
                    column_boundaries = self._detect_column_boundaries(all_x_positions)
                    analysis["column_boundaries"] = column_boundaries
                    
                    print(f"DEBUG: Detected column boundaries: {column_boundaries}")
                    
                    # Classify elements into columns
                    classified_rows = []
                    for row_idx, row in enumerate(rows):
                        classified_row = {
                            "row_index": row_idx,
                            "y_position": row[0]["bbox"]["y_min"] if row else 0,
                            "elements_by_column": {}
                        }
                        
                        for element in row:
                            column_index = self._classify_to_column(
                                element["bbox"]["x_min"], 
                                column_boundaries
                            )
                            
                            # Group elements by column
                            if column_index not in classified_row["elements_by_column"]:
                                classified_row["elements_by_column"][column_index] = []
                            
                            element_summary = {
                                "text": element["text"],
                                "x_position": element["bbox"]["x_min"],
                                "confidence": element["confidence"]
                            }
                            classified_row["elements_by_column"][column_index].append(element_summary)
                            
                            # Show column assignment for amounts
                            text = element["text"]
                            if any(char in text for char in "0123456789,." ) and len(text) <= 10:
                                print(f"DEBUG: Amount '{text}' -> Column {column_index} (x={element['bbox']['x_min']})")
                        
                        classified_rows.append(classified_row)
                    
                    analysis["rows"] = classified_rows
                    analysis["total_rows"] = len(classified_rows)
                    analysis["detected_columns"] = [f"Column_{i}" for i in range(len(column_boundaries))]
                    
                    # Bank statement specific analysis
                    analysis["bank_analysis"] = self._analyze_bank_statement_structure(classified_rows, column_boundaries)
        
        return analysis
    
    def _detect_column_boundaries(self, x_positions: List[float], min_gap=30) -> List[float]:
        """
        Detect column boundaries from x-positions.
        
        Args:
            x_positions: Sorted list of x-coordinates
            min_gap: Minimum gap to consider as column boundary
            
        Returns:
            List of column boundary x-coordinates
        """
        if not x_positions:
            return []
        
        boundaries = [x_positions[0]]
        
        for i in range(1, len(x_positions)):
            if x_positions[i] - x_positions[i-1] > min_gap:
                boundaries.append(x_positions[i])
        
        return boundaries
    
    def _classify_to_column(self, x_position: float, column_boundaries: List[float]) -> int:
        """
        Classify an x-position to a column index.
        
        Args:
            x_position: X-coordinate to classify
            column_boundaries: List of column boundary positions
            
        Returns:
            Column index (0-based)
        """
        for i, boundary in enumerate(column_boundaries):
            if x_position < boundary + 50:  # Some tolerance
                return i
        return len(column_boundaries)  # Last column
    
    def _analyze_bank_statement_structure(self, classified_rows: List[Dict], column_boundaries: List[float]) -> Dict:
        """
        Analyze bank statement specific structure to identify credit/debit columns.
        
        Args:
            classified_rows: Rows with elements classified by column
            column_boundaries: Column boundary positions
            
        Returns:
            Bank-specific analysis
        """
        bank_analysis = {
            "likely_date_column": None,
            "likely_description_column": None, 
            "likely_debit_column": None,
            "likely_credit_column": None,
            "transactions": []
        }
        
        if not classified_rows:
            return bank_analysis
        
        # Analyze column content to identify purpose
        column_content_analysis = {}
        
        for row in classified_rows:
            for col_idx, elements in row["elements_by_column"].items():
                if col_idx not in column_content_analysis:
                    column_content_analysis[col_idx] = {
                        "texts": [],
                        "has_dates": 0,
                        "has_amounts": 0,
                        "x_position": column_boundaries[col_idx] if col_idx < len(column_boundaries) else 0
                    }
                
                for element in elements:
                    text = element["text"]
                    column_content_analysis[col_idx]["texts"].append(text)
                    
                    # Check for date patterns (DD/MM format)
                    if "/" in text and len(text) <= 10:
                        column_content_analysis[col_idx]["has_dates"] += 1
                    
                    # Check for amount patterns (numbers with , or .)
                    if any(char in text for char in ",." ) and any(char.isdigit() for char in text):
                        column_content_analysis[col_idx]["has_amounts"] += 1
        
        # Identify column purposes based on content and position
        sorted_columns = sorted(column_content_analysis.items(), key=lambda x: x[1]["x_position"])
        
        for col_idx, analysis in sorted_columns:
            if analysis["has_dates"] > 0:
                bank_analysis["likely_date_column"] = col_idx
            elif analysis["has_amounts"] > 0:
                # Rightmost amount columns are typically Credit, second-to-right is Debit
                if bank_analysis["likely_credit_column"] is None:
                    bank_analysis["likely_credit_column"] = col_idx
                elif bank_analysis["likely_debit_column"] is None:
                    bank_analysis["likely_debit_column"] = bank_analysis["likely_credit_column"]
                    bank_analysis["likely_credit_column"] = col_idx
            else:
                # Text columns are typically descriptions
                if bank_analysis["likely_description_column"] is None:
                    bank_analysis["likely_description_column"] = col_idx
        
        print(f"DEBUG: Bank analysis - Date col: {bank_analysis['likely_date_column']}, "
              f"Desc col: {bank_analysis['likely_description_column']}, "
              f"Debit col: {bank_analysis['likely_debit_column']}, "
              f"Credit col: {bank_analysis['likely_credit_column']}")
        
        return bank_analysis