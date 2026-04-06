import os
from agents import function_tool


SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".html", ".css", ".json", ".yaml", ".yml"
}


@function_tool
def read_file(file_path: str) -> str:
    """Read a single code file and return its contents with line numbers."""
    if not os.path.exists(file_path):
        return f"ERROR: File not found at path: {file_path}"

    _, ext = os.path.splitext(file_path)
    if ext not in SUPPORTED_EXTENSIONS:
        return f"ERROR: Unsupported file type '{ext}'. Supported: {', '.join(SUPPORTED_EXTENSIONS)}"

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        numbered = [f"{i+1:>4} | {line}" for i, line in enumerate(lines)]
        content = "".join(numbered)
        return f"File: {file_path}\nLines: {len(lines)}\n\n{content}"
    except Exception as e:
        return f"ERROR reading file: {str(e)}"


@function_tool
def read_directory(dir_path: str) -> str:
    """Read all supported code files in a directory (non-recursive) and return their contents."""
    if not os.path.exists(dir_path):
        return f"ERROR: Directory not found at path: {dir_path}"

    if not os.path.isdir(dir_path):
        return f"ERROR: Path is not a directory: {dir_path}"

    results = []
    found = False

    for filename in sorted(os.listdir(dir_path)):
        filepath = os.path.join(dir_path, filename)
        if os.path.isfile(filepath):
            _, ext = os.path.splitext(filename)
            if ext in SUPPORTED_EXTENSIONS:
                found = True
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        lines = f.readlines()
                    numbered = [f"{i+1:>4} | {line}" for i, line in enumerate(lines)]
                    content = "".join(numbered)
                    results.append(f"=== File: {filename} ({len(lines)} lines) ===\n{content}")
                except Exception as e:
                    results.append(f"=== File: {filename} ===\nERROR: {str(e)}")

    if not found:
        return f"No supported code files found in: {dir_path}"

    return "\n\n".join(results)
