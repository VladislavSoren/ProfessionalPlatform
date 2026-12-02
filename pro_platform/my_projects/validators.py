from django.core.exceptions import ValidationError
import cv2


def validate_max_file_size(max_limit_size_MB, value):
    filesize = value.size
    bytes_in_MB = 1024 * 1024
    max_limit_size_bytes = max_limit_size_MB * bytes_in_MB

    if filesize > max_limit_size_bytes:
        raise ValidationError(f"You cannot upload file more than {max_limit_size_MB}MB")
    else:
        return value


def validate_max_image_size(value):
    max_limit_size_MB = 9

    return validate_max_file_size(max_limit_size_MB, value)


def validate_max_video_size(value):
    max_limit_size_MB = 20

    return validate_max_file_size(max_limit_size_MB, value)


def validate_min_number_of_frames(value):
    from pathlib import Path
    from tempfile import TemporaryDirectory

    minimum = 95
    position = value.tell()
    try:
        with TemporaryDirectory(prefix="platform-video-") as directory:
            path = Path(directory) / "input.mp4"
            with path.open("wb") as output:
                for chunk in value.chunks():
                    output.write(chunk)
            capture = cv2.VideoCapture(str(path))
            try:
                frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
            finally:
                capture.release()
            if frames < minimum:
                raise ValidationError(
                    f"Number of frames: {frames} (min values is {minimum}), try to load longer video"
                )
    finally:
        value.seek(position)
    return value
