import math
import os
import random
from typing import Dict, List, Tuple

import numpy as np
from moviepy.editor import AudioFileClip, CompositeAudioClip, VideoClip
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
STATIC_AUDIO = os.path.join(PROJECT_ROOT, 'static', 'audio')
OUTPUT_VIDEO = os.path.join(PROJECT_ROOT, 'public', 'video', 'dissolution.mp4')
THUMBNAIL_PATH = os.path.join(PROJECT_ROOT, 'public', 'thumbnails')
THUMBNAIL_FILE = os.path.join(THUMBNAIL_PATH, 'dissolution-cover.png')
FONT_DIR = os.path.join(PROJECT_ROOT, 'assets', 'fonts')

WIDTH = 1920
HEIGHT = 1080
FPS = 24
DURATION = 55  # seconds

SCENES: List[Dict[str, float]] = [
    {"name": "intro", "start": 0, "duration": 10},
    {"name": "materials", "start": 10, "duration": 10},
    {"name": "process", "start": 20, "duration": 20},
    {"name": "conclusion", "start": 40, "duration": 15}
]


def ease_out_cubic(x: float) -> float:
    return 1 - pow(1 - x, 3)


def ease_in_out_quad(x: float) -> float:
    if x < 0.5:
        return 2 * x * x
    return 1 - pow(-2 * x + 2, 2) / 2


def clamp(value: float, min_value: float = 0.0, max_value: float = 1.0) -> float:
    return max(min_value, min(max_value, value))


def load_font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    font_path = os.path.join(FONT_DIR, filename)
    if not os.path.exists(font_path):
        raise FileNotFoundError(
            f"Font file '{filename}' not found in {FONT_DIR}. Please download the required fonts before rendering."
        )
    return ImageFont.truetype(font_path, size=size)


TITLE_FONT = None
TEXT_FONT = None
LABEL_FONT = None


def initialize_fonts() -> None:
    global TITLE_FONT, TEXT_FONT, LABEL_FONT
    TITLE_FONT = load_font('Vazirmatn-Bold.ttf', 140)
    TEXT_FONT = load_font('Vazirmatn-Regular.ttf', 56)
    LABEL_FONT = load_font('Vazirmatn-Bold.ttf', 48)


def create_gradient_background() -> Image.Image:
    top_color = np.array([254, 243, 255])
    bottom_color = np.array([227, 247, 255])
    gradient = np.linspace(0, 1, HEIGHT)[:, None]
    colors = (top_color * (1 - gradient) + bottom_color * gradient).astype(np.uint8)
    image = np.tile(colors[:, None, :], (1, WIDTH, 1))
    return Image.fromarray(image, mode='RGB')


BASE_BACKGROUND = create_gradient_background()

BUBBLES = [
    {
        'x': random.randint(100, WIDTH - 100),
        'speed': random.uniform(40, 70),
        'size': random.randint(60, 120),
        'offset': random.uniform(0, 20)
    }
    for _ in range(22)
]


def draw_bubbles(draw: ImageDraw.ImageDraw, t: float) -> None:
    for bubble in BUBBLES:
        cycle = HEIGHT + 400
        y = (HEIGHT + 200) - ((t * bubble['speed'] + bubble['offset'] * 50) % cycle)
        alpha = clamp((y - 200) / HEIGHT)
        bbox = [
            bubble['x'] - bubble['size'] / 2,
            y - bubble['size'] / 2,
            bubble['x'] + bubble['size'] / 2,
            y + bubble['size'] / 2
        ]
        if y < -150:
            continue
        draw.ellipse(bbox, outline=(255, 255, 255, int(120 * alpha)), width=6)
        inner_alpha = max(0, int(80 * alpha))
        draw.ellipse([
            bubble['x'] - bubble['size'] * 0.35,
            y - bubble['size'] * 0.35,
            bubble['x'] + bubble['size'] * 0.35,
            y + bubble['size'] * 0.35
        ], fill=(155, 246, 255, inner_alpha))


def draw_title(image: Image.Image, progress: float) -> None:
    draw = ImageDraw.Draw(image, 'RGBA')
    y_offset = int(200 - 140 * ease_out_cubic(progress))
    opacity = int(255 * clamp(progress * 1.8))
    draw.text((WIDTH / 2, y_offset), 'آزمایش حل شدن ذرات', font=TITLE_FONT, fill=(255, 77, 150, opacity), anchor='mm')
    subtitle = 'بیایید ببینیم اندازه ذرات چگونه بر سرعت حل شدن تاثیر می‌گذارد'
    draw.rounded_rectangle((WIDTH / 2 - 620, HEIGHT / 2 - 40, WIDTH / 2 + 620, HEIGHT / 2 + 40), radius=50,
                           fill=(255, 255, 255, int(180 * progress)))
    draw.text((WIDTH / 2, HEIGHT / 2), subtitle, font=TEXT_FONT, fill=(29, 44, 107, opacity), anchor='mm')


