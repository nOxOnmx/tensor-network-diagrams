"""Convert one unscaled TNKit Figma PDF to paper units. Only plain vector art is supported."""

import argparse
import xml.etree.ElementTree as ET
from pathlib import Path

import pymupdf as pdf


def compact(source, destination):
    with pdf.open(source) as doc:
        if not doc.is_pdf or len(doc) != 1:
            raise ValueError("Select one exported PDF frame")
        if doc.metadata.get("producer") != "Figma":
            raise ValueError("Expected the original Figma export. The input may already be scaled.")
        page = doc[0]
        if page.get_text().strip() or page.get_links() or page.first_annot or page.first_widget:
            raise ValueError("Keep live text, annotations and links in the original")
        root = ET.fromstring(page.get_svg_image())
        if not len(root) or any(e.tag.split("}")[-1] != "path" or len(e) for e in root):
            raise ValueError("Only plain paths are supported. Keep the original export.")
        root.set("width", str(page.rect.width * 0.75))
        root.set("height", str(page.rect.height * 0.75))
        with pdf.open(stream=ET.tostring(root), filetype="svg") as svg:
            data = svg.convert_to_pdf()
        with pdf.open(stream=data, filetype="pdf") as result:
            result.set_metadata({})
            # Compare the artwork at the same resolution, including transparency.
            zoom = min(6, 1800 / max(page.rect.width, page.rect.height))
            a = page.get_pixmap(matrix=pdf.Matrix(zoom, zoom), alpha=True)
            b = result[0].get_pixmap(matrix=pdf.Matrix(zoom / 0.75, zoom / 0.75), alpha=True)
            if (a.width, a.height) != (b.width, b.height) or not sum(a.samples):
                raise ValueError("Unexpected size or empty figure")
            error = sum(abs(x - y) for x, y in zip(a.samples, b.samples)) / sum(a.samples)
            if error > 0.01:
                raise ValueError(f"Rendered difference {error:.2%}. Inspect the original.")
            data = result.tobytes(clean=True, garbage=4, deflate=True, no_new_id=True)
    with Path(destination).open("xb") as out:
        out.write(data)
    print(
        f"{Path(source).stat().st_size} to {len(data)} bytes, relative pixel difference {error:.3%}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("destination", help="New PDF path. Never pass an already scaled figure.")
    args = parser.parse_args()
    compact(args.source, args.destination)
