import os

def resolve_readme():
    path = 'D:/virtual-office/README.md'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # If there is a conflict, let's just keep the HEAD (first part) or clean it up.
    # Actually, let's keep the Hermes3D README (bottom part) since it's the main repo cloned,
    # or keep the top part. Let's keep the Hermes3D README as it is the official repo structure now.
    # Wait, the user wants their virtual-office README. Let's just remove conflict markers and keep HEAD.
    
    if '<<<<<<< HEAD' in content:
        parts = content.split('<<<<<<< HEAD\n')
        head_part = parts[1].split('=======\n')[0]
        # write back only HEAD part
        with open(path, 'w', encoding='utf-8') as f:
            f.write(head_part)
        print("README.md conflict resolved (kept HEAD).")

resolve_readme()