def beaker_particles(center: Tuple[int, int], radius: float, count: int, particle_size: float,
                     dissolve_progress: float) -> List[Tuple[float, float, float]]:
    particles = []
    for index in range(count):
        angle = (index / count) * math.pi * 2
        r = radius * (0.6 + 0.4 * math.sin(index * 1.8))
        x = center[0] + math.cos(angle) * r
        y = center[1] + math.sin(angle) * r * 0.6
        shrink = clamp(dissolve_progress - index * 0.03)
        size = particle_size * (1 - 0.75 * shrink)
        alpha = int(220 * (1 - 0.8 * shrink))
        particles.append((x, y, size if size > 8 else 8, alpha))
    return particles


def draw_cartoon_particle(draw: ImageDraw.ImageDraw, x: float, y: float, size: float, alpha: int,
                          accent: Tuple[int, int, int]) -> None:
    bbox = [x - size / 2, y - size / 2, x + size / 2, y + size / 2]
    draw.ellipse(bbox, fill=(accent[0], accent[1], accent[2], alpha), outline=(255, 255, 255, int(alpha * 0.6)),
                 width=4)
    eye_offset = size * 0.16
    eye_size = max(6, size * 0.18)
    draw.ellipse((x - eye_offset - eye_size / 2, y - eye_size / 2,
                  x - eye_offset + eye_size / 2, y + eye_size / 2), fill=(26, 32, 72, alpha))
    draw.ellipse((x + eye_offset - eye_size / 2, y - eye_size / 2,
                  x + eye_offset + eye_size / 2, y + eye_size / 2), fill=(26, 32, 72, alpha))
    mouth_width = max(size * 0.4, 18)
    mouth_height = max(size * 0.22, 8)
    draw.rounded_rectangle((x - mouth_width / 2, y + size * 0.1,
                            x + mouth_width / 2, y + size * 0.1 + mouth_height), radius=mouth_height / 2,
                           fill=(26, 32, 72, alpha))


def draw_beaker(image: Image.Image, position: Tuple[int, int], label: str, particle_size: float,
                dissolve_progress: float, highlight: bool = False) -> None:
    draw = ImageDraw.Draw(image, 'RGBA')
    x, y = position
    width = 360
    height = 520
    radius = 140
    border_color = (0, 187, 240, 240) if highlight else (255, 255, 255, 210)
    shadow_color = (0, 0, 0, 40)

    draw.ellipse((x - width / 2, y + height - 60, x + width / 2, y + height + 60), fill=shadow_color)
    draw.rounded_rectangle((x - width / 2, y - 40, x + width / 2, y + height), radius=80, outline=border_color,
                           width=8, fill=(255, 255, 255, 120))

    water_top = y + 40
    draw.rounded_rectangle((x - width / 2 + 12, water_top, x + width / 2 - 12, y + height - 16), radius=120,
                           fill=(63, 218, 216, 180))

    particles = beaker_particles((x, y + height / 2), 150, 14, particle_size, dissolve_progress)
    for particle in particles:
        draw_cartoon_particle(draw, particle[0], particle[1], particle[2], particle[3],
                              (0, 187, 240) if highlight else (140, 111, 247))

    if dissolve_progress > 0.2:
        for idx in range(5):
            offset = (dissolve_progress * 300 + idx * 30) % 260
            bubble_size = 20 + idx * 10
            bubble_x = x - 60 + idx * 40
            bubble_y = y + height - 120 - offset
            if bubble_y < y - 20:
                continue
            draw.ellipse((bubble_x - bubble_size / 2, bubble_y - bubble_size, bubble_x + bubble_size / 2,
                          bubble_y), outline=(255, 255, 255, 220), width=3, fill=(255, 255, 255, 80))

    label_bg = (255, 255, 255, 220)
    label_color = (0, 187, 240, 255) if highlight else (29, 44, 107, 255)
    draw.rounded_rectangle((x - 160, y - 120, x + 160, y - 60), radius=50, fill=label_bg)
    draw.text((x, y - 90), label, font=LABEL_FONT, fill=label_color, anchor='mm')


