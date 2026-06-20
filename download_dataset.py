import os
import sys

def main():
    print("--- Tomato Sorting System - Dataset Downloader ---")
    
    # Check/install gdown
    try:
        import gdown
    except ImportError:
        print("Package 'gdown' is required to download from Google Drive.")
        print("Installing gdown...")
        import subprocess
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "gdown"])
            import gdown
            print("gdown installed successfully.")
        except Exception as e:
            print(f"Failed to install gdown programmatically: {e}")
            print("Please run: pip install gdown")
            return

    # Google Drive folder link
    folder_url = "https://drive.google.com/drive/folders/1Tz1JEbsakMc4KU31ZWEVFDD2CWnWY7IL"
    output_dir = "C:/Users/WINDOWS/OneDrive/Desktop/sortex/dataset"

    # Create destination directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print(f"\nAttempting to download Google Drive Folder: {folder_url}")
    print(f"Target Directory: {output_dir}")
    print("Please wait, this may take a few minutes depending on the dataset size...\n")

    try:
        # download_folder downloads the folder from Google Drive
        # remaining parameters help handle folders correctly
        gdown.download_folder(url=folder_url, output=output_dir, quiet=False, use_cookies=False)
        print(f"\n[SUCCESS] Dataset downloaded and saved to: {output_dir}")
        print("You can now browse these images in your Streamlit dashboard or use them for YOLOv11 training.")
    except Exception as e:
        print(f"\n[ERROR] An error occurred during download: {e}")
        print("\nPossible solutions:")
        print("1. Ensure your internet connection is active.")
        print("2. The folder might be very large or Google Drive may be rate-limiting requests. In this case, please:")
        print("   - Open the link in your web browser: https://drive.google.com/drive/folders/1Tz1JEbsakMc4KU31ZWEVFDD2CWnWY7IL")
        print("   - Download the folder manually as a ZIP file.")
        print(f"   - Extract the contents directly into: {output_dir}")

if __name__ == "__main__":
    main()
