from unittest.mock import patch

from django.core.exceptions import ValidationError

from ..models import PhotoSizeCache
from .factories import PhotoSizeFactory
from .helpers import PhotologueBaseTest


class PhotoSizeNameTest(PhotologueBaseTest):

    def test_valid_name(self):
        """We are restricted in what names we can enter."""

        photosize = PhotoSizeFactory()
        photosize.name = None
        with self.assertRaisesMessage(ValidationError, 'This field cannot be null.'):
            photosize.full_clean()

        photosize = PhotoSizeFactory(name='')
        with self.assertRaisesMessage(ValidationError, 'This field cannot be blank.'):
            photosize.full_clean()

        for name in ('a space', 'UPPERCASE', 'bad?chars'):
            photosize = PhotoSizeFactory(name=name)
            with self.assertRaisesMessage(ValidationError,
                                          'Use only plain lowercase letters (ASCII), numbers and underscores.'):
                photosize.full_clean()

        for name in ('label', '2_words'):
            photosize = PhotoSizeFactory(name=name)
            photosize.full_clean()


class PhotoSizeCacheInvalidationTest(PhotologueBaseTest):

    def test_save_only_increment_count_does_not_clear_cache(self):
        photosize = PhotoSizeFactory(name='count_only_test', width=100, height=100, increment_count=False)
        with patch.object(photosize, 'clear_cache') as mock_clear_cache:
            photosize.increment_count = True
            photosize.save()
        mock_clear_cache.assert_not_called()
        self.assertTrue(PhotoSizeCache().sizes['count_only_test'].increment_count)

    def test_save_only_increment_count_update_fields_does_not_clear_cache(self):
        photosize = PhotoSizeFactory(name='count_update_fields_test', width=100, height=100, increment_count=False)
        with patch.object(photosize, 'clear_cache') as mock_clear_cache:
            photosize.increment_count = True
            photosize.save(update_fields=['increment_count'])
        mock_clear_cache.assert_not_called()
        self.assertTrue(PhotoSizeCache().sizes['count_update_fields_test'].increment_count)

    def test_save_dimension_change_clears_cache(self):
        photosize = PhotoSizeFactory(name='dim_change_test', width=100, height=100)
        with patch.object(photosize, 'clear_cache') as mock_clear_cache:
            photosize.width = 200
            photosize.save()
        mock_clear_cache.assert_called_once()

    def test_save_with_increment_count_and_dimension_change_clears_cache(self):
        photosize = PhotoSizeFactory(name='both_change_test', width=100, height=100, increment_count=False)
        with patch.object(photosize, 'clear_cache') as mock_clear_cache:
            photosize.increment_count = True
            photosize.quality = 85
            photosize.save()
        mock_clear_cache.assert_called_once()
