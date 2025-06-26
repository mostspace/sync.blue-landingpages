from PIL import Image
import os


def convert_png_to_webp(folder_path='logos'):
    if not os.path.exists(folder_path):
        print(f'Error: Folder does not exist: {folder_path}')
        return

    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith('.png'):
                img_path = os.path.join(root, file)

                try:
                    # Open the image
                    img = Image.open(img_path)

                    # Convert to RGBA if necessary to handle transparency
                    if img.mode != 'RGBA':
                        img = img.convert('RGBA')

                    # Remove the background by making pure white and near white pixels transparent
                    datas = img.getdata()
                    newData = []
                    for item in datas:
                        # If pixel is white or near white, make it transparent
                        if item[0] > 240 and item[1] > 240 and item[2] > 240:
                            newData.append((255, 255, 255, 0))
                        else:
                            newData.append(item)
                    img.putdata(newData)

                    # Save  as WebP
                    webp_path = img_path.replace('.png', '.webp')
                    img.save(webp_path, 'WEBP', quality=85)

                    print(f'Successfully converted: {img_path}')
                except Exception as e:
                    print(f'Error processing image: {img_path} - {e}')


if __name__ == "__main__":
    convert_png_to_webp()
