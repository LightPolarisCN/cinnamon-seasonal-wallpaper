import os


class Images:
    """Helpers for listing images and extracting HEIC files."""

    def get_images_from_folder(self, URI: str) -> list:
        items = []
        if not URI or not os.path.isdir(URI):
            return items
        for file in os.listdir(URI):
            if file.lower().endswith(("jpg", "jpeg", "png", "bmp", "svg", "webp")):
                items.append(file)
        items.sort()
        return items

    def extract_heic_file(self, file_uri: str) -> bool:
        try:
            extract_folder = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)) + \
                "/images/extracted_images/"
            file_name: str = file_uri[file_uri.rfind("/") + 1:]
            file_name = file_name[:file_name.rfind(".")]
            os.makedirs(extract_folder, exist_ok=True)
            for file in self.get_images_from_folder(extract_folder):
                os.remove(extract_folder + file)
            os.system("heif-convert '" + file_uri + "' '" + extract_folder + file_name + ".jpg'")
            return True
        except Exception:
            return False
