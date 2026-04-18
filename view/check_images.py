import os


def check_required_images():
    """Check if all required images exist"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    images_dir = os.path.join(parent_dir, "images")

    required_images = [
        "logo.png", "patient.png", "admin.png", "background.png",
        "dashboard_icon.png", "schedule_icon.png", "view_icon.png",
        "profile_icon.png", "eye_open.png", "eye_closed.png",
        "error_icon.png", "success_icon.png", "recent_icon.png",
        "upcoming_icon.png", "confirmed_icon.png", "service_icon.png",
        "calendar_icon.png", "refresh_icon.png"
    ]

    # Service images for dashboard
    service_images = [
        "dental_filling.png", "dental_implant.png", "emergency_visit.png",
        "orthodontic_braces.png", "root_canal.png", "veneers.png",
        "dental_xray.png", "gum_treatment.png", "pediatric_checkup.png",
        "teeth_whitening.png", "wisdom_tooth.png"
    ]

    print("🔍 Checking for required images...")
    print(f"Images directory: {images_dir}")
    print("-" * 60)

    # Check if images directory exists
    if not os.path.exists(images_dir):
        print(f"✗ Images directory NOT FOUND at: {images_dir}")
        print(f"   Creating images directory...")
        os.makedirs(images_dir, exist_ok=True)
        print(f"✓ Created images directory")

    all_required_found = True
    print("\nREQUIRED ICONS:")
    print("-" * 30)
    for image in required_images:
        image_path = os.path.join(images_dir, image)
        if os.path.exists(image_path):
            print(f"✓ {image}")
        else:
            print(f"✗ {image} - NOT FOUND")
            all_required_found = False

    print("\nSERVICE IMAGES (for dashboard):")
    print("-" * 30)
    all_service_found = True
    for image in service_images:
        image_path = os.path.join(images_dir, image)
        if os.path.exists(image_path):
            print(f"✓ {image}")
        else:
            print(f"✗ {image} - NOT FOUND (optional)")
            all_service_found = False

    print("-" * 60)
    if all_required_found:
        print("✅ All required images found!")
    else:
        print("⚠️  Some required images are missing!")
        print("\nYou need to copy these PNG files to the 'images' folder:")
        print("1. From your original patient.py project")
        print("2. Or create/download them")

    if not all_service_found:
        print("\nℹ️  Some service images are missing but they're optional.")
        print("   The app will use fallback backgrounds for missing service images.")

    return all_required_found


if __name__ == "__main__":
    check_required_images()