from pathlib import Path
import pyvips
# 1. Configuration for 1080p Video
WIDTH = 1920
HEIGHT = 1080
FONT_SIZE = 96 # Adjusted for 1080p visibility
# TEXT_COLOR = [255, 255, 255] # White [R, G, B]
# TEXT_COLOR = [255, 128+64, 0] # White [R, G, B]
TEXT_COLOR = [255, 255, 255] # White [R, G, B]
BOTTOM_PADDING = 50 

def drawcaption(txt, fn):
    # 2. Render the Bangla text as a 1-band mask
    # Pango handles the complex conjuncts automatically
    text_mask = pyvips.Image.text(
        txt, 
        font=f"Noto Sans Bengali {FONT_SIZE}",
        align="centre",
        width=WIDTH - 200 # Allow side margins
    )

    # 3. Create the 1080p Canvas
    # We use 'south' to center horizontally and stick to the bottom.
    # To add bottom padding, we gravity to a slightly shorter height first, 
    # then embed it into the full 1080p frame.
    padded_height = HEIGHT - BOTTOM_PADDING
    canvas_mask = text_mask.gravity('south', WIDTH, padded_height, extend=20)

    # Embed into the final 1080p frame to create the bottom gap
    final_mask = canvas_mask.embed(0, 0, WIDTH, HEIGHT)

    # 4. Apply Color and Transparency
    # Create a solid color image (3 bands: RGB)
    color_img = final_mask.new_from_image(TEXT_COLOR)

    # Join the color bands with our mask as the Alpha channel (4 bands: RGBA)
    result = color_img.bandjoin(final_mask)

    # 5. Save the transparent PNG
    result.write_to_file(fn)

# 1. Configuration
WIDTH = 1920
HEIGHT = 1080
BOX_HEIGHT = 150
# BOX_OPACITY = 128  # 0.5 opacity (128 out of 255)
BOX_OPACITY = 10  # 0.5 opacity (128 out of 255)
# BOX_OPACITY = 96  # 0.5 opacity (128 out of 255)
BOX_COLOR = [0, 0, 0]      # Solid Black Text [R, G, B]
# TEXT_COLOR = [255, 128+64, 0] # White [R, G, B]

TEXT_COLOR = [255, 255, 255]  # White Background Box [R, G, B]
TEXT_BG_COLOR = [255, 255, 0]  # White Background Box [R, G, B]
BLUR_SIGMA=10
RANK = 7
RANKW = RANK
RANKH = RANK
def drawcaption_in_box(txt, fn):

    # 2. Create the Background Box Layer
    # Create a solid white box with 50% opacity (128)
    box_base = pyvips.Image.black(WIDTH, BOX_HEIGHT)  # White base
    box_alpha = pyvips.Image.black(WIDTH, BOX_HEIGHT) + BOX_OPACITY
    box_layer = box_base.new_from_image(BOX_COLOR).bandjoin(box_alpha).copy(interpretation="srgb")

    # 3. Create the Text Layer
    # Render text as a mask (100% opaque where text exists)
    text_mask = pyvips.Image.text(
        txt, 
        font=f"Noto Sans Bengali {FONT_SIZE}",
        align="centre",
        width=WIDTH - 200
    )
    # Position text mask in the center of the box area
    text_mask_centered = text_mask.gravity('centre', WIDTH, BOX_HEIGHT)
    blurred_mask = text_mask_centered.rank(RANKW, RANKH, RANKW*RANKH-1).gaussblur(BLUR_SIGMA)
  
    # Apply solid color and opaque alpha channel to text
    text_layer = text_mask_centered.new_from_image(TEXT_COLOR).bandjoin(text_mask_centered).copy(interpretation="srgb")
    text_bg_layer = blurred_mask.new_from_image(TEXT_BG_COLOR).bandjoin(blurred_mask).copy(interpretation="srgb")

    # 4. Composite: Text (Opaque) OVER Box (Semi-Transparent)
    # This ensures the text has its own 1.0 opacity on top of the 0.5 box
    caption_bar = box_layer.composite([text_bg_layer, text_layer], 'over')

    # 5. Place on Final 1080p Canvas
    final_image = caption_bar.gravity('south', WIDTH, HEIGHT)

    final_image.write_to_file(fn)

def render(fn):
    file_path = Path(fn)
    with open(file_path, 'r', encoding='utf-8') as file:
        caption_folder = file_path.parent.joinpath("caption")
        caption_folder.mkdir(parents=True, exist_ok=True)
        n = 1
        for line in file:
            x = line.strip()
            if x:
                # line includes the trailing newline '\n'
                caption = caption_folder.joinpath(f"caption{n:02}.png")
                drawcaption_in_box(x, caption)  # strip() removes trailing whitespace/newlines
                n = n + 1

