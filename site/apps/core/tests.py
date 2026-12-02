from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from apps.academy.models import Activity
from apps.catalog.models import Kit
from apps.cms.management.commands.seed_demo import Command as SeedCommand
from apps.cms.models import PageContent, SiteSettings
from apps.commercial.models import InterestRequest


class PlatformTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        SeedCommand().handle()
        SiteSettings.objects.filter(pk=1).update(whatsapp_number='5581999999999')

    def setUp(self):
        self.client = Client()

    def test_public_pages_ok(self):
        urls = [
            '/',
            '/kits/',
            '/como-funciona/',
            '/jornada-de-aprendizagem/',
            '/academy/',
            '/bncc-computacao/',
            '/computacao-desplugada/',
            '/educacao-inclusiva/',
            '/para-educadores/',
            '/para-escolas-e-governos/',
            '/ciencia-e-inovacao/',
            '/quem-somos/',
            '/contato/',
            '/privacidade/',
            '/demonstracoes/',
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_draft_content_not_public(self):
        page = PageContent.objects.get(slug='quem-somos')
        page.lead = 'TEXTO_EXCLUSIVO_RASCUNHO_CMS'
        page.status = PageContent.Status.DRAFT
        page.save()
        response = self.client.get('/quem-somos/')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'TEXTO_EXCLUSIVO_RASCUNHO_CMS')

        draft_kit = Kit.objects.filter(status='published').first()
        draft_kit.status = Kit.Status.DRAFT
        draft_kit.save()
        response = self.client.get('/kits/')
        self.assertNotContains(response, f'href="{draft_kit.get_absolute_url()}"')

    def test_kit_detail_and_catalog(self):
        kit = Kit.objects.filter(status='published').first()
        self.assertIsNotNone(kit)
        response = self.client.get(kit.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, kit.name)

    def test_academy_filters(self):
        activity = Activity.objects.filter(status='published').first()
        response = self.client.get('/academy/', {'q': activity.title.split()[0]})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, activity.title)

    def test_interest_form_persists_protocol(self):
        kit = Kit.objects.filter(status='published').first()
        payload = {
            'responsible_name': 'Ana Gestora',
            'institution': 'Escola Exemplo',
            'role': 'Diretora',
            'institution_type': 'public_school',
            'city': 'Garanhuns',
            'state': 'PE',
            'email': 'ana@escola.example',
            'phone': '+5581999999999',
            'kit_interest': kit.pk,
            'estimated_classes': 3,
            'objective': 'demo',
            'message': 'Gostaríamos de uma demonstração institucional.',
            'privacy_accepted': True,
            'website': '',
        }
        response = self.client.post('/contato/', payload)
        self.assertEqual(response.status_code, 302)
        interest = InterestRequest.objects.get(email='ana@escola.example')
        self.assertTrue(interest.protocol.startswith('BC-'))
        success = self.client.get(response.url)
        self.assertEqual(success.status_code, 200)
        self.assertContains(success, interest.protocol)

    def test_post_redirect_get_no_duplicate(self):
        before = InterestRequest.objects.count()
        self.test_interest_form_persists_protocol()
        self.assertEqual(InterestRequest.objects.count(), before + 1)

    def test_whatsapp_button_when_configured(self):
        response = self.client.get('/')
        self.assertContains(response, 'wa.me/5581999999999')

    def test_whatsapp_hidden_without_number(self):
        SiteSettings.objects.filter(pk=1).update(whatsapp_number='')
        response = self.client.get('/')
        self.assertNotContains(response, 'whatsapp-fab')

    def test_no_app_download_or_github_links(self):
        response = self.client.get('/')
        body = response.content.decode('utf-8').lower()
        self.assertNotIn('.apk', body)
        self.assertNotIn('play.google', body)
        self.assertNotIn('apps.apple.com', body)
        self.assertNotIn('github.com', body)

    def test_admin_interest_access(self):
        User = get_user_model()
        user = User.objects.create_superuser('admin', 'admin@example.com', 'pass12345')
        self.client.force_login(user)
        response = self.client.get('/admin/commercial/interestrequest/')
        self.assertEqual(response.status_code, 200)

    def test_seed_idempotent(self):
        kits_before = Kit.objects.count()
        SeedCommand().handle()
        self.assertEqual(Kit.objects.count(), kits_before)
