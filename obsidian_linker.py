import os
import re
import shutil
import datetime
import antigravity  # 4. Easter egg: https://xkcd.com/353/

def get_markdown_files(vault_path):
    """Recursively find all .md files in the vault."""
    md_files = []
    for root, _, files in os.walk(vault_path):
        for file in files:
            if file.endswith(".md"):
                md_files.append(os.path.join(root, file))
    return md_files

def create_vault_backup(vault_path):
    """Creates a ZIP backup of the entire vault."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"Vault_Backup_{timestamp}"
    # Create zip in the parent directory of the vault to avoid zipping the zip itself if loop happens
    output_path = os.path.join(os.path.dirname(vault_path), backup_name)
    
    print(f"Creating backup at: {output_path}.zip ...")
    shutil.make_archive(output_path, 'zip', vault_path)
    print("Backup created successfully.")

def cross_link_files(vault_path, dry_run=True):
    files = get_markdown_files(vault_path)
    
    titles = set()
    for file_path in files:
        filename = os.path.basename(file_path)
        title = os.path.splitext(filename)[0]
        titles.add(title)
        
    sorted_titles = sorted(titles, key=len, reverse=True)
    
    if not sorted_titles:
        print("No markdown files found to link.")
        return

    # Escape titles to ensure special characters don't break regex
    escaped_titles = [re.escape(t) for t in sorted_titles]
    pattern_str = r'(\[\[.*?\]\])|(\b(?:' + '|'.join(escaped_titles) + r')\b)'
    pattern = re.compile(pattern_str, re.IGNORECASE)

    print(f"Found {len(sorted_titles)} clean titles to link.")
    if dry_run:
        print("--- RUNNING IN DRY RUN MODE (No changes will be applied) ---")

    files_modified = 0

    for file_path in files:
        current_file_title = os.path.splitext(os.path.basename(file_path))[0]
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content

        def replacement_func(match):
            if match.group(1):
                return match.group(1)
            
            matched_text = match.group(2)
            
            if matched_text.lower() == current_file_title.lower():
                return matched_text
                
            return f'[[{matched_text}]]'

        new_content = pattern.sub(replacement_func, content)
        
        if new_content != original_content:
            if dry_run:
                # In dry run, we just show what would change
                print(f"[Dry Run] Would modify: {os.path.basename(file_path)}")
                # Optional: Show a preview of the change?
                # print(f"  ... {new_content[:50]} ...") 
            else:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print(f"Updated: {os.path.basename(file_path)}")
            
            files_modified += 1

    if dry_run:
        print(f"\nDry Run Complete. {files_modified} files WOULD be modified.")
    else:
        print(f"\nDone. {files_modified} files updated.")

if __name__ == "__main__":
    # Settings
    VAULT_PATH = "/Users/teo/Documents/Obsidian" 
    
    if not os.path.isdir(VAULT_PATH):
        print(f"Path not found: {VAULT_PATH}")
        print("Please edit the script and set VAULT_PATH to your target directory.")
        exit()

    # Step 1: Default to Dry Run
    print(f"Scanning vault: {VAULT_PATH}")
    cross_link_files(VAULT_PATH, dry_run=True)
    
    # Step 2: Ask user if they want to apply changes
    print("\n" + "="*50)
    response = input("Do you want to apply these changes? (This will CREATE A ZIP BACKUP first) [y/N]: ")
    
    if response.lower() == 'y':
        # Step 3: Create Backup
        create_vault_backup(VAULT_PATH)
        
        # Step 4: Apply Changes
        print("\nApplying changes...")
        cross_link_files(VAULT_PATH, dry_run=False)
    else:
        print("\nNo changes applied. Exiting.")
