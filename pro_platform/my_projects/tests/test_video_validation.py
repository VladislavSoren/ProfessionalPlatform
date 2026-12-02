from unittest.mock import Mock, patch
from pathlib import Path
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from my_projects.validators import validate_min_number_of_frames


class VideoValidationTests(SimpleTestCase):
    def test_file_is_private_and_removed_and_stream_rewound(self):
        capture = Mock()
        capture.get.return_value = 100
        paths = []

        def open_capture(path):
            paths.append(Path(path))
            return capture

        upload = SimpleUploadedFile("../../video.mp4", b"video")
        with patch("my_projects.validators.cv2.VideoCapture", side_effect=open_capture):
            self.assertIs(validate_min_number_of_frames(upload), upload)
        self.assertFalse(paths[0].exists())
        self.assertEqual(upload.tell(), 0)
        capture.release.assert_called_once()

    def test_short_video_releases_resources(self):
        capture = Mock()
        capture.get.return_value = 20
        upload = SimpleUploadedFile("video.mp4", b"video")
        with (
            patch("my_projects.validators.cv2.VideoCapture", return_value=capture),
            self.assertRaises(ValidationError),
        ):
            validate_min_number_of_frames(upload)
        capture.release.assert_called_once()
        self.assertEqual(upload.tell(), 0)
