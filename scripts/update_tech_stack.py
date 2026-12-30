import math
import os
import re
import urllib.request
import urllib.parse
import json
import subprocess
import shutil

username = "khairudinfahmi"
github_token = os.environ.get("GITHUB_TOKEN")

# Fall back to GitHub CLI token when running locally without GITHUB_TOKEN
if not github_token and shutil.which("gh"):
    try:
        res = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True)
        token = res.stdout.strip()
        if token:
            github_token = token
            print("Loaded GITHUB_TOKEN automatically from GitHub CLI.")
    except Exception:
        pass

LANGUAGE_MAP = {
    "python": "python",
    "powershell": "powershell",
    "shell": "bash",
    "bash": "bash",
    "php": "php",
    "javascript": "js",
    "typescript": "ts",
    "astro": "astro",
    "html": "html",
    "css": "css",
    "dockerfile": "docker",
    "mysql": "mysql",
    "nginx": "nginx",
    "go": "go",
    "rust": "rust",
    "c": "c",
    "c++": "cpp",
    "c#": "cs",
    "java": "java",
    "kotlin": "kotlin",
    "dart": "dart",
    "vue": "vue",
    "react": "react",
    "svelte": "svelte",
    "tailwind": "tailwind",
    "tailwindcss": "tailwind",
}

SYSADMIN_TOOLS = [
    "linux",
    "windows",
    "docker",
    "nginx",
    "git",
    "github",
    "vscode",
]

CORE_STACK = [
    "cloudflare",
    "express",
    "flask",
    "githubactions",
    "nodejs",
    "postgres",
    "react",
    "sqlite",
    "tailwind",
    "vite",
]

ICON_LABELS = {
    "astro": "Astro",
    "bash": "Bash",
    "c": "C",
    "cloudflare": "Cloudflare",
    "cpp": "C++",
    "cs": "C#",
    "css": "CSS",
    "dart": "Dart",
    "docker": "Docker",
    "express": "Express.js",
    "flask": "Flask",
    "git": "Git",
    "github": "GitHub",
    "githubactions": "GitHub Actions",
    "go": "Go",
    "html": "HTML",
    "java": "Java",
    "js": "JavaScript",
    "kotlin": "Kotlin",
    "laravel": "Laravel",
    "linux": "Linux",
    "mysql": "MySQL",
    "nginx": "Nginx",
    "nodejs": "Node.js",
    "php": "PHP",
    "postgres": "PostgreSQL",
    "powershell": "PowerShell",
    "python": "Python",
    "react": "React",
    "rust": "Rust",
    "sqlite": "SQLite",
    "svelte": "Svelte",
    "tailwind": "Tailwind CSS",
    "ts": "TypeScript",
    "vite": "Vite",
    "vscode": "VS Code",
    "vue": "Vue",
    "windows": "Windows",
}

def get_existing_icons(readme_content):
    match = re.search(r"https://skillicons.dev/icons\?i=([a-zA-Z0-9,%]+)", readme_content)
    if match:
        raw_icons = urllib.parse.unquote(match.group(1))
        existing = [icon.strip().lower() for icon in raw_icons.split(",") if icon.strip()]
        print(f"Found existing icons in README: {existing}")
        return set(existing)
    return set()

