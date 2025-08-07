#!/usr/bin/env python3

"""
Example: Sign MP4 files with Bad BMFF error handling

This example demonstrates how to use the MP4 fix utilities to handle
the "Bad BMFF" error that can occur when signing MP4 files with c2pa-python.

The fix provides:
1. Enhanced error handling with detailed messages
2. MP4 structure validation before signing
3. Specific recommendations for resolving issues
4. Graceful fallback strategies

Usage:
    python3 examples/sign_mp4_with_fix.py
"""

import os
import sys
import tempfile

# Add the src directory to the path so we can import c2pa
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

import c2pa

def main():
    """Main function demonstrating MP4 signing with error handling."""
    
    print("🎬 MP4 Signing with Bad BMFF Fix Example")
    print("=" * 50)
    print(f"C2PA SDK Version: {c2pa.sdk_version()}")
    print()
    
    # Configuration
    fixtures_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "tests/fixtures/")
    mp4_file = os.path.join(fixtures_dir, "files-for-signing-tests/legacy.mp4")
    output_dir = os.path.join(os.path.dirname(__file__), "../output/")
    
    # Ensure output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    output_file = os.path.join(output_dir, "signed_mp4_with_fix.mp4")
    
    if not os.path.exists(mp4_file):
        print(f"❌ MP4 test file not found: {mp4_file}")
        return
    
    # Step 1: Diagnose the MP4 file first
    print("🔍 Step 1: Diagnosing MP4 file structure...")
    diagnosis = c2pa.diagnose_mp4_file(mp4_file)
    
    print(f"   File: {os.path.basename(mp4_file)}")
    print(f"   Size: {diagnosis['size']} bytes")
    print(f"   Has ftyp box: {diagnosis['has_ftyp']}")
    print(f"   Has moov box: {diagnosis['has_moov']}")  
    print(f"   Has mdat box: {diagnosis['has_mdat']}")
    print(f"   Structure valid: {diagnosis['structure_valid']}")
    
    if diagnosis['recommendations']:
        print("   ⚠️  Recommendations:")
        for rec in diagnosis['recommendations']:
            print(f"      • {rec}")
    print()
    
    # Step 2: Set up signing credentials
    print("🔐 Step 2: Setting up signing credentials...")
    certs_path = os.path.join(fixtures_dir, "es256_certs.pem")
    key_path = os.path.join(fixtures_dir, "es256_private.key")
    
    if not os.path.exists(certs_path) or not os.path.exists(key_path):
        print(f"❌ Certificates not found at {certs_path} or {key_path}")
        return
    
    # Load certificates and private key
    certs = open(certs_path, "rb").read()
    key = open(key_path, "rb").read()
    
    # Create signer info
    signer_info = c2pa.C2paSignerInfo(
        alg=b"es256",
        sign_cert=certs,
        private_key=key,
        ta_url=b"http://timestamp.digicert.com"
    )
    
    # Create signer
    signer = c2pa.Signer.from_info(signer_info)
    print("   ✅ Signer created successfully")
    print()
    
    # Step 3: Create manifest
    print("📋 Step 3: Creating C2PA manifest...")
    manifest_definition = {
        "version": "1.0",
        "claim_generator": "c2pa-python-mp4-fix-example",
        "title": "MP4 Signed with Bad BMFF Fix",
        "assertions": [
            {
                "label": "c2pa.actions",
                "data": {
                    "actions": [
                        {
                            "action": "c2pa.edited",
                            "when": "2024-08-07T12:00:00Z",
                            "reason": "Testing MP4 signing with Bad BMFF error handling"
                        }
                    ]
                }
            },
            {
                "label": "c2pa.created",
                "data": {
                    "dateTime": "2024-08-07T12:00:00Z",
                    "software": "c2pa-python with MP4 fix"
                }
            }
        ]
    }
    print("   ✅ Manifest created")
    print()
    
    # Step 4: Attempt signing with the fix
    print("✍️  Step 4: Signing MP4 with Bad BMFF error handling...")
    
    try:
        # Use the enhanced MP4 signing function
        success = c2pa.sign_mp4_with_fix(
            input_file=mp4_file,
            output_file=output_file,
            signer=signer,
            manifest=manifest_definition,
            validate_structure=True  # Enable structure validation
        )
        
        if success:
            print("   ✅ MP4 signing completed successfully!")
            
            # Verify the signed file
            print("\n📖 Step 5: Verifying signed MP4...")
            if os.path.exists(output_file):
                file_size = os.path.getsize(output_file)
                print(f"   Signed file size: {file_size} bytes")
                
                # Read and parse the manifest
                with open(output_file, "rb") as signed_file:
                    reader = c2pa.Reader("video/mp4", signed_file)
                    json_data = reader.json()
                    
                    import json
                    manifest_store = json.loads(json_data)
                    has_manifests = bool(manifest_store.get("manifests"))
                    
                    if has_manifests:
                        print("   ✅ Signed MP4 contains valid C2PA manifests")
                        print(f"   📄 Manifest data size: {len(json_data)} characters")
                        
                        # Show some manifest details
                        active_manifest = manifest_store.get("active_manifest")
                        if active_manifest:
                            manifest = manifest_store["manifests"][active_manifest]
                            title = manifest.get("title", "Unknown")
                            print(f"   📝 Manifest title: {title}")
                    else:
                        print("   ⚠️  No manifests found in signed file")
            
        else:
            print("   ❌ MP4 signing failed for unknown reasons")
            
    except c2pa.BadBMFFError as e:
        print(f"   🚨 Bad BMFF Error occurred: {e.message}")
        print("\n💡 Suggested Solutions:")
        print(e.suggested_fix)
        print("\n🔧 Additional Steps You Can Try:")
        print("   1. Re-encode the MP4 file with ffmpeg:")
        print(f"      ffmpeg -i {os.path.basename(mp4_file)} -c copy fixed_{os.path.basename(mp4_file)}")
        print("\n   2. Use c2patool as an alternative:")
        print(f"      c2patool {os.path.basename(mp4_file)} --output signed_{os.path.basename(mp4_file)} --manifest manifest.json --private-key key.pem --cert cert.pem")
        print("\n   3. Try with a different MP4 file")
        print("\n   4. Check for updates to the c2pa library")
        
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
        
    print("\n" + "=" * 50)
    print("🎯 Example complete!")
    
    # Show final status
    if os.path.exists(output_file):
        print(f"✅ Signed MP4 available at: {output_file}")
    else:
        print("❌ No signed MP4 file was created due to errors above")
        print("💡 Try the suggested solutions to resolve the Bad BMFF issue")

def show_usage_tips():
    """Show additional usage tips for MP4 signing."""
    
    print("\n📚 Additional Usage Tips")
    print("=" * 30)
    print("""
🎬 For MP4 files that work better with C2PA:

1. Simple Structure:
   - Avoid complex box hierarchies
   - Use standard codecs (H.264, AAC)
   - Keep metadata simple

2. Re-encoding Command:
   ffmpeg -i input.mp4 -c:v libx264 -c:a aac -preset fast output.mp4

3. Alternative Formats:
   - JPEG images usually work well
   - PNG files are well supported  
   - Consider using supported formats when possible

4. Debugging:
   - Always use diagnose_mp4_file() first
   - Check structure validation results
   - Look at recommendations before signing

5. Error Handling:
   - Always catch BadBMFFError
   - Implement fallback strategies
   - Provide user guidance for fixes
""")

if __name__ == "__main__":
    main()
    show_usage_tips()