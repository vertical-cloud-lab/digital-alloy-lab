# Settings for the CubXL deck camera stream, read by device.py once at start-up.
# The real file is ~/ac-training-lab/src/ac_training_lab/picam/my_secrets.py on
# the CubXL Pi, mode 600, and is never committed: LAMBDA_FUNCTION_URL lets
# anyone create and end broadcasts on the channel.

# The lab's streaming Lambda (vertical-cloud-lab/streamingLambda). Copy the line
# from another stream-cam Pi's my_secrets.py, Pi to Pi, without printing it;
# see README.md.
LAMBDA_FUNCTION_URL = "https://..."

# Appears in the broadcast title: "<WORKFLOW_NAME> stream <CAM_NAME>, <date>".
CAM_NAME = "widecam-cubxl"

# Matched (case-insensitive substring) against broadcast titles to end the
# previous broadcast, and against playlist titles to file the new one. No
# playlist on the channel contained "CubXL" on 2026-12-02, so the first start
# creates "CubXL deck cam Livestreams Playlist". "deck cam" leaves room for a
# second CubXL camera ("CubXL side cam") without either ending the other.
WORKFLOW_NAME = "CubXL deck cam"

PRIVACY_STATUS = "public"  # "private", "public" or "unlisted"

# Camera 0 is the Camera Module 3 Wide (imx708_wide) that sees the whole deck,
# the one deckcam.py shows. Camera 1, beside the capper, is left free for the
# run tools' stills.
CAMERA_NUM = 0

# Fixed focus, in dioptres. A focus sweep over the deck on 2026-12-02
# (focus_sweep.py) was sharpest at 0.5-1.0; 1.0 favours the vial caps, which
# stand above the deck. Fixed, so it doesn't refocus on the gantry head as it
# passes. "continuous" for autofocus.
LENS_POSITION = 1.0

# Orientation, as deckcam.py shows it (no flips), so stream frames and earlier
# deck frames line up. The flips happen in the sensor readout and cost nothing;
# CAMERA_ROTATION (0, 90, 180, 270) is an ffmpeg filter.
CAMERA_VFLIP = False
CAMERA_HFLIP = False
CAMERA_ROTATION = 0

# A preset ("144p" ... "1080p", all 16:9) or "WIDTHxHEIGHT". 720p at 10 fps
# keeps the gantry's motion smooth and the encode small: this Pi has 1 GB of
# RAM and also runs CubOS, the OT-2 link and the EZstat link.
RESOLUTION = "720p"
FRAME_RATE = 10

# Burn lab local time (top left) into every frame. Forces an ffmpeg re-encode.
TIMESTAMP_OVERLAY = True

# The IMX708's full field of view, 2x2 binned, as deckcam.py uses. The ISP
# scales it to RESOLUTION for the stream and keeps it whole (2304x1296) for
# stills. Without it libcamera may pick the 1536x864 mode, a centre crop.
SENSOR_MODE = "2304:1296"

# "picamera2": picam_source.py, one process that feeds the stream and serves
# stills on 127.0.0.1:STILL_PORT while it runs: /still (2304x1296) and
# /frame.jpg (the stream frame, which deckcam.py's live view polls). Needs
# CAMERA_CODEC = "yuv420". "rpicam-vid" is what the Zero 2 W picams run.
CAMERA_SOURCE = "picamera2"
STILL_PORT = 8081
# Smaller stills, "WIDTHxHEIGHT"; None for the sensor mode's size.
STILL_SIZE = None
# A centre cross and the live focus score on the stream, for lining a camera
# up. Off: this camera is already mounted.
SETUP_OVERLAY = False
SETUP_BOX = None

# Optional. None or 0 for a sharp picture; see byu-vcl docs/stream-cams.md.
PIXELATE_BLOCKS = None

# "yuv420": raw frames to ffmpeg, which does the only encode. The Pi 5 has no
# hardware H.264 encoder, so "h264" would mean two software encodes.
CAMERA_CODEC = "yuv420"

# Only used with CAMERA_CODEC = "h264": the camera encoder's bit rate.
BITRATE = 2500000

# ffmpeg's libx264 encode. "veryfast" halves the upload of "ultrafast" for
# about 1.5x the CPU. MAX_BITRATE caps the upload (bit/s, 2 s buffer) over
# this Pi's Wi-Fi; None leaves it uncapped.
X264_PRESET = "veryfast"
MAX_BITRATE = 2500000
# libx264 threads; None for ffmpeg's default (6 on a Pi 5). Fewer threads, less
# memory: see README.md for the off-air measurements.
X264_THREADS = 2
