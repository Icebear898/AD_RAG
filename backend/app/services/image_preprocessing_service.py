"""
Image preprocessing service for enhanced text extraction from complex documents
"""
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from typing import List, Tuple, Optional
import io
import base64

class ImagePreprocessor:
    """Advanced image preprocessing for complex document analysis"""
    
    def __init__(self):
        self.enhancement_factors = {
            'contrast': 1.5,
            'brightness': 1.1,
            'sharpness': 1.3
        }
    
    def preprocess_image(self, image: Image.Image, filename: str = "") -> List[Image.Image]:
        """
        Apply comprehensive preprocessing to extract text from complex documents
        Returns multiple processed versions for better analysis
        """
        try:
            processed_images = []
            
            # Convert to OpenCV format
            cv_image = self._pil_to_cv2(image)
            
            # 1. Original enhanced image
            enhanced_original = self._enhance_original(image)
            processed_images.append(enhanced_original)
            
            # 2. High contrast version for text extraction
            high_contrast = self._create_high_contrast_version(cv_image)
            processed_images.append(high_contrast)
            
            # 3. Grayscale optimized version
            grayscale_optimized = self._create_grayscale_optimized(cv_image)
            processed_images.append(grayscale_optimized)
            
            # 4. Edge-enhanced version for better text recognition
            edge_enhanced = self._create_edge_enhanced_version(cv_image)
            processed_images.append(edge_enhanced)
            
            # 5. Noise-reduced version
            noise_reduced = self._create_noise_reduced_version(cv_image)
            processed_images.append(noise_reduced)
            
            # 6. Adaptive threshold version for better text separation
            adaptive_threshold = self._create_adaptive_threshold_version(cv_image)
            processed_images.append(adaptive_threshold)
            
            print(f"Image preprocessing completed for {filename}: {len(processed_images)} versions created")
            return processed_images
            
        except Exception as e:
            print(f"Error in image preprocessing: {e}")
            # Return original image if preprocessing fails
            return [image]
    
    def _pil_to_cv2(self, pil_image: Image.Image) -> np.ndarray:
        """Convert PIL image to OpenCV format"""
        # Convert PIL to RGB if necessary
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        
        # Convert to numpy array and then to OpenCV format
        img_array = np.array(pil_image)
        cv_image = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        return cv_image
    
    def _cv2_to_pil(self, cv_image: np.ndarray) -> Image.Image:
        """Convert OpenCV image to PIL format"""
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb_image)
    
    def _enhance_original(self, image: Image.Image) -> Image.Image:
        """Apply basic enhancements to original image"""
        try:
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(image)
            enhanced = enhancer.enhance(self.enhancement_factors['contrast'])
            
            # Enhance brightness slightly
            enhancer = ImageEnhance.Brightness(enhanced)
            enhanced = enhancer.enhance(self.enhancement_factors['brightness'])
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(enhanced)
            enhanced = enhancer.enhance(self.enhancement_factors['sharpness'])
            
            return enhanced
        except Exception as e:
            print(f"Error enhancing original image: {e}")
            return image
    
    def _create_high_contrast_version(self, cv_image: np.ndarray) -> Image.Image:
        """Create high contrast version for better text visibility"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # Convert back to RGB for consistency
            enhanced_rgb = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2RGB)
            return self._cv2_to_pil(enhanced_rgb)
        except Exception as e:
            print(f"Error creating high contrast version: {e}")
            return self._cv2_to_pil(cv_image)
    
    def _create_grayscale_optimized(self, cv_image: np.ndarray) -> Image.Image:
        """Create optimized grayscale version"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (3, 3), 0)
            
            # Apply adaptive threshold
            thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                         cv2.THRESH_BINARY, 11, 2)
            
            # Convert back to RGB
            thresh_rgb = cv2.cvtColor(thresh, cv2.COLOR_GRAY2RGB)
            return self._cv2_to_pil(thresh_rgb)
        except Exception as e:
            print(f"Error creating grayscale optimized version: {e}")
            return self._cv2_to_pil(cv_image)
    
    def _create_edge_enhanced_version(self, cv_image: np.ndarray) -> Image.Image:
        """Create edge-enhanced version for better text recognition"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Apply edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            # Dilate edges to make them more visible
            kernel = np.ones((2,2), np.uint8)
            dilated = cv2.dilate(edges, kernel, iterations=1)
            
            # Convert back to RGB
            edges_rgb = cv2.cvtColor(dilated, cv2.COLOR_GRAY2RGB)
            return self._cv2_to_pil(edges_rgb)
        except Exception as e:
            print(f"Error creating edge enhanced version: {e}")
            return self._cv2_to_pil(cv_image)
    
    def _create_noise_reduced_version(self, cv_image: np.ndarray) -> Image.Image:
        """Create noise-reduced version"""
        try:
            # Apply bilateral filter to reduce noise while preserving edges
            denoised = cv2.bilateralFilter(cv_image, 9, 75, 75)
            
            # Apply additional Gaussian blur for further noise reduction
            blurred = cv2.GaussianBlur(denoised, (3, 3), 0)
            
            return self._cv2_to_pil(blurred)
        except Exception as e:
            print(f"Error creating noise reduced version: {e}")
            return self._cv2_to_pil(cv_image)
    
    def _create_adaptive_threshold_version(self, cv_image: np.ndarray) -> Image.Image:
        """Create adaptive threshold version for better text separation"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Apply morphological operations to clean up the image
            kernel = np.ones((2,2), np.uint8)
            cleaned = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
            
            # Apply adaptive threshold
            thresh = cv2.adaptiveThreshold(cleaned, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                         cv2.THRESH_BINARY, 15, 10)
            
            # Convert back to RGB
            thresh_rgb = cv2.cvtColor(thresh, cv2.COLOR_GRAY2RGB)
            return self._cv2_to_pil(thresh_rgb)
        except Exception as e:
            print(f"Error creating adaptive threshold version: {e}")
            return self._cv2_to_pil(cv_image)
    
    def analyze_complex_document(self, processed_images: List[Image.Image], filename: str) -> str:
        """
        Analyze multiple processed versions of a complex document
        """
        try:
            from app.services.document_service import analyze_image_with_gemini
            
            # Analyze each processed version
            analysis_results = []
            for i, processed_image in enumerate(processed_images):
                try:
                    version_name = f"Version {i+1}"
                    print(f"Analyzing {version_name} of {filename}")
                    
                    result = analyze_image_with_gemini(processed_image, f"{filename}_{version_name}")
                    analysis_results.append(f"=== {version_name} Analysis ===\n{result}\n")
                    
                except Exception as e:
                    print(f"Error analyzing {version_name}: {e}")
                    continue
            
            # Combine all analysis results
            combined_analysis = "\n".join(analysis_results)
            
            # Create a comprehensive summary
            summary = f"""
COMPREHENSIVE DOCUMENT ANALYSIS FOR {filename}

This document has been analyzed using {len(processed_images)} different preprocessing techniques to extract all possible text content and structural information.

ANALYSIS RESULTS:
{combined_analysis}

SUMMARY:
This multi-layered analysis provides the most comprehensive extraction of text content, including:
- Original document text and structure
- High-contrast text extraction
- Grayscale optimized content
- Edge-enhanced text recognition
- Noise-reduced content analysis
- Adaptive threshold text separation

The combined analysis should capture all visible text content regardless of the document's complexity.
"""
            
            return summary
            
        except Exception as e:
            print(f"Error in complex document analysis: {e}")
            return f"Complex document analysis failed for {filename}: {str(e)}"

# Global preprocessor instance
image_preprocessor = ImagePreprocessor()
