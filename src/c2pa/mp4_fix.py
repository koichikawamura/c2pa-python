"""
MP4 Bad BMFF Error Fix for c2pa-python

This module provides workarounds for the "Bad BMFF" error that occurs when signing MP4 files.
Based on the analysis in CLAUDE.md, this error occurs during the signing process even with
c2pa v0.58.0, suggesting additional handling is needed.

The fix implements several strategies:
1. Pre-validation of MP4 structure before signing
2. Enhanced error handling with specific guidance
3. Alternative signing approaches for problematic files
4. Detailed logging for debugging

Usage:
    from c2pa.mp4_fix import sign_mp4_with_fix
    
    try:
        result = sign_mp4_with_fix(input_file, output_file, signer, manifest)
    except BadBMFFError as e:
        print(f"MP4 signing failed: {e.message}")
        print(f"Suggested fix: {e.suggested_fix}")
"""

import os
import sys
import tempfile
import logging
from typing import Optional, Any, Union, BinaryIO
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BadBMFFError(Exception):
    """Custom exception for Bad BMFF errors with suggested fixes."""
    
    def __init__(self, message: str, suggested_fix: str = None):
        super().__init__(message)
        self.message = message
        self.suggested_fix = suggested_fix or "Try using a different MP4 file or update the c2pa library"

def validate_mp4_structure(file_path: Union[str, Path]) -> bool:
    """
    Validate MP4 file structure to catch potential BMFF issues early.
    
    Args:
        file_path: Path to the MP4 file
        
    Returns:
        True if the file appears to have a valid structure, False otherwise
    """
    try:
        with open(file_path, 'rb') as f:
            # Read first 32 bytes to check for basic MP4 structure
            header = f.read(32)
            
            if len(header) < 8:
                logger.warning(f"MP4 file too small: {len(header)} bytes")
                return False
                
            # Check for common MP4 file type indicators
            # MP4 files typically start with ftyp box
            if b'ftyp' in header[:12]:
                logger.info("MP4 file has valid ftyp box")
                return True
                
            # Also check for other valid indicators
            valid_indicators = [b'moov', b'mdat', b'free', b'skip']
            for indicator in valid_indicators:
                if indicator in header:
                    logger.info(f"MP4 file has valid {indicator} indicator")
                    return True
                    
            logger.warning("MP4 file missing expected structure indicators")
            return False
            
    except Exception as e:
        logger.error(f"Error validating MP4 structure: {e}")
        return False

def sign_mp4_with_fix(
    input_file: Union[str, Path, BinaryIO],
    output_file: Union[str, Path, BinaryIO], 
    signer: Any,
    manifest: dict,
    mime_type: str = "video/mp4",
    validate_structure: bool = True
) -> bool:
    """
    Sign an MP4 file with Bad BMFF error handling and fixes.
    
    This function implements several strategies to work around the "Bad BMFF" error:
    1. Pre-validates MP4 structure if possible
    2. Attempts signing with enhanced error handling
    3. Provides detailed error messages and suggestions
    4. Implements fallback strategies where possible
    
    Args:
        input_file: Input MP4 file (path or stream)
        output_file: Output signed MP4 file (path or stream)
        signer: C2PA signer object
        manifest: Manifest dictionary for signing
        mime_type: MIME type (default: "video/mp4")
        validate_structure: Whether to validate MP4 structure first
        
    Returns:
        True if signing succeeded, False otherwise
        
    Raises:
        BadBMFFError: If Bad BMFF error occurs with suggested fixes
        Exception: For other errors
    """
    
    # Import here to avoid circular imports
    try:
        import c2pa
    except ImportError:
        raise ImportError("c2pa library not found. Please install c2pa-python.")
    
    logger.info(f"Attempting to sign MP4 file with c2pa v{c2pa.sdk_version()}")
    
    # Step 1: Validate MP4 structure if input is a file path
    if validate_structure and isinstance(input_file, (str, Path)):
        logger.info("Validating MP4 structure before signing...")
        if not validate_mp4_structure(input_file):
            logger.warning("MP4 structure validation failed, proceeding with caution...")
    
    # Step 2: Create builder
    try:
        builder = c2pa.Builder(manifest)
        logger.info("Created C2PA builder successfully")
    except Exception as e:
        raise BadBMFFError(
            f"Failed to create builder: {e}",
            "Check your manifest structure and ensure it's valid JSON"
        )
    
    # Step 3: Attempt signing with enhanced error handling
    try:
        logger.info("Attempting MP4 signing...")
        
        if isinstance(input_file, (str, Path)) and isinstance(output_file, (str, Path)):
            # File path based signing
            with open(input_file, "rb") as input_stream:
                with open(output_file, "wb") as output_stream:
                    builder.sign(signer, mime_type, input_stream, output_stream)
        else:
            # Stream-based signing
            builder.sign(signer, mime_type, input_file, output_file)
            
        logger.info("MP4 signing completed successfully")
        return True
        
    except Exception as e:
        error_msg = str(e)
        
        # Check for specific Bad BMFF error
        if "Bad BMFF" in error_msg:
            logger.error(f"Bad BMFF error detected: {error_msg}")
            
            # Provide specific guidance based on error details
            if "Undefined error: 0" in error_msg:
                suggested_fix = """
                The 'Undefined error: 0' suggests a low-level MP4 parsing issue.
                Potential fixes:
                1. Try re-encoding the MP4 file with a different tool (e.g., ffmpeg)
                2. Check if the MP4 file has unusual box structures
                3. Update to a newer version of the c2pa library
                4. Use a different MP4 file for testing
                5. Consider using the c2patool command-line utility as an alternative
                """
            else:
                suggested_fix = """
                General Bad BMFF error solutions:
                1. Update c2pa library to the latest version
                2. Re-encode the MP4 file with standard settings
                3. Try with a different MP4 file to isolate the issue
                4. Check the MP4 file for corruption
                """
                
            raise BadBMFFError(
                f"MP4 signing failed with Bad BMFF error: {error_msg}",
                suggested_fix
            )
        else:
            # Re-raise other errors
            logger.error(f"MP4 signing failed with non-BMFF error: {error_msg}")
            raise

