#!/usr/bin/env python3
"""
Script to convert the documentation to PDF.
Requires: pip install markdown pdfkit
Notes: On Windows, wkhtmltopdf may be required by pdfkit. If not available,
this script will save a styled HTML file as a fallback.
"""

import os
import subprocess
import sys

def _wkhtmltopdf_paths():
    """Return plausible wkhtmltopdf paths on Windows and others."""
    candidates = []
    # Common Windows install locations
    program_files = os.environ.get("ProgramFiles", r"C:\\Program Files")
    program_files_x86 = os.environ.get("ProgramFiles(x86)", r"C:\\Program Files (x86)")
    candidates += [
        os.path.join(program_files, "wkhtmltopdf", "bin", "wkhtmltopdf.exe"),
        os.path.join(program_files_x86, "wkhtmltopdf", "bin", "wkhtmltopdf.exe"),
        r"C:\\Program Files\\wkhtmltopdf\\bin\\wkhtmltopdf.exe",
        r"C:\\Program Files (x86)\\wkhtmltopdf\\bin\\wkhtmltopdf.exe",
    ]
    # PATH lookup fallback
    candidates.append("wkhtmltopdf")
    return candidates

def create_pdf():
    try:
        # Check if required packages are installed
        try:
            import markdown
            import pdfkit
        except ImportError:
            print("Installing required packages...")
            subprocess.run([sys.executable, "-m", "pip", "install", "markdown", "pdfkit"], check=True)
            import markdown
            import pdfkit

        # Read the markdown file
        with open("MOVIE_POSTER_FIX_DOCUMENTATION.md", "r", encoding="utf-8") as f:
            markdown_content = f.read()

        # Convert markdown to HTML
        html_content = markdown.markdown(markdown_content, extensions=['codehilite', 'fenced_code'])

        # Add CSS styling
        styled_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Movie Poster Fix Documentation</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                    color: #333;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: #2c3e50;
                    border-bottom: 2px solid #3498db;
                    padding-bottom: 10px;
                }}
                code {{
                    background-color: #f4f4f4;
                    padding: 2px 4px;
                    border-radius: 3px;
                    font-family: 'Courier New', monospace;
                }}
                pre {{
                    background-color: #f4f4f4;
                    padding: 15px;
                    border-radius: 5px;
                    overflow-x: auto;
                }}
                .emoji {{
                    font-size: 1.2em;
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    margin: 20px 0;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: left;
                }}
                th {{
                    background-color: #f2f2f2;
                }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """

        # Try to convert HTML to PDF with auto-detected wkhtmltopdf
        try:
            cfg = None
            for path in _wkhtmltopdf_paths():
                try:
                    if path == "wkhtmltopdf":
                        # Check if available on PATH
                        out = subprocess.run([path, "-V"], capture_output=True)
                        if out.returncode == 0:
                            cfg = pdfkit.configuration(wkhtmltopdf=path)
                            break
                    elif os.path.exists(path):
                        cfg = pdfkit.configuration(wkhtmltopdf=path)
                        break
                except Exception:
                    continue

            if cfg is not None:
                pdfkit.from_string(styled_html, "MOVIE_POSTER_FIX_DOCUMENTATION.pdf", configuration=cfg)
                print("PDF created successfully: MOVIE_POSTER_FIX_DOCUMENTATION.pdf")
            else:
                raise RuntimeError("wkhtmltopdf not found")
        except Exception:
            # Fallback: write HTML file instead of PDF
            fallback_html = "MOVIE_POSTER_FIX_DOCUMENTATION.html"
            with open(fallback_html, "w", encoding="utf-8") as hf:
                hf.write(styled_html)
            print("wkhtmltopdf not detected; saved styled HTML instead:", fallback_html)

    except Exception as e:
        # Avoid unicode emojis due to Windows codepage issues
        print(f"Error creating PDF: {e}")
        print("You can still read the documentation in: MOVIE_POSTER_FIX_DOCUMENTATION.md")

if __name__ == "__main__":
    create_pdf()