def fetch_languages():
    is_actions_token = github_token and github_token.startswith("ghs_")
    
    if github_token and not is_actions_token:
        print("Using personal GITHUB_TOKEN to fetch all owned repositories (including private)...")
        url = "https://api.github.com/user/repos?per_page=100&type=owner"
        use_auth = True
    elif github_token:
        print("Using GITHUB_TOKEN for public repositories with auth rate-limit...")
        url = f"https://api.github.com/users/{username}/repos?per_page=100"
        use_auth = True
    else:
        print("Fetching public repositories without token (rate limited to 60 req/hr)...")
        url = f"https://api.github.com/users/{username}/repos?per_page=100"
        use_auth = False
        
    req = urllib.request.Request(url)
    if use_auth:
        req.add_header("Authorization", f"Bearer {github_token}")
    req.add_header("User-Agent", "antigravity-readme-updater")
    
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            repos = json.loads(response.read().decode())
    except Exception as e:
        print(f"Error fetching repos: {e}")
        if use_auth:
            print("Attempting fallback to public repos without auth...")
            use_auth = False
            try:
                public_url = f"https://api.github.com/users/{username}/repos?per_page=100"
                req_fallback = urllib.request.Request(public_url)
                req_fallback.add_header("User-Agent", "antigravity-readme-updater")
                with urllib.request.urlopen(req_fallback, timeout=15) as response:
                    repos = json.loads(response.read().decode())
            except Exception as fe:
                print(f"Fallback failed: {fe}")
                return []
        else:
            return []
    
    languages = set()
    for repo in repos:
        if repo.get("fork"):
            continue
        repo_name = repo.get("name")
        print(f"Fetching languages for repository: {repo_name}...")
        lang_url = f"https://api.github.com/repos/{username}/{repo_name}/languages"
        lang_req = urllib.request.Request(lang_url)
        if use_auth:
            lang_req.add_header("Authorization", f"Bearer {github_token}")
        lang_req.add_header("User-Agent", "antigravity-readme-updater")
        try:
            with urllib.request.urlopen(lang_req, timeout=15) as response:
                repo_langs = json.loads(response.read().decode())
                for lang in repo_langs.keys():
                    languages.add(lang.lower())
        except Exception as e:
            print(f"Error fetching languages for {repo_name}: {e}")
            
    return list(languages)

def compute_perline(count):
    if count <= 9:
        return max(count, 1)
    if count <= 18:
        return math.ceil(count / 2)
    return min(10, math.ceil(count / 3))

def main():
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        readme_path = "../README.md"
        
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    existing_icons = get_existing_icons(content)
    
    detected_langs = fetch_languages()
    print(f"Detected languages on GitHub: {detected_langs}")
    
    icons = set(SYSADMIN_TOOLS) | set(CORE_STACK)
    icons.update(existing_icons)
    
    for lang in detected_langs:
        mapped = LANGUAGE_MAP.get(lang)
        if mapped:
            icons.add(mapped)
            
    if "php" in detected_langs or "php" in icons:
        icons.add("laravel")
        icons.add("mysql")
            
    sorted_icons = sorted(list(icons))
    icons_str = ",".join(sorted_icons)
    icons_str_encoded = "%2C".join(sorted_icons)
    perline = compute_perline(len(sorted_icons))
    alt_text = "Tech stack: " + ", ".join(
        ICON_LABELS.get(icon, icon.capitalize()) for icon in sorted_icons
    )
    print(f"Final Tech Stack Icons ({len(sorted_icons)}, perline={perline}): {icons_str}")
    
    pattern = r"<!-- TECH-STACK-LIST:START -->.*?<!-- TECH-STACK-LIST:END -->"
    if not re.search(pattern, content, flags=re.DOTALL):
        print("Warning: TECH-STACK-LIST markers not found in README.md! No update performed.")
        return

    replacement = (
        f'<!-- TECH-STACK-LIST:START -->\n'
        f'<p align="center">\n'
        f'  <a href="https://skillicons.dev">\n'
        f'    <picture>\n'
        f'      <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i={icons_str_encoded}&perline={perline}&theme=dark" />\n'
        f'      <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i={icons_str_encoded}&perline={perline}&theme=light" />\n'
        f'      <img src="https://skillicons.dev/icons?i={icons_str}&perline={perline}&theme=dark" alt="{alt_text}" />\n'
        f'    </picture>\n'
        f'  </a>\n'
        f'</p>\n'
        f'<!-- TECH-STACK-LIST:END -->'
    )
    
    new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    if new_content != content:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print("Successfully updated README.md with dynamic Tech Stack!")
    else:
        print("README.md is already up to date with latest Tech Stack!")

if __name__ == "__main__":
    main()