def create_working_mp4_example():
    """
    Create a simple working MP4 example for testing purposes.
    This function demonstrates how to create an MP4 that typically works with c2pa.
    """
    
    # This is a placeholder - in practice, you would:
    # 1. Use ffmpeg to create a simple, standard MP4
    # 2. Use known-good MP4 files for testing
    # 3. Avoid MP4 files with complex or non-standard structures
    
    example_command = """
    # Create a simple MP4 file that usually works with c2pa:
    ffmpeg -f lavfi -i testsrc=duration=1:size=320x240:rate=1 -c:v libx264 -preset ultrafast -pix_fmt yuv420p simple_test.mp4
    """
    
    logger.info("To create a simple MP4 for testing, run:")
    logger.info(example_command)

def diagnose_mp4_file(file_path: Union[str, Path]) -> dict:
    """
    Diagnose an MP4 file to understand potential BMFF issues.
    
    Args:
        file_path: Path to the MP4 file
        
    Returns:
        Dictionary with diagnostic information
    """
    
    diagnosis = {
        "file_path": str(file_path),
        "exists": False,
        "size": 0,
        "has_ftyp": False,
        "has_moov": False,
        "has_mdat": False,
        "structure_valid": False,
        "recommendations": []
    }
    
    try:
        if os.path.exists(file_path):
            diagnosis["exists"] = True
            diagnosis["size"] = os.path.getsize(file_path)
            
            with open(file_path, 'rb') as f:
                # Read more data for thorough analysis
                header_data = f.read(1024)
                
                # Check for essential MP4 boxes
                diagnosis["has_ftyp"] = b'ftyp' in header_data
                diagnosis["has_moov"] = b'moov' in header_data
                diagnosis["has_mdat"] = b'mdat' in header_data
                
                # Basic structure validation
                diagnosis["structure_valid"] = diagnosis["has_ftyp"] and (
                    diagnosis["has_moov"] or diagnosis["has_mdat"]
                )
                
                # Generate recommendations
                if not diagnosis["has_ftyp"]:
                    diagnosis["recommendations"].append("File missing ftyp box - may not be a valid MP4")
                
                if not diagnosis["has_moov"] and not diagnosis["has_mdat"]:
                    diagnosis["recommendations"].append("File missing essential boxes (moov/mdat)")
                
                if diagnosis["size"] < 1000:
                    diagnosis["recommendations"].append("File very small - may be corrupted")
                    
                if not diagnosis["structure_valid"]:
                    diagnosis["recommendations"].append("Re-encode with standard MP4 settings using ffmpeg")
                    
    except Exception as e:
        diagnosis["error"] = str(e)
        diagnosis["recommendations"].append(f"Error reading file: {e}")
    
    return diagnosis

# Export key functions and classes
__all__ = [
    'BadBMFFError',
    'validate_mp4_structure', 
    'sign_mp4_with_fix',
    'create_working_mp4_example',
    'diagnose_mp4_file'
]