def draw_timer(image: Image.Image, t: float) -> None:
    draw = ImageDraw.Draw(image, 'RGBA')
    elapsed_percentage = clamp(t / DURATION)
    center = (WIDTH - 220, 220)
    draw.rounded_rectangle((center[0] - 120, center[1] - 120, center[0] + 120, center[1] + 120), radius=36,
                           fill=(255, 179, 198, 220))
    draw.text((center[0], center[1] - 40), 'زمان آزمایش', font=LABEL_FONT, fill=(255, 255, 255, 240), anchor='mm')
    draw.text((center[0], center[1] + 20), f"{int(t):02d}s", font=TITLE_FONT.font_variant(size=96),
              fill=(255, 255, 255, 255), anchor='mm')
    progress_width = 200
    draw.rounded_rectangle((center[0] - progress_width / 2, center[1] + 70,
                            center[0] + progress_width / 2, center[1] + 96), radius=16,
                           fill=(255, 255, 255, 100))
    draw.rounded_rectangle((center[0] - progress_width / 2, center[1] + 70,
                            center[0] - progress_width / 2 + progress_width * elapsed_percentage,
                            center[1] + 96), radius=16, fill=(255, 255, 255, 240))


def draw_materials_scene(image: Image.Image, progress: float) -> None:
    draw = ImageDraw.Draw(image, 'RGBA')
    draw.text((WIDTH / 2, 160), 'سه ظرف آب با اندازه ذرات متفاوت', font=TITLE_FONT.font_variant(size=96),
              fill=(29, 44, 107, 240), anchor='mm')
    vertical_shift = int(60 * (1 - ease_out_cubic(progress)))
    centers = [(WIDTH / 2 - 420, 420 + vertical_shift), (WIDTH / 2, 420 + vertical_shift),
               (WIDTH / 2 + 420, 420 + vertical_shift)]
    labels = ['ذرات درشت', 'ذرات متوسط', 'ذرات ریز']
    particle_sizes = [90, 60, 36]
    dissolve_scale = [0.25, 0.6, 1.0]
    for idx, center in enumerate(centers):
        draw_beaker(image, center, labels[idx], particle_sizes[idx], progress * dissolve_scale[idx], idx == 2)

    badges = ['ذرات درشت', 'ذرات متوسط', 'ذرات ریز']
    for idx, text in enumerate(badges):
        x = WIDTH / 2 - 280 + idx * 280
        y = 900 + int(16 * math.sin(progress * math.pi * 2 + idx))
        draw.rounded_rectangle((x - 170, y - 40, x + 170, y + 40), radius=40,
                               fill=(255, 255, 255, 220))
        draw.text((x, y), text, font=LABEL_FONT, fill=(0, 187, 240) if idx == 2 else (29, 44, 107), anchor='mm')


def draw_process_scene(image: Image.Image, progress: float, t: float) -> None:
    draw = ImageDraw.Draw(image, 'RGBA')
    draw.text((WIDTH / 2, 120), 'فرآیند حل شدن ذرات در آب', font=TITLE_FONT.font_variant(size=96),
              fill=(29, 44, 107, 240), anchor='mm')
    centers = [(WIDTH / 2 - 420, 420), (WIDTH / 2, 420), (WIDTH / 2 + 420, 420)]
    labels = ['ذرات درشت', 'ذرات متوسط', 'ذرات ریز']
    particle_sizes = [90, 60, 36]
    rates = [0.35, 0.65, 1.0]
    for idx, center in enumerate(centers):
        draw_beaker(image, center, labels[idx], particle_sizes[idx], clamp(progress * rates[idx]), idx == 2)
    draw_timer(image, t)
    draw.rounded_rectangle((WIDTH / 2 - 420, 900, WIDTH / 2 + 420, 980), radius=36, fill=(255, 255, 255, 230))
    draw.text((WIDTH / 2, 940), 'هرچه ذرات کوچک‌تر باشند، سریع‌تر حل می‌شوند!',
              font=TEXT_FONT.font_variant(size=60), fill=(29, 44, 107, 255), anchor='mm')


