from django.contrib import admin
from django.contrib.auth.models import Permission, User
from django.test import RequestFactory, TestCase

from ..admin import GalleryAdmin, PhotoAdmin
from ..models import Gallery, Photo


class SiteActionTest(TestCase):
    def test_change_permissions_for_site_actions(self):
        gallery_actions = {'add_to_current_site', 'remove_from_current_site'}
        photo_actions = {'add_photos_to_current_site', 'remove_photos_from_current_site'}
        galleries = GalleryAdmin(Gallery, admin.site)
        photos = PhotoAdmin(Photo, admin.site)
        # Multisite actions are normally registered at import time.
        galleries.actions = sorted(gallery_actions | photo_actions)
        photos.actions = sorted(photo_actions)
        request = RequestFactory().get('/')
        user = User.objects.create(username='editor', is_staff=True)
        for changes, expected_galleries, expected_photos in [
            ([], set(), set()),
            (['change_gallery'], gallery_actions, set()),
            (['change_photo'], set(), photo_actions),
            (['change_gallery', 'change_photo'], gallery_actions | photo_actions, photo_actions),
        ]:
            with self.subTest(changes=changes):
                user.user_permissions.set(Permission.objects.filter(
                    content_type__app_label='photologue', codename__in=['view_gallery', 'view_photo', *changes]))
                request.user = User.objects.get(pk=user.pk)
                self.assertEqual(set(galleries.get_actions(request)), expected_galleries)
                self.assertEqual(set(photos.get_actions(request)), expected_photos)
