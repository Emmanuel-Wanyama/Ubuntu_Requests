#import requests
import os
from urllib.parse import urlparse
import hashlib

def get_file_hash(filepath, blocksize=65536):
    """Generates a SHA256 hash for a given file."""
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        buf = f.read(blocksize)
        while len(buf) > 0:
            hasher.update(buf)
            buf = f.read(blocksize)
    return hasher.hexdigest()

def is_duplicate(filepath, existing_hashes):
    """Checks if a file is a duplicate based on its hash."""
    file_hash = get_file_hash(filepath)
    return file_hash in existing_hashes, file_hash

def get_existing_hashes(directory):
    """Collects hashes of all existing files in a directory."""
    hashes = set()
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if os.path.isfile(filepath):
            hashes.add(get_file_hash(filepath))
    return hashes

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URLs from user, allowing for multiple inputs
    urls = []
    while True:
        url_input = input("Enter an image URL (or press Enter to finish): ")
        if not url_input:
            break
        urls.append(url_input)
    
    if not urls:
        print("No URLs provided. Exiting.")
        return

    # Create directory if it doesn't exist
    output_dir = "Fetched_Images"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get hashes of already downloaded files to prevent duplicates
    existing_hashes = get_existing_hashes(output_dir)
    
    for url in urls:
        print(f"\nAttempting to fetch: {url}")
        try:
            # Precautions and HTTP header checks before downloading
            # Send a HEAD request to check headers without downloading content
            head_response = requests.head(url, timeout=10)
            head_response.raise_for_status()

            content_type = head_response.headers.get('Content-Type')
            content_length = int(head_response.headers.get('Content-Length', 0))

            # Security check for Content-Type
            if not content_type or not content_type.startswith('image/'):
                print("✗ Security Warning: URL does not point to an image. Skipping.")
                continue

            # Check for file size limits
            max_size_mb = 5
            if content_length > max_size_mb * 1024 * 1024:
                print(f"✗ File too large ({content_length / (1024 * 1024):.2f} MB). Max allowed is {max_size_mb} MB. Skipping.")
                continue

            # Now, perform the actual GET request to download the content
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Save the image
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            if not filename:
                filename = "downloaded_image.jpg"
            
            filepath = os.path.join(output_dir, filename)

            # Check for duplicates before saving
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            is_dup, file_hash = is_duplicate(filepath, existing_hashes)
            
            if is_dup:
                print(f"✗ Duplicate image found. Deleting {filename}.")
                os.remove(filepath)
            else:
                existing_hashes.add(file_hash)
                print(f"✓ Successfully fetched: {filename}")
                print(f"✓ Image saved to {filepath}")
                
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error for {url}: {e}")
        except Exception as e:
            print(f"✗ An error occurred for {url}: {e}")

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()