def draw_conclusion_scene(image: Image.Image, progress: float) -> None:
    draw = ImageDraw.Draw(image, 'RGBA')
    heading_opacity = int(255 * progress)
    draw.text((WIDTH / 2, 140), 'نتیجه‌گیری نهایی', font=TITLE_FONT.font_variant(size=110),
              fill=(255, 77, 150, heading_opacity), anchor='mm')
    chart_x = WIDTH / 2 - 420
    chart_y = 280
    draw.rounded_rectangle((chart_x, chart_y, chart_x + 520, chart_y + 520), radius=40,
                           fill=(255, 255, 255, 230))
    labels = ['ذرات درشت', 'ذرات متوسط', 'ذرات ریز']
    max_width = 420
    fills = [(140, 111, 247), (0, 187, 240), (255, 209, 102)]
    for idx, text in enumerate(labels):
        y = chart_y + 100 + idx * 140
        draw.text((chart_x + 80, y), text, font=LABEL_FONT, fill=(29, 44, 107), anchor='mm')
        draw.rounded_rectangle((chart_x + 160, y - 30, chart_x + 160 + max_width, y + 30), radius=24,
                               fill=(255, 227, 241, 220))
        bar_width = max_width * clamp(progress) * (0.35 + idx * 0.35)
        draw.rounded_rectangle((chart_x + 160, y - 30, chart_x + 160 + bar_width, y + 30), radius=24,
                               fill=(*fills[idx], 240))

    conclusion_box = (WIDTH / 2 + 180, 340, WIDTH / 2 + 600, 700)
    draw.rounded_rectangle(conclusion_box, radius=46, fill=(229, 255, 255, 230), outline=(0, 187, 240, 220), width=6)
    draw.text(((conclusion_box[0] + conclusion_box[2]) / 2, conclusion_box[1] + 120),
              'نتیجه: ذرات ریزتر سریع‌تر حل می‌شوند!', font=TEXT_FONT.font_variant(size=64),
              fill=(29, 44, 107), anchor='mm')
    draw.rounded_rectangle((conclusion_box[0] + 40, conclusion_box[3] - 140, conclusion_box[2] - 40,
                            conclusion_box[3] - 40), radius=40, fill=(255, 255, 255, 240))
    draw.text(((conclusion_box[0] + conclusion_box[2]) / 2, conclusion_box[3] - 90),
              'ذرات ریز برنده آزمایش!', font=LABEL_FONT, fill=(0, 187, 240), anchor='mm')


def determine_scene(t: float) -> Tuple[str, float]:
    for scene in SCENES:
        if scene['start'] <= t < scene['start'] + scene['duration']:
            progress = (t - scene['start']) / scene['duration']
            return scene['name'], clamp(progress)
    last = SCENES[-1]
    return last['name'], 1.0


def make_frame(t: float) -> np.ndarray:
    canvas = BASE_BACKGROUND.copy()
    draw_bubbles(ImageDraw.Draw(canvas, 'RGBA'), t)
    scene_name, scene_progress = determine_scene(t)
    if scene_name == 'intro':
        draw_title(canvas, scene_progress)
    elif scene_name == 'materials':
        draw_materials_scene(canvas, scene_progress)
    elif scene_name == 'process':
        draw_process_scene(canvas, scene_progress, t)
    elif scene_name == 'conclusion':
        draw_conclusion_scene(canvas, scene_progress)
    return np.array(canvas)


def ensure_directories() -> None:
    os.makedirs(os.path.dirname(OUTPUT_VIDEO), exist_ok=True)
    os.makedirs(THUMBNAIL_PATH, exist_ok=True)


def render_thumbnail(video_array: np.ndarray) -> None:
    image = Image.fromarray(video_array)
    image.resize((1280, 720)).save(THUMBNAIL_FILE, format='PNG')


def main() -> None:
    initialize_fonts()
    ensure_directories()

    print('Generating animation frames...')
    clip = VideoClip(make_frame, duration=DURATION)

    background_audio = AudioFileClip(os.path.join(STATIC_AUDIO, 'background.wav')).volumex(0.45)
    sparkle_audio = AudioFileClip(os.path.join(STATIC_AUDIO, 'sparkle.wav')).volumex(0.7).set_start(10)
    success_audio = AudioFileClip(os.path.join(STATIC_AUDIO, 'success.wav')).volumex(0.9).set_start(45)

    audio = CompositeAudioClip([background_audio, sparkle_audio, success_audio]).set_duration(DURATION)
    clip = clip.set_audio(audio)

    frame_for_thumbnail = make_frame(3.5)
    render_thumbnail(frame_for_thumbnail)

    print('Rendering MP4 video...')
    clip.write_videofile(
        OUTPUT_VIDEO,
        fps=FPS,
        codec='libx264',
        audio_codec='aac',
        bitrate='6000k',
        threads=4,
        preset='medium'
    )

    print(f'Video rendered successfully to {OUTPUT_VIDEO}')


if __name__ == '__main__':
    main()
