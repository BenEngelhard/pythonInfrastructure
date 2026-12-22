import subprocess
import numpy as np


class VideoWriter:
    def __init__(self, output_file, frame_size=(968, 608), fps=100.0):
        self.output_file = output_file
        self.frame_size = frame_size
        self.fps = fps
        self.frame_count = 0

        width, height = self.frame_size

        cmd = [
            "ffmpeg",
            "-loglevel", "error",
            "-y",

            # Input
            "-f", "rawvideo",
            "-pix_fmt", "gray",
            "-s", f"{width}x{height}",
            "-framerate", str(self.fps),
            "-i", "-",

            # Output
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-fps_mode", "passthrough",

            self.output_file
        ]

        self.writer = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE
        )

    def write_frame(self, frame):
        width, height = self.frame_size

        if frame.shape[:2] != (height, width):
            raise ValueError(
                f"Expected frame size {(width, height)}, "
                f"got {(frame.shape[1], frame.shape[0])}"
            )

        if frame.dtype != np.uint8:
            raise ValueError(
                f"Expected uint8 frame, got {frame.dtype}"
            )

        if frame.ndim != 3 or frame.shape[2] != 1:
            raise ValueError(
                "Expected BGR frame with 1 channels"
            )

        frame = frame[:, :, 0]
        self.writer.stdin.write(frame.tobytes())
        self.frame_count += 1

    def close(self):
        if self.writer.stdin:
            self.writer.stdin.close()

        self.writer.wait()
        print(f'number of video frames written = {self.frame_count}')

        if self.writer.returncode != 0:
            raise RuntimeError(
                f"FFmpeg exited with error code {self.writer.returncode}"
            )