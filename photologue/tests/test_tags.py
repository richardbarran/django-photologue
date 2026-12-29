from django.template import Context, Template
from django.test import TestCase

from .factories import GalleryFactory, PhotoFactory


class PhotoTagTest(TestCase):
    def test_photo_tags_escape_titles(self):
        photo = PhotoFactory(title='Rock & "Roll" <live>')
        self.addCleanup(photo.delete)
        gallery = GalleryFactory()
        gallery.photos.add(photo)
        context = Context({'photo': photo, 'gallery': gallery})
        for tag in ('get_photo photo', 'get_rotating_photo gallery'):
            with self.subTest(tag=tag):
                template = Template('{% load photologue_tags %}{% ' + tag + ' "thumbnail" "preview" %}')
                self.assertEqual(template.render(context),
                                 f'<img class="preview" src="{photo.get_thumbnail_url()}" '
                                 'alt="Rock &amp; &quot;Roll&quot; &lt;live&gt;" />')
