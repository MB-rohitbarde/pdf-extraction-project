"""
PDF Text Extraction Abstraction Layer

Provides a clean interface for multiple PDF extraction engines.
Supports MuPDF (PyMuPDF) and Docling for A/B comparison.
"""

from abc import ABC, abstractmethod
from typing import Optional
import os


class PDFExtractorBase(ABC):
    """
    Base abstract class for PDF text extractors.
    All extractors must implement this interface for consistent output.
    """
    
    @abstractmethod
    def extract(self, pdf_path: str) -> str:
        """
        Extract text from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file.
            
        Returns:
            Extracted text as a single string.
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist.
            RuntimeError: If extraction fails.
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the extractor's dependencies are available.
        
        Returns:
            True if extractor can be used, False otherwise.
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """
        Get the name/identifier of this extractor.
        
        Returns:
            Extractor name (e.g., "mupdf", "docling").
        """
        pass


class MuPDFExtractor(PDFExtractorBase):
    """
    PDF text extractor using PyMuPDF (MuPDF).
    This is the existing implementation, now refactored into a class.
    """
    
    def __init__(self):
        self._available = self._check_availability()
    
    def _check_availability(self) -> bool:
        """Check if PyMuPDF is available."""
        try:
            import fitz
            return True
        except ImportError:
            return False
    
    def is_available(self) -> bool:
        return self._available
    
    def get_name(self) -> str:
        return "mupdf"
    
    def extract(self, pdf_path: str) -> str:
        """
        Extract text from PDF using PyMuPDF.
        
        Args:
            pdf_path: Path to the PDF file.
            
        Returns:
            Extracted text from all pages, joined with double newlines.
        """
        if not self.is_available():
            raise ImportError(
                "PyMuPDF is required for MuPDF extraction. "
                "Install it with: pip install PyMuPDF"
            )
        
        import fitz
        
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        text_parts = []
        try:
            print(f"[MuPDF] Opening PDF: {pdf_path}", flush=True)
            pdf_document = fitz.open(pdf_path)
            total_pages = len(pdf_document)
            print(f"[MuPDF] PDF has {total_pages} pages. Extracting text...", flush=True)
            
            for i in range(total_pages):
                page_num = i + 1
                if page_num % 5 == 0 or page_num == total_pages:
                    print(f"  Processing page {page_num}/{total_pages}...", flush=True)
                
                page = pdf_document[i]
                page_text = page.get_text()
                if page_text:
                    text_parts.append(page_text)
            
            pdf_document.close()
            total_chars = sum(len(t) for t in text_parts)
            print(f"[MuPDF] Text extraction complete. Total characters: {total_chars:,}", flush=True)
            return "\n\n".join(text_parts)
        except Exception as e:
            raise RuntimeError(f"MuPDF extraction failed: {e}")


class DoclingExtractor(PDFExtractorBase):
    """
    PDF text extractor using Docling.
    Docling provides advanced document parsing with better structure understanding.
    """
    
    def __init__(self):
        self._available = self._check_availability()
    
    def _check_availability(self) -> bool:
        """Check if Docling is available."""
        try:
            # Try multiple import paths for Docling
            try:
                from docling.document_converter import DocumentConverter
                return True
            except ImportError:
                try:
                    import docling
                    return True
                except ImportError:
                    return False
        except Exception:
            return False
    
    def is_available(self) -> bool:
        return self._available
    
    def get_name(self) -> str:
        return "docling"
    
    def extract(self, pdf_path: str) -> str:
        """
        Extract text from PDF using Docling.
        
        Args:
            pdf_path: Path to the PDF file.
            
        Returns:
            Extracted text from the document.
        """
        if not self.is_available():
            raise ImportError(
                "Docling is required for Docling extraction. "
                "Install it with: pip install docling"
            )
        
        from docling.document_converter import DocumentConverter
        from docling.datamodel.base_models import InputFormat
        
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        try:
            print(f"[Docling] Opening PDF: {pdf_path}", flush=True)
            
            # Initialize Docling converter with timeout settings
            print(f"[Docling] Initializing converter (this may take time on first run for model downloads)...", flush=True)
            converter = DocumentConverter()
            
            # Convert PDF to document
            print(f"[Docling] Converting PDF to document structure...", flush=True)
            print(f"[Docling] NOTE: First run downloads models (~500MB). This may take 5-10 minutes. Please wait...", flush=True)
            print(f"[Docling] Progress: Downloading and initializing models...", flush=True)
            
            result = converter.convert(pdf_path)
            print(f"[Docling] Conversion complete! Extracting text...", flush=True)
            
            # Extract text from the document
            # Docling returns a DocumentConversionResult object
            text_content = []
            
            # Method 1: Try document.export_to_markdown() - most reliable
            try:
                if hasattr(result, 'document') and result.document:
                    doc = result.document
                    # Try markdown export first (best format)
                    if hasattr(doc, 'export_to_markdown'):
                        markdown_text = doc.export_to_markdown()
                        if markdown_text:
                            text_content.append(markdown_text)
                            print(f"[Docling] Extracted text from markdown export", flush=True)
                    # Fallback to direct text
                    elif hasattr(doc, 'text') and doc.text:
                        text_content.append(str(doc.text))
                        print(f"[Docling] Extracted text from document.text", flush=True)
                    # Try pages
                    elif hasattr(doc, 'pages') and doc.pages:
                        for i, page in enumerate(doc.pages):
                            if hasattr(page, 'export_to_markdown'):
                                page_md = page.export_to_markdown()
                                if page_md:
                                    text_content.append(page_md)
                            elif hasattr(page, 'text') and page.text:
                                text_content.append(str(page.text))
                        print(f"[Docling] Extracted text from {len(doc.pages)} pages", flush=True)
            except Exception as e:
                print(f"[Docling] Warning: Error in document extraction: {e}", flush=True)
            
            # Method 2: Try direct result attributes
            if not text_content:
                try:
                    if hasattr(result, 'document_text') and result.document_text:
                        text_content.append(str(result.document_text))
                    elif hasattr(result, 'text') and result.text:
                        text_content.append(str(result.text))
                except Exception as e:
                    print(f"[Docling] Warning: Error in fallback extraction: {e}", flush=True)
            
            # Join all text parts
            extracted_text = "\n\n".join(filter(None, text_content))
            
            total_chars = len(extracted_text)
            print(f"[Docling] Text extraction complete. Total characters: {total_chars:,}", flush=True)
            
            if not extracted_text:
                raise RuntimeError("Docling extracted no text from the PDF. The document might be image-based or corrupted.")
            
            return extracted_text
            
        except Exception as e:
            raise RuntimeError(f"Docling extraction failed: {e}")


class PDFExtractorFactory:
    """
    Factory class to create PDF extractors based on configuration.
    Implements the Strategy pattern for easy switching between extractors.
    """
    
    # Registry of available extractors
    _extractors = {
        "mupdf": MuPDFExtractor,
        "docling": DoclingExtractor,
    }
    
    @classmethod
    def create(cls, extractor_name: Optional[str] = None) -> PDFExtractorBase:
        """
        Create a PDF extractor instance.
        
        Args:
            extractor_name: Name of extractor ("mupdf", "docling", or None for auto-detect).
                          If None, uses PDF_EXTRACTOR env var or defaults to "mupdf".
        
        Returns:
            An instance of PDFExtractorBase.
            
        Raises:
            ValueError: If extractor name is invalid or extractor is not available.
        """
        # Get extractor name from parameter, env var, or default
        if extractor_name is None:
            extractor_name = os.getenv("PDF_EXTRACTOR", "mupdf").lower()
        
        extractor_name = extractor_name.lower().strip()
        
        # Validate extractor name
        if extractor_name not in cls._extractors:
            available = ", ".join(cls._extractors.keys())
            raise ValueError(
                f"Unknown extractor: '{extractor_name}'. "
                f"Available extractors: {available}"
            )
        
        # Create extractor instance
        extractor_class = cls._extractors[extractor_name]
        extractor = extractor_class()
        
        # Check availability
        if not extractor.is_available():
            raise ImportError(
                f"{extractor.get_name().upper()} extractor is not available. "
                f"Required dependencies are not installed. "
                f"Install with: pip install {cls._get_package_name(extractor_name)}"
            )
        
        print(f"[Factory] Created {extractor.get_name().upper()} extractor", flush=True)
        return extractor
    
    @classmethod
    def _get_package_name(cls, extractor_name: str) -> str:
        """Get pip package name for an extractor."""
        package_map = {
            "mupdf": "PyMuPDF",
            "docling": "docling",
        }
        return package_map.get(extractor_name, extractor_name)
    
    @classmethod
    def list_available(cls) -> list[str]:
        """
        List all available extractors that have their dependencies installed.
        
        Returns:
            List of extractor names that are ready to use.
        """
        available = []
        for name, extractor_class in cls._extractors.items():
            try:
                extractor = extractor_class()
                if extractor.is_available():
                    available.append(name)
            except:
                pass
        return available
    
    @classmethod
    def register_extractor(cls, name: str, extractor_class: type):
        """
        Register a custom extractor (for extensibility).
        
        Args:
            name: Name identifier for the extractor.
            extractor_class: Class that implements PDFExtractorBase.
        """
        if not issubclass(extractor_class, PDFExtractorBase):
            raise TypeError(f"Extractor class must inherit from PDFExtractorBase")
        cls._extractors[name.lower()] = extractor_class
