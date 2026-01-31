#!/usr/bin/env python3
"""
Eye Opening and Closing Animation Video Generator

Creates a smooth animation of an eye opening and closing,
then exports it as an MP4 video file.
"""

import math
from PIL import Image, ImageDraw
import subprocess
import os
import shutil


def draw_eye(draw, center_x, center_y, eye_width, eye_height, openness, size):
    """
    Draw an eye with specified openness level.

    Args:
        draw: PIL ImageDraw object
        center_x, center_y: Center position of the eye
        eye_width: Width of the eye
        eye_height: Maximum height of the eye when fully open
        openness: 0.0 (closed) to 1.0 (fully open)
        size: Image size tuple
    """
    # Background - soft skin tone
    draw.rectangle([0, 0, size[0], size[1]], fill=(255, 228, 196))

    # Calculate current eye opening height
    current_height = eye_height * openness

    if openness < 0.05:
        # Eye is closed - draw a horizontal line with slight curve
        draw.arc(
            [center_x - eye_width // 2, center_y - 5,
             center_x + eye_width // 2, center_y + 5],
            0, 180,
            fill=(60, 40, 30),
            width=3
        )
        # Eyelashes when closed
        for i in range(-4, 5):
            lash_x = center_x + i * (eye_width // 10)
            lash_length = 8 + abs(i) * 2
            draw.line(
                [lash_x, center_y, lash_x, center_y - lash_length],
                fill=(40, 30, 20),
                width=2
            )
        return

    # Eye white (sclera) - almond shape using polygon
    points = []
    num_points = 50
    for i in range(num_points):
        angle = (i / num_points) * 2 * math.pi
        # Create almond shape
        x = center_x + (eye_width // 2) * math.cos(angle)
        # Vertical compression based on openness
        y_factor = math.sin(angle)
        y = center_y + (current_height // 2) * y_factor
        points.append((x, y))

    # Draw eye white
    draw.polygon(points, fill=(255, 255, 255), outline=(60, 40, 30))

    # Iris
    iris_radius = int(min(current_height, eye_width) * 0.35)
    iris_color = (70, 130, 180)  # Steel blue

    # Iris position (slightly offset for natural look)
    iris_x = center_x
    iris_y = center_y

    # Draw iris
    draw.ellipse(
        [iris_x - iris_radius, iris_y - iris_radius,
         iris_x + iris_radius, iris_y + iris_radius],
        fill=iris_color,
        outline=(40, 80, 120)
    )

    # Pupil
    pupil_radius = int(iris_radius * 0.45)
    draw.ellipse(
        [iris_x - pupil_radius, iris_y - pupil_radius,
         iris_x + pupil_radius, iris_y + pupil_radius],
        fill=(20, 20, 20)
    )

    # Light reflection (catchlight)
    reflection_radius = int(pupil_radius * 0.3)
    reflection_x = iris_x - iris_radius // 3
    reflection_y = iris_y - iris_radius // 3
    draw.ellipse(
        [reflection_x - reflection_radius, reflection_y - reflection_radius,
         reflection_x + reflection_radius, reflection_y + reflection_radius],
        fill=(255, 255, 255)
    )

    # Second smaller reflection
    reflection2_radius = int(reflection_radius * 0.5)
    reflection2_x = iris_x + iris_radius // 4
    reflection2_y = iris_y + iris_radius // 4
    draw.ellipse(
        [reflection2_x - reflection2_radius, reflection2_y - reflection2_radius,
         reflection2_x + reflection2_radius, reflection2_y + reflection2_radius],
        fill=(255, 255, 255)
    )

    # Upper eyelid
    lid_points = []
    for i in range(num_points // 2 + 1):
        angle = math.pi + (i / (num_points // 2)) * math.pi
        x = center_x + (eye_width // 2 + 5) * math.cos(angle)
        y_base = center_y + (current_height // 2) * math.sin(angle)
        # Add eyelid thickness
        y = y_base - 3
        lid_points.append((x, y))

    # Complete the lid shape
    lid_points.append((center_x + eye_width // 2 + 10, center_y - current_height))
    lid_points.append((center_x - eye_width // 2 - 10, center_y - current_height))

    draw.polygon(lid_points, fill=(255, 228, 196))

    # Eyelid crease
    crease_y = center_y - current_height // 2 - 15
    draw.arc(
        [center_x - eye_width // 2 + 10, crease_y - 10,
         center_x + eye_width // 2 - 10, crease_y + 20],
        200, 340,
        fill=(200, 170, 150),
        width=2
    )

    # Upper eyelashes
    if openness > 0.3:
        num_lashes = 8
        for i in range(num_lashes):
            t = i / (num_lashes - 1)
            angle = math.pi + t * math.pi
            lash_x = center_x + (eye_width // 2 - 5) * math.cos(angle)
            lash_y = center_y + (current_height // 2 - 2) * math.sin(angle)

            # Lash direction - curve outward
            lash_angle = angle - math.pi / 2
            lash_length = 12 + (1 - abs(t - 0.5) * 2) * 8

            end_x = lash_x + lash_length * math.cos(lash_angle) * 0.3
            end_y = lash_y - lash_length

            draw.line(
                [lash_x, lash_y, end_x, end_y],
                fill=(30, 20, 15),
                width=2
            )

    # Lower eyelid outline
    draw.arc(
        [center_x - eye_width // 2, center_y - current_height // 4,
         center_x + eye_width // 2, center_y + current_height // 2 + 10],
        20, 160,
        fill=(180, 150, 140),
        width=1
    )


def ease_in_out(t):
    """Smooth easing function for natural animation."""
    return t * t * (3 - 2 * t)


def generate_frames(output_dir, size=(400, 300), fps=30, duration=3.0):
    """
    Generate animation frames.

    Args:
        output_dir: Directory to save frames
        size: Image size (width, height)
        fps: Frames per second
        duration: Total animation duration in seconds

    Returns:
        List of frame file paths
    """
    os.makedirs(output_dir, exist_ok=True)

    total_frames = int(fps * duration)
    frames = []

    center_x = size[0] // 2
    center_y = size[1] // 2
    eye_width = int(size[0] * 0.5)
    eye_height = int(size[1] * 0.4)

    for frame_num in range(total_frames):
        # Calculate time in animation cycle
        t = frame_num / total_frames

        # Animation phases:
        # 0.0 - 0.15: Eye closed
        # 0.15 - 0.4: Eye opening
        # 0.4 - 0.6: Eye open
        # 0.6 - 0.85: Eye closing
        # 0.85 - 1.0: Eye closed

        if t < 0.15:
            openness = 0.0
        elif t < 0.4:
            # Opening phase
            phase_t = (t - 0.15) / 0.25
            openness = ease_in_out(phase_t)
        elif t < 0.6:
            openness = 1.0
        elif t < 0.85:
            # Closing phase
            phase_t = (t - 0.6) / 0.25
            openness = 1.0 - ease_in_out(phase_t)
        else:
            openness = 0.0

        # Create frame
        img = Image.new('RGB', size, (255, 228, 196))
        draw = ImageDraw.Draw(img)

        draw_eye(draw, center_x, center_y, eye_width, eye_height, openness, size)

        # Save frame
        frame_path = os.path.join(output_dir, f'frame_{frame_num:04d}.png')
        img.save(frame_path)
        frames.append(frame_path)

        # Progress indicator
        if frame_num % 10 == 0:
            print(f'Generated frame {frame_num + 1}/{total_frames}')

    print(f'Generated {total_frames} frames')
    return frames


def create_video_ffmpeg(frames_dir, output_path, fps=30):
    """Create video using ffmpeg."""
    cmd = [
        'ffmpeg',
        '-y',  # Overwrite output file
        '-framerate', str(fps),
        '-i', os.path.join(frames_dir, 'frame_%04d.png'),
        '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p',
        '-crf', '23',
        output_path
    ]

    print(f'Creating video with ffmpeg...')
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f'ffmpeg error: {result.stderr}')
        return False

    print(f'Video created: {output_path}')
    return True


def create_video_imageio(frames, output_path, fps=30):
    """Create video using imageio (fallback)."""
    try:
        import imageio
    except ImportError:
        print("imageio not available")
        return False

    print(f'Creating video with imageio...')

    writer = imageio.get_writer(output_path, fps=fps)

    for i, frame_path in enumerate(frames):
        img = imageio.imread(frame_path)
        writer.append_data(img)
        if i % 10 == 0:
            print(f'Processing frame {i + 1}/{len(frames)}')

    writer.close()
    print(f'Video created: {output_path}')
    return True


def create_gif(frames, output_path, fps=30):
    """Create animated GIF as fallback."""
    print(f'Creating GIF...')

    images = []
    for frame_path in frames:
        img = Image.open(frame_path)
        images.append(img.copy())

    duration = int(1000 / fps)  # milliseconds per frame

    images[0].save(
        output_path,
        save_all=True,
        append_images=images[1:],
        duration=duration,
        loop=0
    )

    print(f'GIF created: {output_path}')
    return True


def main():
    """Main function to generate eye animation video."""
    print("=" * 50)
    print("Eye Animation Video Generator")
    print("=" * 50)

    # Configuration
    size = (400, 300)
    fps = 30
    duration = 3.0  # seconds

    frames_dir = 'frames'
    output_video = 'eye_animation.mp4'
    output_gif = 'eye_animation.gif'

    # Generate frames
    print("\nGenerating animation frames...")
    frames = generate_frames(frames_dir, size, fps, duration)

    # Try to create video with ffmpeg first
    video_created = False

    if shutil.which('ffmpeg'):
        video_created = create_video_ffmpeg(frames_dir, output_video, fps)

    if not video_created:
        # Try imageio as fallback
        video_created = create_video_imageio(frames, output_video, fps)

    # Also create a GIF
    create_gif(frames, output_gif, fps)

    # Cleanup frames
    print("\nCleaning up temporary frames...")
    shutil.rmtree(frames_dir)

    print("\n" + "=" * 50)
    print("Animation complete!")
    if video_created:
        print(f"Video saved: {output_video}")
    print(f"GIF saved: {output_gif}")
    print("=" * 50)


if __name__ == '__main__':
    main()
