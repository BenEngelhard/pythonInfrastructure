import threading
import cv2


class LiveVideoDisplay:
    def __init__(self, window_name="Live Video", wait_ms=30):
        self.window_name = window_name
        self.wait_ms = wait_ms
        self.lock = threading.Lock()
        self.frame_ready = threading.Event()
        self.running = True
        self.pending_frame = None
        self.thread = threading.Thread(target=self._display_loop, daemon=True)
        self.thread.start()

    def try_submit_frame(self, frame):
        if not self.running:
            return False

        # Do not wait for the display thread.
        if not self.lock.acquire(blocking=False):
            return False

        try:
            # Previous preview frame has not been consumed yet.
            if self.frame_ready.is_set():
                return False

            # Important: copy while the camera buffer is still valid.
            self.pending_frame = frame.copy()

            self.frame_ready.set()
            return True

        finally:
            self.lock.release()

    def _display_loop(self):
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

        while self.running:
            # Wait until either a frame arrives or enough time passes
            # to service the OpenCV window.
            got_frame = self.frame_ready.wait(self.wait_ms / 1000)
            if not self.running:
                break   # we might be in a final activation during shut down
            else:
                cv2.pollKey()

            if got_frame:
                with self.lock:
                    frame = self.pending_frame
                cv2.imshow(self.window_name, frame)
                cv2.pollKey()
                self.frame_ready.clear()

        cv2.destroyWindow(self.window_name)

    def close(self):
        self.running = False
        self.frame_ready.set()

        if self.thread is not None:
            self.thread.join()