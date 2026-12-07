from django.test import TestCase
from django.urls import reverse


class HeaderNavigationTests(TestCase):
    def test_header_keeps_primary_links_in_order_and_secondary_links_available(self):
        html = self.client.get(reverse("accueil")).content.decode()
        header = html.split('<nav class="navbar"', 1)[1].split("</nav>", 1)[0]
        primary = header.split('<ul class="nav-links">', 1)[1].split("</ul>", 1)[0]
        routes = ("accueil", "aujourd_hui", "boutique", "articles")
        positions = [primary.index(f'href="{reverse(name)}"') for name in routes]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(primary.count("<a "), len(routes))
        self.assertIn('<a class="brand"', header)

        secondary = header.split("<details", 1)[1]
        for name in ("abonnement", "question_du_jour", "categories", "publicite", "coupons",
                     "color_control", "impression", "reseaux_sociaux", "a_propos", "contact"):
            self.assertIn(f'href="{reverse(name)}"', secondary)

    def test_primary_link_identifies_the_current_page(self):
        for name in ("accueil", "aujourd_hui", "boutique", "articles"):
            with self.subTest(name=name):
                self.assertContains(
                    self.client.get(reverse(name)),
                    f'href="{reverse(name)}" aria-current="page"',
                    count=1,
                )
