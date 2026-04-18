import os
import sys
from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon, QPixmap, QFont


def get_image_path(image_filename):
    """
    Get the correct path for an image file.
    Tries multiple locations to find the image.
    """
    # Get the directory of the current file
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # List of possible locations (in order of priority)
    possible_paths = [
        # 1. images folder in parent directory (main directory)
        os.path.join(os.path.dirname(current_dir), "images", image_filename),
        # 2. images folder in current directory (view/images)
        os.path.join(current_dir, "images", image_filename),
        # 3. current directory
        os.path.join(current_dir, image_filename),
        # 4. For MVC structure - try in controller's parent directory
        os.path.join(os.path.dirname(os.path.dirname(current_dir)), "images", image_filename),
        # 5. Just the filename
        image_filename,
    ]

    # Try each path
    for path in possible_paths:
        if os.path.exists(path):
            # Normalize the path for cross-platform compatibility
            normalized_path = os.path.normpath(path)
            return normalized_path

    # If image not found, print debug info
    print(f"⚠️  Image not found: {image_filename}")
    print(f"   Current directory: {current_dir}")
    print(f"   Checked paths: {possible_paths}")

    return None


def load_icon(icon_filename, size=QSize(24, 24)):
    """
    Load an icon with proper error handling.
    """
    try:
        icon_path = get_image_path(icon_filename)
        if icon_path:
            return QIcon(icon_path)
        else:
            # Return empty icon
            return QIcon()
    except Exception as e:
        print(f"Error loading icon {icon_filename}: {e}")
        return QIcon()


def load_pixmap(image_filename, width=None, height=None):
    """
    Load a pixmap with proper error handling.
    """
    try:
        image_path = get_image_path(image_filename)
        if image_path:
            pixmap = QPixmap(image_path)
            if width and height:
                pixmap = pixmap.scaled(width, height,
                                       Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
            return pixmap
        else:
            return QPixmap()
    except Exception as e:
        print(f"Error loading pixmap {image_filename}: {e}")
        return QPixmap()


def load_pixmap_scaled(image_filename, width, height):
    """
    Load and scale a pixmap with proper error handling.
    """
    try:
        image_path = get_image_path(image_filename)
        if image_path:
            pixmap = QPixmap(image_path)
            scaled_pixmap = pixmap.scaled(width, height,
                                          Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            return scaled_pixmap
        else:
            return QPixmap()
    except Exception as e:
        print(f"Error loading scaled pixmap {image_filename}: {e}")
        return QPixmap()