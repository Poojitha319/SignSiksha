import io
from unittest import mock

import numpy as np
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from . import recognise
from .models import Video


class FakeModel:
    def __init__(self, winner):
        self.winner = winner
        self.seen = None

    def predict(self, pixels, verbose=0):
        self.seen = pixels
        scores = np.full((1, len(recognise.LETTERS)), 0.01, dtype='float32')
        scores[0, self.winner] = 0.9
        scores[0, (self.winner + 1) % len(recognise.LETTERS)] = 0.05
        return scores


def photo(size=(120, 80), kind='PNG'):
    buf = io.BytesIO()
    Image.new('RGB', size, (200, 150, 100)).save(buf, kind)
    return SimpleUploadedFile('hand.' + kind.lower(), buf.getvalue(), content_type='image/' + kind.lower())


class RecogniseTests(TestCase):
    def test_any_photo_becomes_one_small_grey_square(self):
        pixels = recognise.prepare(photo(size=(640, 480), kind='JPEG'))
        self.assertEqual(pixels.shape, (1, 28, 28, 1))
        self.assertGreaterEqual(pixels.min(), 0.0)
        self.assertLessEqual(pixels.max(), 1.0)

    def test_letters_skip_j_and_z(self):
        self.assertEqual(len(recognise.LETTERS), 24)
        self.assertNotIn('J', recognise.LETTERS)
        self.assertNotIn('Z', recognise.LETTERS)

    def test_best_guess_comes_first(self):
        guesses = recognise.predict(photo(), model=FakeModel(9))
        self.assertEqual([g['letter'] for g in guesses[:2]], ['K', 'L'])
        self.assertEqual(len(guesses), 3)

    def test_a_text_file_is_not_an_image(self):
        with self.assertRaises(recognise.BadImage):
            recognise.prepare(io.BytesIO(b'not a picture'))


class PredictAPITests(TestCase):
    def test_photo_returns_a_letter(self):
        model = FakeModel(0)
        with mock.patch.object(recognise, 'load', return_value=model):
            res = self.client.post('/api/predict/', {'image': photo()})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['letter'], 'A')
        self.assertAlmostEqual(res.json()['confidence'], 0.9, places=3)
        self.assertEqual(len(res.json()['alternatives']), 2)
        self.assertEqual(model.seen.shape, (1, 28, 28, 1))

    def test_missing_image_is_refused(self):
        self.assertEqual(self.client.post('/api/predict/', {}).status_code, 400)

    def test_unreadable_image_is_refused(self):
        junk = SimpleUploadedFile('hand.png', b'not a picture', content_type='image/png')
        with mock.patch.object(recognise, 'load', return_value=FakeModel(0)):
            res = self.client.post('/api/predict/', {'image': junk})
        self.assertEqual(res.status_code, 400)

    def test_oversized_image_is_refused(self):
        with mock.patch('signlang.views.MAX_IMAGE_BYTES', 10):
            res = self.client.post('/api/predict/', {'image': photo()})
        self.assertEqual(res.status_code, 413)

    def test_missing_model_is_reported_not_crashed(self):
        with mock.patch.object(recognise, 'load', side_effect=recognise.Unavailable('no tensorflow')):
            res = self.client.post('/api/predict/', {'image': photo()})
        self.assertEqual(res.status_code, 503)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get('/api/predict/').status_code, 405)


class VideoAPITests(TestCase):
    def setUp(self):
        import tempfile
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=self.dir.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)

    def upload(self, **fields):
        clip = SimpleUploadedFile('lesson one.mp4', b'fake video bytes', content_type='video/mp4')
        return self.client.post('/media/upload-video/', {'file': clip, **fields})

    def test_upload_without_a_title_uses_the_file_name(self):
        res = self.upload()
        self.assertEqual(res.status_code, 201)
        self.assertEqual(Video.objects.get().title, 'lesson one')

    def test_upload_keeps_a_given_title(self):
        self.upload(title='Fractions')
        self.assertEqual(Video.objects.get().title, 'Fractions')

    def test_list_gives_full_links_the_app_can_play(self):
        self.upload(title='Fractions')
        res = self.client.get('/media/videos/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json()), 1)
        self.assertTrue(res.json()[0]['file'].startswith('http://testserver/media/videos/'))

    def test_unknown_video_is_404(self):
        self.assertEqual(self.client.get('/media/videos/999/').status_code, 404)
